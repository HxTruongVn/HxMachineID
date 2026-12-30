"""PC comparison profile v1. Only digests leave this module."""
import hashlib
import json
import re

from .core import Identity

WEIGHTS = dict(uuid=40, board=30, cpu=15, bios=10, model=5)
LABELS = dict(uuid="UUID", board="Mainboard", cpu="CPU", bios="BIOS", model="Model")
INVALID = {"TOBEFILLEDBYOEM", "DEFAULTSTRING", "UNKNOWN", "NONE", "NA",
           "NOTSPECIFIED", "SYSTEMSERIALNUMBER", "SERIALNUMBER", "OEM",
           "BASEBOARDSERIALNUMBER", "123456789", "0123456789", "NOTAPPLICABLE"}


def normalize(value):
    if not isinstance(value, str):
        return ""
    value = " ".join(value.upper().split())
    key = re.sub("[^A-Z0-9]", "", value)
    if len(key) < 4 or key in INVALID or len(set(key)) == 1:
        return ""
    return value


def digest(key, value):
    return hashlib.sha256(f"HxPC1:{key}:{value}".encode()).hexdigest()[:32].upper()


def build(raw):
    fields = {}
    for name in ("board", "bios", "cpu", "model"):
        value = normalize(raw.get(name))
        if value:
            fields[name] = digest(name, value)
    if normalize(raw.get("bios")) == normalize(raw.get("board")):
        fields.pop("bios", None)
    try:
        device = Identity.from_uuid("DPC", "WIN", raw.get("uuid") or "")
        fields["uuid"] = device.fingerprint
    except ValueError:
        if "board" not in fields:
            raise ValueError("No usable UUID or board serial") from None
        device = Identity("DPC", "WIN", fields["board"])
    return device, fields


def dumps(fields):
    return json.dumps({"schema": "HxPC1", "fields": fields}, indent=2)


def loads(text):
    obj = json.loads(text)
    if not isinstance(obj, dict) or obj.get("schema") != "HxPC1":
        raise ValueError("Unknown profile")
    fields = obj.get("fields")
    if not isinstance(fields, dict) or not (fields.keys() & {"uuid", "board"}):
        raise ValueError("Missing core data")
    for key, value in fields.items():
        if key not in WEIGHTS or not isinstance(value, str) or not re.fullmatch("[A-F0-9]{32}", value):
            raise ValueError("Invalid field")
    return fields


def compare(old, new):
    common = old.keys() & new.keys()
    changed = [k for k in WEIGHTS if k in common and old[k] != new[k]]
    missing = [k for k in WEIGHTS if k not in common]
    available = sum(WEIGHTS[k] for k in common)
    matched = available - sum(WEIGHTS[k] for k in changed)
    if {"uuid", "board"}.intersection(changed):
        status = "Khác thông tin cốt lõi"
    elif not common.intersection({"uuid", "board"}):
        status = "Thiếu dữ liệu cốt lõi chung"
    else:
        status = "Khớp thông tin cốt lõi hiện có"
    lines = [status, f"Điểm khớp {matched}/100 · Có thể đối chiếu {available}/100"]
    for label, keys in (("Khác", changed), ("Thiếu", missing)):
        if keys:
            lines.append(label + " — " + ", ".join(LABELS[k] for k in keys))
    return "\n".join(lines)
