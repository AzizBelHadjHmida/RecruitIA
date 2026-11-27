from dataclasses import dataclass
from typing import Any


@dataclass
class CandidateProfile:
    raw_profile: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "profile": self.raw_profile,
        }