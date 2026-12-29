"""Desktop view for local PC identification."""
import sys

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)

from . import encode
from .windows import detect


class Reader(QThread):
    ready = Signal(object)
    failed = Signal(str)

    def run(self):
        try:
            self.ready.emit(detect())
        except ValueError:
            self.failed.emit("UUID không hợp lệ. Không thể tạo mã máy.")
        except Exception:
            self.failed.emit("Không đọc được cấu hình máy. Hãy kiểm tra Windows và CIM.")


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HxMachineID")
        self.setMinimumWidth(530)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        self.status = QLabel("Đang nhận diện thiết bị…")
        self.code = QLineEdit()
        self.code.setReadOnly(True)
        self.code.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr = QLabel()
        self.qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.copy = QPushButton("Sao chép mã máy")
        self.save = QPushButton("Lưu QR dạng PNG")
        self.retry = QPushButton("Đọc lại")
        for widget in (self.status, self.code, self.qr, self.copy, self.save, self.retry,
                       QLabel("© 2026 HxTruongVn")):
            layout.addWidget(widget)
        self.reader = Reader(self)
        self.reader.ready.connect(self.show_device)
        self.reader.failed.connect(self.status.setText)
        self.reader.finished.connect(lambda: self.retry.setEnabled(True))
        self.copy.clicked.connect(lambda: QApplication.clipboard().setText(self.code.text()))
        self.save.clicked.connect(self.export)
        self.retry.clicked.connect(self.refresh)
        self.refresh()

    def refresh(self):
        self.code.clear()
        self.qr.clear()
        self.status.setText("Đang nhận diện thiết bị…")
        for button in (self.copy, self.save, self.retry):
            button.setEnabled(False)
        self.reader.start()

    def show_device(self, device):
        names = {"DPC": "Máy tính để bàn", "LTP": "Laptop", "TAB": "Máy tính bảng",
                 "SRV": "Máy chủ"}
        self.status.setText(names.get(device.kind, "Chưa xác định loại máy") + " · Windows")
        self.code.setText(encode(device))
        self.copy.setEnabled(True)
        self.png = encode(device, "qr")
        image = QPixmap()
        image.loadFromData(self.png, "PNG")
        self.qr.setPixmap(image)
        self.save.setEnabled(True)

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu QR", "HxMachineID.png", "PNG (*.png)")
        if path:
            try:
                with open(path, "wb") as output:
                    output.write(self.png)
            except OSError as error:
                QMessageBox.warning(self, "Không lưu được ảnh", str(error))

    def closeEvent(self, event):
        if self.reader.isRunning():
            self.hide()
            self.reader.finished.connect(QApplication.instance().quit)
            if self.reader.isRunning():
                event.ignore()
                return
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
