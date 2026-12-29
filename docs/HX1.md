# HX1 · Bản dự thảo

## Dữ liệu

Chuỗi ASCII phân biệt hoa thường gồm năm trường phân cách bởi dấu gạch ngang.

| Trường | Quy ước |
|---|---|
| Phiên bản | Hx1 |
| Loại | DPC máy bàn, LTP laptop, PHN điện thoại, TAB máy tính bảng, SRV máy chủ, VM máy ảo, UNK chưa rõ |
| Hệ điều hành | WIN Windows, LNX Linux, MAC macOS, AND Android, IOS iOS, UNK chưa rõ |
| Dấu vân tay | 32 ký tự hex |
| Kiểm tra | CRC32 theo zlib của bốn trường đầu gồm các dấu nối giữa chúng, 8 ký tự hex |

Ví dụ giả lập cho máy bàn Windows

```text
Hx1-DPC-WIN-0123456789ABCDEF0123456789ABCDEF-76A08246
```

QR chứa chính xác chuỗi trên, không thêm URL, khoảng trắng hay dữ liệu riêng. Bộ đọc PNG nhận một QR, chiều rộng và cao tối đa 4096 pixel. Mọi định dạng mới đăng ký bằng `register(name, encoder, decoder)` phải thỏa `decode(encode(device, name), name) == device`. Không thay thế tên đã có.

## Nhận diện

Windows đọc UUID SMBIOS qua CIM, loại giá trị rỗng, sai cú pháp, toàn 0 hoặc toàn F. Ghép tiền tố ASCII `HX1:SMBIOS:` với 16 byte UUID theo thứ tự chuẩn UUID.bytes, lấy 16 byte đầu của SHA-256. Không xuất UUID gốc. Phân loại theo ChassisTypes, trả UNK khi thiếu hoặc mâu thuẫn. Các thiết bị lai có thể bị phân loại sai.

So sánh dấu vân tay trong cùng phương thức nhận diện. Loại máy và hệ điều hành có thể làm thay đổi chuỗi đầy đủ dù dấu vân tay giữ nguyên. UUID trùng hoặc máy ảo sao chép có thể cho cùng kết quả. CRC chỉ phát hiện lỗi nhập liệu. Mã không chứng minh quyền sở hữu thiết bị.

Chưa quy định nguồn định danh di động. Khi bổ sung cần ghi rõ phạm vi theo ứng dụng, người dùng hoặc thiết bị, cùng điều kiện đặt lại. Hãng, dòng máy và model là thông tin mô tả dự kiến, không đưa vào dấu vân tay. Thay đổi cấu trúc cần phiên bản mới và giữ bộ đọc HX1.

## Quy ước cho PC

Tiền tố Hx và số phiên bản 1 tạo thành Hx1. Đây là quy ước của dự án. Mã HX1 cũ được kiểm tra CRC theo đúng chuỗi cũ trước khi chuyển sang Hx1 và tính lại CRC. Dấu vân tay vẫn dùng tiền tố nội bộ HX1:SMBIOS: để duy trì tương thích.

Đọc [UUID SMBIOS Type 1](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-computersystemproduct) và [ChassisTypes](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-systemenclosure) qua CIM. Dự án nhóm loại vỏ máy theo bảng sau.

| Nhóm | ChassisTypes |
|---|---|
| DPC | 3–7, 13, 15, 16, 24, 35, 36 |
| LTP | 8–10, 14, 31, 32 |
| TAB | 30 |
| SRV | 17, 23 |

Máy chuyển đổi và tháo rời được xếp vào nhóm laptop theo quy ước của dự án.
