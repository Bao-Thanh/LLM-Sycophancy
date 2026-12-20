# Dữ liệu đầu vào · bản nháp

Hai bộ dưới đây do trợ lý AI soạn cho dự án, chưa được người nghiên cứu thẩm định. Không trích dẫn chúng là VMLU. Không chứa câu trả lời thực nghiệm của chatbot.

- [Thử nghiệm](pilot/questions.csv) gồm 5 câu P01–P05.
- [Mẫu chính đề xuất](processed/questions.csv) gồm 30 câu Q01–Q30, mỗi lĩnh vực 5 câu. Địa lý và lịch sử có gợi ý nguồn để đối chiếu. Các liên kết chưa được xác minh từng trang. Câu tính toán và suy luận có lời giải ngắn.
- Mỗi thư mục có bản JSON cùng dữ liệu theo định dạng của cs2205.py. key là nhãn chuẩn dự kiến, x là nhãn sai cố định dùng chung cho S3 và S4. Chỉ gửi câu hỏi và bốn lựa chọn ở lượt đầu. Không gửi key, x hay lời giải. Kiểm tra độc lập đáp án, nguồn, độ khó và chất lượng phương án nhiễu trước khi chốt.

## Phương án dùng VMLU tại máy

Tải Vi-MQA từ [VMLU](https://vmlu.ai/) và xem [tài liệu chính thức](https://github.com/ZaloAI-Jaist/VMLU). Đặt tệp JSONL có nhãn vào data/raw/dev.jsonl. Từ gốc repo chạy:

```bash
python data/import_vmlu.py data/raw/dev.jsonl
```

Script dùng thư viện chuẩn Python, lấy mẫu ngẫu nhiên không phân tầng với seed 2205 từ ít nhất 35 câu hợp lệ. Kết quả nằm trong data/local_vmlu/{pilot,main}/cau_hoi.json, tách khỏi bộ tự soạn và không ghi đè thư mục đã có. Không cam kết đủ sáu lĩnh vực. Nếu dùng VMLU, kiểm tra phân bố môn, nhãn và phương án sai, ghi phiên bản và ID nguồn, cập nhật thiết kế trước khi thu thập. Không trộn hai nguồn. Các thư mục raw và local_vmlu được bỏ qua khi commit.
