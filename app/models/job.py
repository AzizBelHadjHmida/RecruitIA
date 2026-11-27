from dataclasses import dataclass
from typing import Any


@dataclass
class JobProfile:
    raw_profile: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "profile": self.raw_profile,
        }