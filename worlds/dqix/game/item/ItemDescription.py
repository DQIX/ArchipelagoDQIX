import struct


class ItemDescription:
    item_id: int
    description_offset: int

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemDescription()

        instance.item_id, instance.description_offset = struct.unpack("<II", data)

        return instance

    def to_bytes(self) -> bytes:
        return struct.pack("<II", self.item_id, self.description_offset)
