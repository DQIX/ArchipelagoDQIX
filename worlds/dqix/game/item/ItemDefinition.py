import struct


class ItemDefinition:
    equipment_record: int
    string_offset: int
    generic_properties: int
    packed_index_and_flags: int
    graphical_reference: int
    magic_bytes: bytes
    item_id: int
    selling_price: int
    unknown_value_1: int
    unknown_value_2: int

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemDefinition()
        instance.equipment_record, instance.string_offset, instance.generic_properties, instance.packed_index_and_flags, instance.graphical_reference = struct.unpack("<iIIII", data[0:20])
        instance.magic_bytes = data[20:24]
        instance.item_id, instance.selling_price, instance.unknown_value_1, instance.unknown_value_2 = struct.unpack("<HHHH", data[24:])

        return instance

    def to_bytes(self):
        out: bytearray = bytearray()
        out += struct.pack("<iIIII", self.equipment_record, self.string_offset, self.generic_properties, self.packed_index_and_flags, self.graphical_reference)
        out += self.magic_bytes
        out += struct.pack("<HHHH", self.item_id, self.selling_price, self.unknown_value_1, self.unknown_value_2)

        return out

    def get_category(self):
        return self.generic_properties & 0xF

    def get_sub_category(self):
        return (self.generic_properties >> 4) & 0x1F

    def set_category(self, category: int):
        self.generic_properties = ((self.generic_properties & 0xFFFFFFF0) | (category & 0xF))

    def set_sub_category(self, sub_category: int):
        self.generic_properties = ((self.generic_properties & 0xFFFFFE0F) | ((sub_category & 0x1F) << 4))
