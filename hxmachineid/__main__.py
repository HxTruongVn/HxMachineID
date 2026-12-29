import argparse
import subprocess
from pathlib import Path

from . import Identity, decode, encode
from .windows import detect


def main():
    parser = argparse.ArgumentParser(description="HxMachineID")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true")
    source.add_argument("--text")
    source.add_argument("--read", type=Path)
    parser.add_argument("--qr", type=Path, help="Create a new PNG")
    args = parser.parse_args()
    try:
        if args.demo:
            device = Identity("DPC", "WIN", "0123456789ABCDEF" * 2)
        elif args.text is not None:
            device = decode(args.text)
        elif args.read:
            device = decode(args.read.read_bytes(), "qr")
        else:
            device = detect()
        print(encode(device))
        if args.qr:
            png = encode(device, "qr")
            with args.qr.open("xb") as output:
                output.write(png)
    except (ValueError, OSError, RuntimeError, ImportError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
