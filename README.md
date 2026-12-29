# HxMachineID

Chuẩn định danh thiết bị đa nền tảng cho máy tính để bàn, laptop, điện thoại và máy tính bảng. Text và QR biểu diễn cùng một mã định danh, có thể bổ sung định dạng mới độc lập với thuật toán nhận diện.

**Bản thử nghiệm Hx1 ưu tiên PC Windows.** Giao diện PySide6 tự đọc thông tin máy, hiển thị mã và QR, cho phép sao chép Text, lưu PNG và đọc lại. Nhận diện Windows đã được kiểm thử bằng dữ liệu mô phỏng. Các nền tảng khác chỉ hỗ trợ xử lý mã có sẵn.

## Mở giao diện trên Windows

Từ thư mục dự án, dùng Python 3.10 trở lên trong môi trường ảo.

```powershell
python -m pip install -e ".[desktop]"
python -m hxmachineid.gui
```

Máy bàn có đầu mã `Hx1-DPC-WIN-`, laptop dùng `Hx1-LTP-WIN-`. Khi không rõ loại máy, ứng dụng dùng `UNK`. Nếu thiếu UUID hợp lệ, ứng dụng báo lỗi và không tạo mã giả.

## Chạy từ thư mục dự án

Dùng Python 3.10 trở lên trong môi trường ảo. Cài thư viện trước khi chạy thử.

```sh
python -m pip install -e ".[qr]"
python -m hxmachineid --demo --qr demo.png
python -m hxmachineid --read demo.png
python -m unittest discover -s tests -v
```

Hai lệnh dùng ảnh mẫu phải in cùng một chuỗi. Để tạo tem cho máy Windows hiện tại, chạy lệnh sau với tên tệp mới.

```sh
python -m hxmachineid --qr machine.png
```

Bỏ tùy chọn `--qr` để chỉ in Text. Có thể nhập lại chuỗi đầy đủ bằng `--text` và xuất lại QR. Chương trình từ chối ghi đè ảnh đã có.

## Tích hợp

```python
from hxmachineid import decode, encode

device = decode("Hx1-DPC-WIN-0123456789ABCDEF0123456789ABCDEF-76A08246")
png = encode(device, "qr")
assert decode(png, "qr") == device
```

Mã có thể bị sao chép và liên kết giữa các lần sử dụng. Chỉ chia sẻ với bên cần nhận diện thiết bị. Không đăng mã thật vào Issues. HxMachineID xử lý tại máy và không cấp giấy phép phần mềm.

Xem [đặc tả HX1](docs/HX1.md) và [kế hoạch phát triển](docs/TODO.md).

[© 2026 HxTruongVn. Bảo lưu mọi quyền.](COPYRIGHT.md)
