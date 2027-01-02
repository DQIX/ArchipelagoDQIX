import dataclasses
import json
import logging
import re
import struct
import zipfile
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ..apnds.lz import decompress_code, compress_code
from ..apnds.rom import Rom
from ..game.item.ItemBattleParametersTable import ItemBattleParametersTable
from ..game.item.ItemDefinitionTable import ItemDefinitionTable
from ..game.item.ItemDescriptionTable import ItemDescriptionTable
from ..game.item.ItemNameTable import ItemNameTable
from ..game.item.ItemSortDefinitionTable import ItemSortDefinitionTable
from ..gpc2 import GPC2

if TYPE_CHECKING:
    from .. import DQIXPatch


@dataclass
class NewItemData:
    item_id: int
    source: int
    name: str
    name_plural: str
    description: str
    sorting_rank: int
    localized_sorting_rank: int
    icon_source: int | None = None

def write_patch(patch_instance: "DQIXPatch", opened_zipfile: zipfile.ZipFile) -> None:
    opened_zipfile.writestr("new_items.json", json.dumps([dataclasses.asdict(item) for item in patch_instance.new_custom_items]))


def increase_equipment_heap(rom: Rom, item_count: int):
    target_heap_size = 48 + (1178 + item_count) * 16
    target_heap_bytes = (target_heap_size + 0xFF) & ~0xFF
    encoded_heap_data = target_heap_bytes >> 8

    overlay5 = rom.arm9_overlays[5]
    overlay_data = bytearray(overlay5.data)

    overlay_data[0x299] = encoded_heap_data
    overlay_data[0x2A2] = encoded_heap_data

    overlay5.data = overlay_data
    rom.arm9_overlays[5] = overlay5


def increase_inventory_heap(rom: Rom, items:list[NewItemData]):
    BASE_HEAP_USAGE = 0x2F74
    ORIGINAL_HEAP_SIZE = 0x3C00

    required = BASE_HEAP_USAGE + sum(
        0x20 + _align_up(len(item.name.encode("utf-8")) + 1, 4)
        for item in items
    )

    heap_size = max(ORIGINAL_HEAP_SIZE, _align_up(required, 0x400))
    patch_value = heap_size >> 10

    overlay2 = rom.arm9_overlays[2]
    decompressed_data, remainder = decompress_code(overlay2.data, overlay2.compressed_size)
    overlay_data = bytearray(decompressed_data)

    overlay_data[0x1678] = patch_value
    overlay_data[0x1688] = patch_value

    compressed_data = compress_code(bytes(overlay_data))

    if compressed_data is None:
        raise ValueError("Overlay compression failed - please contact the author about this")

    overlay2.data = compressed_data
    overlay2.compressed_size = len(compressed_data)
    rom.arm9_overlays[2] = overlay2


def patch(rom: Rom, patch_instance: "DQIXPatch") -> None:
    if not patch_instance.has_file("new_items.json"):
        raise Exception("Tried to patch new items, but file 'new_items.json' was not found in patch!")

    new_items: list[NewItemData] = [NewItemData(**item) for item in json.loads(patch_instance.get_file("new_items.json"))]
    new_items = sorted(new_items, key=lambda item: item.item_id)

    if len(new_items) > 0:
        if len(new_items) > 3:
            logging.info("Increasing equipment menu sorting heap size")
            increase_equipment_heap(rom, len(new_items))
            logging.info("Increasing inventory menu heap size")
            increase_inventory_heap(rom, new_items)

        logging.info(f"---------- Adding new Items - {len(new_items)} total ----------")
        add_new_items(rom, new_items)
        logging.info("------------------------------")


def _align_up(value, alignment):
    return (value + alignment - 1) & ~(alignment - 1)

def _get_item_graphical_reference(item_id: int) -> int:
    index = item_id % 1000
    return (ord("i") << 20) | (index << 10) | index

def _add_item_definitions(rom: Rom, item_data: list[NewItemData], master: bool = False):
    if master:
        archive_file = "/data/prm/itemdt.gp2"
    else:
        archive_file = "/data/prm/itemdt_t.gp2"

    item_definition = GPC2(rom.files[archive_file])
    content: bytes
    for file_name, content in item_definition.files.items():
        definitions = ItemDefinitionTable.from_bytes(content)

        for item in item_data:
            next_list_index = max((record.packed_index_and_flags >> 12) for record in definitions.normal_records) + 1

            new_item = definitions.copy_entry(item.item_id, item.source)
            new_item.packed_index_and_flags = (next_list_index << 12) | 0x801
            if item.icon_source is not None:
                new_item.graphical_reference = _get_item_graphical_reference(item.icon_source)

            definitions.normal_records.append(new_item)
            definitions.string_pool_data += item.name.encode("utf-8") + b'\x00'

            important_item_count = struct.unpack("<H", definitions.category_counts[0x12:0x14])[0]
            important_item_count += 1
            definitions.category_counts[0x12:0x14] = struct.pack("<H", important_item_count)

            important_generic_item_count = struct.unpack("<H", definitions.category_counts[0x52:0x54])[0]
            important_generic_item_count += 1
            definitions.category_counts[0x52:0x54] = struct.pack("<H", important_generic_item_count)

        item_definition.replace(file_name, definitions.to_bytes())

    rom.files[archive_file] = item_definition.to_bytes()


def _add_names(rom: Rom, item_data: list[NewItemData]):
    archive = GPC2(rom.files["/data/prm/itemname.gp2"])
    content: bytes
    for file_name, content in archive.files.items():
        name_table = ItemNameTable.from_bytes(content)
        for item in item_data:
            name_table.add_copy_of_item(item.item_id, item.source, item.name, item.name_plural)

        archive.replace(file_name, name_table.to_bytes())

    rom.files["/data/prm/itemname.gp2"] = archive.to_bytes()


def _add_description(rom: Rom, item_data: list[NewItemData]):
    archive = GPC2(rom.files["/data/prm/itemexpl.gp2"])
    content: bytes
    for file_name, content in archive.files.items():
        description_table = ItemDescriptionTable.from_bytes(content)
        for item in item_data:
            description_table.add_description_for_item(item.item_id, item.description)

        description_table_bytes = description_table.to_bytes()

        archive.replace(file_name, description_table_bytes)

        lang_regex = re.compile(r"^itemexpl_(\w+)\.nat$")
        match = lang_regex.search(file_name)
        if match is not None:
            iteminfo_archive = GPC2(rom.files[f"/data/prm/iteminfo_{match.group(1)}.gp2"])
            iteminfo_archive.replace(f"itemexpl_{match.group(1)}.nat", description_table_bytes)

            rom.files[f"/data/prm/iteminfo_{match.group(1)}.gp2"] = iteminfo_archive.to_bytes()

    rom.files["/data/prm/itemexpl.gp2"] = archive.to_bytes()


def _add_battle_params(rom: Rom, item_data: list[NewItemData]):
    battle_params = ItemBattleParametersTable.from_bytes(rom.files["/data/prm/itembtlprm.nat"])
    for item in item_data:
        battle_params.copy_entry(item.item_id, item.source)

    rom.files["/data/prm/itembtlprm.nat"] = battle_params.to_bytes()


def _add_sort_and_category(rom: Rom, item_data: list[NewItemData]):
    sort_data = GPC2(rom.files["/data/prm/itemsort.gp2"])

    content: bytes
    for file_name, content in sort_data.files.items():
        sort_definition_table = ItemSortDefinitionTable.from_bytes(content)
        for item in item_data:
            sort_definition_table.insert_entry(item.item_id, item.source, item.sorting_rank, item.localized_sorting_rank)
        sort_data.replace(file_name, sort_definition_table.to_bytes())

    rom.files["/data/prm/itemsort.gp2"] = sort_data.to_bytes()


def add_new_items(rom: Rom, item_data: list[NewItemData]):
    logging.info("Adding New Master Item Definition")
    _add_item_definitions(rom, item_data, True)
    logging.info("Adding New Item Definition")
    _add_item_definitions(rom, item_data)
    logging.info("Adding New Item Names")
    _add_names(rom, item_data)
    logging.info("Adding New Item Description")
    _add_description(rom, item_data)
    logging.info("Adding New Item Battle Params")
    _add_battle_params(rom, item_data)
    logging.info("Adding New Item sort and category data")
    _add_sort_and_category(rom, item_data)
