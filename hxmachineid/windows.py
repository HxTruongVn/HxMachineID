import json
import subprocess
import sys

from .core import Identity
from . import pc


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


def scan():
    if sys.platform != "win32":
        raise RuntimeError("Automatic detection requires Windows")
    script = """
    $ErrorActionPreference = 'Stop'
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $id = (Get-CimInstance Win32_ComputerSystemProduct).UUID
    $types = @((Get-CimInstance Win32_SystemEnclosure).ChassisTypes)
    $result = @{uuid=$id; types=$types}
    if ($types -match '^(3|4|5|6|7|13|15|16|24|35|36)$') {
        try { $result.board = (Get-CimInstance Win32_BaseBoard | Select-Object -First 1).SerialNumber } catch {}
        try { $result.bios = (Get-CimInstance Win32_BIOS | Select-Object -First 1).SerialNumber } catch {}
        try { $result.model = (Get-CimInstance Win32_ComputerSystem).Model } catch {}
        try {
            $cpus = Get-CimInstance Win32_Processor | ForEach-Object {
                "$($_.ProcessorId) $($_.Name)".Trim()
            }
            $result.cpu = ($cpus | Sort-Object) -join '|'
        } catch {}
    }
    $result | ConvertTo-Json -Compress
    """
    raw = subprocess.check_output(["powershell.exe", "-NoProfile", "-NonInteractive",
                                   "-Command", script], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=15)
    profile = json.loads(raw)
    kind = classify(profile["types"])
    if kind == "DPC":
        return pc.build(profile)
    return Identity.from_uuid(kind, "WIN", profile["uuid"] or ""), None


def detect():
    return scan()[0]
