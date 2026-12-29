import unittest
from unittest.mock import patch

from hxmachineid import Identity, encode, decode, register
from hxmachineid.core import KINDS, SYSTEMS
from hxmachineid.windows import classify, detect

SAMPLE = "Hx1-DPC-WIN-0123456789ABCDEF0123456789ABCDEF-76A08246"


class TestHX(unittest.TestCase):
    def test_vector(self):
        device = decode(SAMPLE)
        self.assertEqual(encode(decode(encode(device, "qr"), "qr")), SAMPLE)

    def test_legacy(self):
        old = "HX1-PHN-AND-0123456789ABCDEF0123456789ABCDEF-0B1EE76E"
        self.assertTrue(encode(decode(old)).startswith("Hx1-PHN-AND-"))

    def test_pc(self):
        for code in (3, 4, 5, 6, 7, 13, 15, 16, 24, 35, 36):
            self.assertEqual(classify([code]), "DPC")

    def test_profiles(self):
        for kind in KINDS:
            for os in SYSTEMS:
                device = Identity(kind, os, "A" * 32)
                self.assertEqual(decode(encode(device)), device)

    def test_corruption(self):
        for text in (SAMPLE[:-1], SAMPLE.replace("Hx1", "Hx2"), SAMPLE.replace("WIN", "IOS"), ""):
            with self.assertRaises(ValueError):
                decode(text)

    def test_uuid(self):
        for uid in ("", "0" * 32, "F" * 32):
            with self.assertRaises(ValueError):
                Identity.from_uuid("DPC", "WIN", uid)

    def test_chassis(self):
        for codes, kind in (([3], "DPC"), ([10], "LTP"), ([], "UNK"), ([3, 10], "UNK")):
            self.assertEqual(classify(codes), kind)

    @patch("hxmachineid.windows.sys.platform", "win32")
    @patch("hxmachineid.windows.subprocess.check_output",
           return_value=b'{"types":[9],"uuid":"12345678-1234-1234-1234-123456789abc"}')
    def test_windows_mock(self, command):
        self.assertEqual(detect().kind, "LTP")

    def test_extension(self):
        register("example", lambda d: encode(d).encode(), lambda b: decode(b.decode()))
        self.assertEqual(encode(decode(encode(decode(SAMPLE), "example"), "example")), SAMPLE)
        with self.assertRaises(ValueError):
            register("qr", encode, decode)
