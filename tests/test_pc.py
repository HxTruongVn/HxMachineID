import json
import unittest
from unittest.mock import patch

from hxmachineid import pc, Identity, encode, decode
from hxmachineid.windows import scan

RAW = dict(uuid="12345678-1234-1234-1234-123456789abc", board="MB-1023",
           bios="bios-465", cpu="cpu-i5", model="Opti 5020", types=[3])


class TestPC(unittest.TestCase):
    def test_old_qr(self):
        old = Identity.from_uuid("DPC", "WIN", RAW["uuid"])
        self.assertEqual(decode(encode(old, "qr"), "qr"), pc.build(RAW)[0])

    def test_upgrade(self):
        device, fields = pc.build(RAW)
        new, other = pc.build(dict(RAW, cpu="cpu-i7", disk="other"))
        self.assertEqual(device, new)
        self.assertIn("85/100", pc.compare(fields, other))
        self.assertIn("CPU", pc.compare(fields, other))

    def test_collision(self):
        a = pc.build(RAW)[1]
        b = pc.build(dict(RAW, board="MB-2026"))[1]
        self.assertIn("Khác thông tin cốt lõi", pc.compare(a, b))

    def test_backup(self):
        a, fields = pc.build(dict(RAW, uuid="0"*32))
        self.assertEqual(a, pc.build(dict(RAW, uuid="", board=" mb-1023 "))[0])
        self.assertNotIn("uuid", fields)
        for board in ("", "To be filled by O.E.M.", "000000", "Default string"):
            with self.assertRaises(ValueError):
                pc.build(dict(RAW, uuid="F"*32, board=board))

    def test_missing(self):
        a = pc.build(dict(RAW, uuid=""))[1]
        b = pc.build(dict(RAW, board=""))[1]
        self.assertIn("Thiếu dữ liệu cốt lõi", pc.compare(a, b))
        self.assertNotIn("bios", pc.build(dict(RAW, bios=RAW["board"]))[1])

    def test_storage(self):
        fields = pc.build(RAW)[1]
        data = pc.dumps(fields)
        self.assertEqual(fields, pc.loads(data))
        for key in pc.WEIGHTS:
            self.assertNotIn(RAW[key], data)
        for bad in ("[]", "{}", pc.dumps({"uuid": "bad"}), pc.dumps({"cpu": "A"*32})):
            with self.assertRaises(ValueError):
                pc.loads(bad)

    @patch("hxmachineid.windows.sys.platform", "win32")
    @patch("hxmachineid.windows.subprocess.check_output", return_value=json.dumps(RAW).encode())
    def test_cim(self, command):
        self.assertEqual(scan(), pc.build(RAW))
