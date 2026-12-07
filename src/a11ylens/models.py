"""Data structures used by the scanner."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Issue:
    rule_id: str
    message: str
    file: str
    line: int
    severity: str = "error"

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
