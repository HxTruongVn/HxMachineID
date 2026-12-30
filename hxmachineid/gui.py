"""Desktop view for local PC identification."""
import sys

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)

from . import encode
from .windows import scan
from . import pc


class Reader(QThread):
    ready = Signal(object)
    failed = Signal(str)

    def run(self):
        try:
            self.ready.emit(scan())
        except ValueError:
            self.failed.emit("Thiếu dữ liệu cốt lõi hợp lệ để tạo mã máy.")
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
        self.snapshot = QPushButton("Lưu hồ sơ PC")
        self.compare = QPushButton("Đối chiếu hồ sơ cũ")
        self.snapshot.clicked.connect(self.save_profile)
        self.compare.clicked.connect(self.compare_profile)
        for widget in (self.status, self.code, self.qr, self.copy, self.save, self.snapshot, self.compare, self.retry,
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
        self.fields = None
        self.snapshot.hide()
        self.compare.hide()
        self.code.clear()
        self.qr.clear()
        self.status.setText("Đang nhận diện thiết bị…")
        for button in (self.copy, self.save, self.retry):
            button.setEnabled(False)
        self.reader.start()

    def show_device(self, result):
        device, self.fields = result
        names = {"DPC": "Máy tính để bàn", "LTP": "Laptop", "TAB": "Máy tính bảng",
                 "SRV": "Máy chủ"}
        self.status.setText(names.get(device.kind, "Chưa xác định loại máy") + " · Windows")
        if self.fields:
            self.snapshot.show()
            self.compare.show()
            source = "UUID" if "uuid" in self.fields else "Serial mainboard dự phòng"
            self.status.setText(self.status.text() + " · " + source)
        self.code.setText(encode(device))
        self.copy.setEnabled(True)
        self.png = encode(device, "qr")
        image = QPixmap()
        image.loadFromData(self.png, "PNG")
        self.qr.setPixmap(image)
        self.save.setEnabled(True)

    def save_profile(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu hồ sơ", "may.hxpc.json", "JSON (*.json)")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as output:
                    output.write(pc.dumps(self.fields))
            except OSError as error:
                QMessageBox.warning(self, "Không lưu được hồ sơ", str(error))

    def compare_profile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn hồ sơ cũ", "", "JSON (*.json)")
        if path:
            try:
                with open(path, encoding="utf-8") as source:
                    data = source.read(4097)
                if len(data) > 4096:
                    raise ValueError
                old = pc.loads(data)
            except (OSError, ValueError, RecursionError):
                QMessageBox.warning(self, "Lỗi", "Không đọc được hồ sơ HxPC1 hợp lệ.")
                return
            QMessageBox.information(self, "Đối chiếu PC", pc.compare(old, self.fields))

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
