class Instruction:

    def __init__(self):
        self.opcode: str
        self.parameter_count: int
        self.parameter_types: list[int] = []
        self.parameter_values: list[str | int | float] = []
