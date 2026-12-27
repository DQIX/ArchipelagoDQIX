import struct


class ItemBattleParameters:
    battle_parameters: bytes
    item_id: int

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemBattleParameters()
        instance.battle_parameters = data[:40]
        instance.item_id = struct.unpack_from("<I", data, 40)[0]

        return instance

    def to_bytes(self) -> bytes:
        return self.battle_parameters + struct.pack("<I", self.item_id)
