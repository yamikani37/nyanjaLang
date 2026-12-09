"""The one error type user programs see.

Every message has a Nyanja part and an English part, plus the line it
happened on (when we know it).
"""


class NyanjaError(Exception):
    def __init__(self, ny, en, line=None):
        self.ny = ny
        self.en = en
        self.line = line
        super().__init__(str(self))

    def __str__(self):
        where = f"Vuto pa mzere {self.line} · Error on line {self.line}: " if self.line else "Vuto · Error: "
        return f"{where}{self.ny} ({self.en})"
