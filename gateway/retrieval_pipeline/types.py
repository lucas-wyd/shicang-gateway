from dataclasses import dataclass

@dataclass
class Candidate:
    source: str
    item: dict
    score: float

