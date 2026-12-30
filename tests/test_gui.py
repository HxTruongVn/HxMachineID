import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from hxmachineid import Identity, decode

try:
    from hxmachineid.gui import QApplication, Window
except ModuleNotFoundError as exc:
    if exc.name != "PySide6":
        raise
    Window = None


@unittest.skipIf(Window is None, "Install desktop extra")
class GuiTest(unittest.TestCase):
    @patch("hxmachineid.gui.scan", return_value=(Identity("DPC", "WIN", "A" * 32), {"uuid": "A" * 32}))
    def test_display(self, detect):
        app = QApplication.instance() or QApplication([])
        window = Window()
        window.show()
        self.assertTrue(window.reader.wait(3000))
        app.processEvents()
        self.assertTrue(window.code.text().startswith("Hx1-DPC-WIN-"))
        self.assertEqual(decode(window.png, "qr"), decode(window.code.text()))
        self.assertFalse(window.qr.pixmap().isNull())
        window.copy.click()
        self.assertEqual(app.clipboard().text(), window.code.text())
        self.assertTrue(window.snapshot.isVisible())
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            target = (str(Path(folder) / "pc.json"), "")
            with patch("hxmachineid.gui.QFileDialog.getSaveFileName", return_value=target):
                window.snapshot.click()
            with patch("hxmachineid.gui.QFileDialog.getOpenFileName", return_value=target), patch(
                "hxmachineid.gui.QMessageBox.information"
            ) as report:
                window.compare.click()
                self.assertIn("40/100", report.call_args.args[2])
        window.close()
