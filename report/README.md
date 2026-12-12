# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Khắc Khánh, 2A202603472
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Quy chế học vụ đại học chính quy VinUniversity (VU_HT03.EN, V8.1, 30/10/2024)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1_d2W50JwYDJLI9G_w1MTjCMNurb0RM6K/view?usp=sharing

Thư mục chứa video: https://drive.google.com/drive/folders/1SywB6tw0mpU9EvjYD-5OgHsnib8XeF4l?usp=sharing

Quay ngày 12/12/2026 với cấu hình chốt trong `ARCHITECTURE.md` (gemini-3.5-flash-lite, Whisper small
chạy trên máy, Piper).

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Hướng dẫn làm lab; viết `knowledge/faq.md` (tóm tắt từ văn bản quy chế gốc) và `eval/questions.json`; thêm provider TTS Gemini và Piper, STT Whisper cùng test; sửa system prompt; đọc log và transcript để chấm điểm, tính latency; soạn `ARCHITECTURE.md` và `docs/EVALUATION.md` từ số liệu log |
| Tự làm | Chọn domain và cấu hình; chạy các phiên hỏi bằng giọng nói; quay video demo; kiểm tra lại nội dung tài liệu |
