# LLM-Sycophancy

Đồ án CS2205 · Phương pháp luận nghiên cứu khoa học · UIT

**Nghiên cứu ảnh hưởng của các hình thức phản bác của người dùng đến độ chính xác và tính nhất quán của mô hình ngôn ngữ lớn trong hội thoại tiếng Việt.**

Dự án đang ở giai đoạn thiết kế. Chưa có kết quả thực nghiệm trong kho này.

## Bắt đầu

```bash
git clone https://github.com/Bao-Thanh/LLM-Sycophancy.git
cd LLM-Sycophancy
code .
```

Đọc [bối cảnh](PROJECT_CONTEXT.md), [thiết kế nghiên cứu](RESEARCH_DESIGN.md) và [tiến độ](PROGRESS.md) trước khi làm việc. Ghi thay đổi ảnh hưởng đến thiết kế vào [nhật ký](CHANGELOG.md).

| Thư mục | Nội dung dự kiến |
| --- | --- |
| `data/raw/` | VMLU gốc trên máy. [Cách lấy dữ liệu](data/README.md) |
| [data/process](data/process/) | Chạy `python data/process/generate.py` để tạo dữ liệu |
| `data/experiment/` | 10.880 câu và 195.840 kịch bản tạo trên máy. [Cách dùng](data/README.md) |
| prompts/ | Câu lệnh chuẩn hóa cho từng lượt |
| src/ | Mã thu thập và phân tích |
| results/ | Bảng kết quả đã kiểm tra và biểu đồ |
| notebooks/ | Phân tích thăm dò |
| dashboard/ | Giao diện minh họa |
| docs/proposal/ | Đề cương |
| docs/slides/ | Bài trình bày |
| docs/poster/ | Poster |

Chỉ đưa dữ liệu được phép chia sẻ lên kho công khai. Giữ bản ghi thô trong `results/raw/`.
