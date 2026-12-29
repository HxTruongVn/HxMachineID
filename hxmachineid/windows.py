import json
import subprocess
import sys

from .core import Identity


def classify(codes):
    kinds = set()
    for code in codes:
        if code in (8, 9, 10, 14, 31, 32):
            kinds.add("LTP")
        elif code in (3, 4, 5, 6, 7, 13, 15, 16, 24, 35, 36):
            kinds.add("DPC")
        elif code == 30:
            kinds.add("TAB")
        elif code in (17, 23):
            kinds.add("SRV")
    return kinds.pop() if len(kinds) == 1 else "UNK"


def detect():
    if sys.platform != "win32":
        raise RuntimeError("Automatic detection requires Windows")
    script = """
    $ErrorActionPreference = 'Stop'
    $id = (Get-CimInstance Win32_ComputerSystemProduct).UUID
    $types = @((Get-CimInstance Win32_SystemEnclosure).ChassisTypes)
    @{uuid=$id; types=$types} | ConvertTo-Json -Compress
    """
    raw = subprocess.check_output(["powershell.exe", "-NoProfile", "-NonInteractive",
                                   "-Command", script], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=15)
    profile = json.loads(raw)
    return Identity.from_uuid(classify(profile["types"]), "WIN", profile["uuid"] or "")
