import logging
from typing import TYPE_CHECKING, List, Sequence, NamedTuple

# noinspection PyProtectedMember
import worlds._bizhawk as bizhawk

logger: logging.Logger = logging.getLogger("Client")

if TYPE_CHECKING:
    # noinspection PyProtectedMember
    from worlds._bizhawk.context import BizHawkClientContext


class ReadAddress(NamedTuple):
    address: int
    size: int


class WriteAddress(NamedTuple):
    address: int
    size: int
    value: int


class WriteAddressGuarded(NamedTuple):
    address: int
    size: int
    value: int
    old_value: int


class BaseHelper:
    def __init__(self, ctx: "BizHawkClientContext"):
        self.ctx = ctx

    async def read_int_from_ram(self, address: int, size: int) -> int:
        address = int(address, 16) if isinstance(address, str) else address
        return int.from_bytes((await bizhawk.read(ctx=self.ctx.bizhawk_ctx, read_list=[(address, size, "Main RAM")]))[0], "little")

    async def read_ints_from_ram(self, addresses: List[int | str], size: int) -> List[int]:
        data = await bizhawk.read(ctx=self.ctx.bizhawk_ctx, read_list=[(int(address, 16) if isinstance(address, str) else address, size, "Main RAM") for address in addresses])
        return [int.from_bytes(found_bytes, "little") for found_bytes in data]

    async def write_int_to_ram(self, address: int, size: int, value: int):
        address = int(address, 16) if isinstance(address, str) else address
        await bizhawk.write(ctx=self.ctx.bizhawk_ctx, write_list=[(address, int.to_bytes(value, size, "little"), "Main RAM")])

    async def guarded_write_int_to_ram(self, address: int, size: int, value: int, current_value: int) -> bool:
        address = int(address, 16) if isinstance(address, str) else address
        return await bizhawk.guarded_write(ctx=self.ctx.bizhawk_ctx, write_list=[(address, int.to_bytes(value, size, "little"), "Main RAM")], guard_list=[(address, int.to_bytes(current_value, size, "little"), "Main RAM")])

    async def guarded_write_ints_to_ram(self, sections: Sequence[WriteAddressGuarded]) -> bool:
        """
        Write to multiple addresses at the same time, using guard for all of them - if one fails, they all fail

        :param sections:
        :return:
        """
        write_list = []
        guard_list = []

        for entry in sections:
            write_list.append((entry.address, int.to_bytes(entry.value, entry.size, "little"), "Main RAM"))
            guard_list.append((entry.address, int.to_bytes(entry.old_value, entry.size, "little"), "Main RAM"))

        return await bizhawk.guarded_write(ctx=self.ctx.bizhawk_ctx, write_list=write_list, guard_list=guard_list)

    async def read_segments_as_ints_from_ram(self, address: int, segment_count: int, segment_size: int = 1):
        address = int(address, 16) if isinstance(address, str) else address
        read_bytes = (await bizhawk.read(ctx=self.ctx.bizhawk_ctx, read_list=[(address, segment_size * segment_count, "Main RAM")]))[0]
        return [int.from_bytes(read_bytes[segment * segment_size:(segment * segment_size + segment_size)], "little") for segment in range(segment_count)]

    @staticmethod
    def client_info(msg: str, *args):
        logging.info("[DQIX] " + msg, *args)
        logger.info("[DQIX] " + msg, *args)

    @staticmethod
    def info(msg: str, *args):
        logging.info("[DQIX] " + msg, *args)

    @staticmethod
    def warning(msg: str, *args):
        logging.warning("[DQIX] " + msg, *args)
        logger.warning("[DQIX][WARNING] " + msg, *args)

    @staticmethod
    def error(msg: str, *args):
        logging.warning("[DQIX] " + msg, *args)
        logger.error("[DQIX][ERROR] " + msg, *args)

    @staticmethod
    def debug(msg: str, *args):
        if __debug__:
            logging.debug("[DQIX] " + msg, *args)
