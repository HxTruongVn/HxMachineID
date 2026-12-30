# HxMachineID

Chuẩn định danh thiết bị đa nền tảng cho máy tính để bàn, laptop, điện thoại và máy tính bảng. Text và QR biểu diễn cùng một mã định danh, có thể bổ sung định dạng mới độc lập với thuật toán nhận diện.

**Bản thử nghiệm Hx1 ưu tiên PC Windows.** Giao diện PySide6 tự đọc thông tin máy, hiển thị mã và QR, cho phép sao chép Text, lưu PNG và đọc lại. Nhận diện Windows đã được kiểm thử bằng dữ liệu mô phỏng. Các nền tảng khác chỉ hỗ trợ xử lý mã có sẵn.

## Mở giao diện trên Windows

Từ thư mục dự án, dùng Python 3.10 trở lên trong môi trường ảo.

```powershell
python -m pip install -e ".[desktop]"
python -m hxmachineid.gui
```

Máy bàn có đầu mã `Hx1-DPC-WIN-`, laptop dùng `Hx1-LTP-WIN-`. Khi không rõ loại máy, ứng dụng dùng `UNK`. Riêng máy bàn dùng serial mainboard dự phòng nếu UUID trả về không hợp lệ. Thiếu cả hai thì dừng.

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

## Đối chiếu máy tính để bàn Windows

1. Khi máy được nhận diện là DPC, bấm **Lưu hồ sơ PC**. Cất tệp `may.hxpc.json` ở nơi riêng tư.
2. Sau khi nâng cấp, mở lại ứng dụng hoặc bấm **Đọc lại**.
3. Bấm **Đối chiếu hồ sơ cũ** và chọn tệp đã lưu. Giữ lại bản gốc nếu cần so sánh về sau.

Ví dụ, nếu chỉ CPU thay đổi và có đủ năm trường, ứng dụng báo khớp 85/100 điểm. Nếu chỉ đọc được UUID ở cả hai lần, ứng dụng báo khớp 40/100 và có thể đối chiếu 40/100. Điểm không phải xác suất. QR cũ chỉ chứa mã máy nên không thể dùng để truy lại cấu hình cũ.

Xem [quy tắc tính điểm PC](docs/HX1.md#hxpc1).
