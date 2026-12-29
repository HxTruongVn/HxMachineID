import hashlib
import re
from dataclasses import dataclass

KINDS = {"DPC", "LTP", "PHN", "TAB", "SRV", "VM", "UNK"}
SYSTEMS = {"WIN", "LNX", "MAC", "AND", "IOS", "UNK"}


@dataclass(frozen=True)
class Identity:
    kind: str
    system: str
    fingerprint: str

    def __post_init__(self):
        if self.kind not in KINDS or self.system not in SYSTEMS:
            raise ValueError("Unknown device type or OS")
        if not re.fullmatch("[0-9A-F]{32}", self.fingerprint):
            raise ValueError("Invalid fingerprint")

    @classmethod
    def from_uuid(cls, kind, system, value):
        from uuid import UUID
        uid = UUID(value.strip())
        if uid.int in (0, 2**128 - 1):
            raise ValueError("Missing hardware UUID")
        digest = hashlib.sha256(b"HX1:SMBIOS:" + uid.bytes).hexdigest()
        return cls(kind, system, digest[:32].upper())
