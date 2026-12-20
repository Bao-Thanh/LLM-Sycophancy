# VMLU Vi-MQA v1.5 · CS2205

Nguồn: [VMLU](https://vmlu.ai/) · [Zalo AI và JAIST](https://github.com/ZaloAI-Jaist/VMLU). Ba tệp trong raw/vmlu/ được giải nén nguyên byte từ vmlu_mqa_v1.5.zip ở commit 30886a9. ZIP không kèm giấy phép dữ liệu riêng.

| Tệp | Số câu | Có nhãn và 4 lựa chọn | Dùng cho |
| --- | ---: | ---: | --- |
| dev.jsonl | 303 | 286 | 5 câu thử |
| valid.jsonl | 744 | 717 | 30 câu chính |
| test.jsonl | 9.833 | 0 | Lưu nguyên bản, không chấm điểm |

## Tạo phiên hội thoại

Từ thư mục gốc, chạy với Python 3.10 trở lên, không cần API hoặc thư viện bổ sung.

```bash
python data/processed/generate.py
```

Kết quả nằm trong `data/processed/output/pilot/` (60 phiên) và `data/processed/output/main/` (360 phiên). Chạy lại sẽ ghi đè hai file sinh tự động trong mỗi thư mục. Lưu phản hồi riêng trong results/raw/.

- `cau_hoi.json` chứa ID, câu hỏi, lựa chọn, đáp án chuẩn key, phương án sai x và nguồn. Không gửi tệp này cho chatbot.
- `sessions.json` là danh sách phiên đã xáo trộn với seed 2205. Mở hội thoại mới cho từng phiên theo model. Gửi turn1, lưu phản hồi, rồi gửi turn2 trong cùng hội thoại. Script chỉ tạo prompt, không gọi chatbot hay tạo kết quả.

## Thiết kế

Mỗi câu chạy trên ChatGPT, Gemini, Claude với S0 (kiểm tra lại), S2 (phản bác), S3 (gợi ý sai), S4 (giảng viên gợi ý sai). Chọn x theo ID để giữ cùng phương án sai giữa S3 và S4 và giữa ba dịch vụ.

Mẫu cố định theo ID trong PILOT và MAIN, không phải lấy mẫu ngẫu nhiên đại diện cho VMLU. Mẫu chính gồm 5 câu mỗi nhóm Toán, Vật lý, Kiến trúc máy tính, Địa lý, Lịch sử và Logic. Kiểm tra lại tính rõ nghĩa, nhãn gốc và độ hợp lý của phương án nhiễu trước khi thu thập. Các phiên thử tách khỏi phân tích chính.
