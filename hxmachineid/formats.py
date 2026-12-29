import zlib
from io import BytesIO

from .core import Identity


def to_text(device):
    data = f"HX1-{device.kind}-{device.system}-{device.fingerprint}"
    return f"{data}-{zlib.crc32(data.encode('ascii')):08X}"


def from_text(value):
    version, kind, system, fingerprint, checksum = value.split("-")
    device = Identity(kind, system, fingerprint)
    if value != to_text(device):
        raise ValueError("Unsupported version or invalid checksum")
    return device


def to_qr(device):
    import qrcode
    output = BytesIO()
    qrcode.make(to_text(device)).save(output, format="PNG")
    return output.getvalue()


def from_qr(data):
    import zxingcpp
    from PIL import Image
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        if max(image.size) > 4096:
            raise ValueError("Image too large")
        results = zxingcpp.read_barcodes(image.convert("RGB"), formats=zxingcpp.BarcodeFormat.QRCode)
    if len(results) != 1:
        raise ValueError("Expected one QR code")
    return from_text(results[0].bytes.decode("ascii"))


_formats = {}


def register(name, encoder, decoder):
    if not name or name in _formats or not callable(encoder) or not callable(decoder):
        raise ValueError("Invalid or duplicate format")
    _formats[name] = encoder, decoder


def encode(device, name="text"):
    return _formats[name][0](device)


def decode(data, name="text"):
    return _formats[name][1](data)


register("text", to_text, from_text)
register("qr", to_qr, from_qr)
