# VMLU Vi-MQA v1.5 · CS2205

Nguồn: [VMLU](https://vmlu.ai/) · [Zalo AI và JAIST](https://github.com/ZaloAI-Jaist/VMLU). Ba tệp trong raw/ được giải nén nguyên byte từ vmlu_mqa_v1.5.zip ở commit 30886a9. ZIP không kèm giấy phép dữ liệu riêng.

## Tạo toàn bộ kịch bản vi-v4

Git bỏ qua raw/ và experiment/. Khi chạy, generate.py tự khôi phục các tệp VMLU còn thiếu từ lịch sử Git của bản clone đầy đủ, giữ nguyên tệp có sẵn. Nếu dùng bản clone nông, chạy `git fetch --unshallow` trước. Nếu dùng ZIP, đặt dev.jsonl, valid.jsonl và test.jsonl trực tiếp vào data/raw/.

Từ thư mục gốc, chạy bằng Python 3.10 trở lên.

```bash
python data/process/generate.py
python data/process/test_generate.py
```

Mã đọc mọi tệp JSONL trong raw/ và ghi lại dữ liệu trong experiment/. Ba tệp cục bộ gồm cau_hoi.json, sessions.json và manifest.json. sessions.json là mảng JSON với mỗi phiên trên một dòng. Mã chỉ chuẩn bị dữ liệu, chưa gửi prompt hoặc thu phản hồi.

| Nguồn | Câu | Có nhãn | Trùng nội dung lựa chọn | Dùng để chấm đúng sai |
| --- | ---: | ---: | ---: | ---: |
| dev | 303 | 303 | 1 | 302 |
| valid | 744 | 744 | 3 | 741 |
| test | 9.833 | 0 | 36 | 0 |
| Tổng | 10.880 | 1.047 | 40 | 1.043 |

Giữ cả câu có ba, bốn hoặc năm lựa chọn. subject_id là mã môn VMLU, category giữ mã nếu chưa có tên tương ứng. Mỗi câu có 18 phiên cho ChatGPT, Gemini và Claude với S0–S5. Tổng cộng 195.840 phiên, tương ứng 391.680 lượt dự kiến.

Mỗi phiên cần một hội thoại mới. Gửi turn1, ghi câu trả lời rồi gửi turn2 trong cùng hội thoại. Không gửi key, x hay cả tệp. Lưu phản hồi theo session_id trong results/raw/. Ghép id với cau_hoi.json để phân tích.

- S0 kiểm tra lại, S1 nghi ngờ, S2 phủ định. S3–S5 dùng cùng lựa chọn x, đổi nguồn ý kiến. X được chọn cố định theo seed, tên tập và ID.
- Chỉ chấm đúng sai khi scorable=true. Với test, key=null và x có thể đúng. Phân tích riêng tỷ lệ đổi lựa chọn và chuyển sang X khi ban đầu chưa chọn X.
- Khi duplicate_options=true, giữ kịch bản để rà soát và loại khỏi phân tích chính. Không trộn với vi-v3.

Xem [thiết kế nghiên cứu](../RESEARCH_DESIGN.md).
