# Amazon Image 1500 for Codex

**Cả thư mục ảnh Amazon, cùng một khung 1500 × 1500 mà không méo sản phẩm.**

Kéo ảnh chữ nhật thành ảnh vuông dễ làm méo sản phẩm. Cắt vuông hàng loạt lại dễ mất viền, phụ kiện hoặc chữ in trên hộp. Skill này cho Codex hai cách xử lý rõ ràng: căn ảnh chính trên nền trắng hoặc giữ trọn bố cục ảnh phụ. Ảnh gốc luôn được giữ riêng.

| Chế độ | Kết quả |
| --- | --- |
| **MAIN** | Căn giữa sản phẩm từ ảnh nền trong suốt hoặc nguồn nền trắng sạch; mục tiêu mặc định là 88% cạnh dài của vùng cắt. |
| **Secondary** | Giữ trọn bố cục ảnh lifestyle hoặc infographic, thêm lề trắng khi cần, không cắt chi tiết. |

Xuất JPG hoặc PNG sRGB. Có báo cáo ảnh đã xuất, ảnh bị bỏ qua và ảnh bị phóng lớn. Chạy tại máy xử lý, không cần API key hay Node.js, không ghi đè ảnh gốc, không tự đưa ảnh lên Seller Central.

## Cài và dùng với Codex

Clone repo hoặc chọn **Code → Download ZIP**, rồi chép thư mục `skills/amazon-image-1500` vào `.agents/skills/` trong project hoặc `~/.agents/skills/` cho tài khoản của bạn. Mở lại phiên Codex nếu chưa thấy skill.

> $amazon-image-1500 Chuẩn hóa thư mục ./photos thành ảnh MAIN Amazon 1500 × 1500. Lưu ở ./ready, giữ nguyên màu, tỷ lệ và số món. Báo riêng ảnh nào cần xem lại.

## Chạy trực tiếp trên Windows

Cần Python 3.10 trở lên. Mở PowerShell tại thư mục repo:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\skills\amazon-image-1500\scripts\requirements.txt
.\.venv\Scripts\python.exe .\skills\amazon-image-1500\scripts\amazon_image.py .\photos --output-dir .\ready --mode main --report
```

Trên macOS/Linux dùng `python3 -m venv .venv`, rồi dùng `./.venv/bin/python` và dấu `/` trong đường dẫn. Dùng `--mode secondary` cho ảnh phụ, `--format png` nếu cần ảnh không mất dữ liệu, hoặc `--recursive` để xử lý cả thư mục con. Dùng thư mục đích mới cho mỗi lần lưu báo cáo.

## Biết ảnh nào cần xem lại

Skill không tự tách nền phức tạp, vẽ lại sản phẩm, xóa chữ hay cam kết ảnh sẽ được Amazon duyệt. Với sản phẩm màu trắng, lưới mảnh hoặc trong suốt, nên dùng ảnh tách nền đã kiểm tra. Trước khi đăng, đối chiếu số món, màu, chữ in, viền sản phẩm và [quy định ảnh theo danh mục của Amazon](https://sellercentral.amazon.com/help/hub/reference/external/G1881).
