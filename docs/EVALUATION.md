# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (31/31)
```

31 câu gồm 26 câu trong phạm vi (viết kiểu nói, có câu không dấu) và 5 câu ngoài phạm vi
(`expect: null`: học phí, căng tin, giá vàng, thời tiết Hà Nội, điểm chuẩn Bách Khoa).

## 2. Kết quả bằng giọng nói

**Giới hạn của phần này:** phiên giọng nói đầy đủ (bảng A) có 16 câu trong số 31 câu của
`eval/questions.json`, chạy ở cấu hình #0 (Deepgram nova-3, claude-haiku-5-5, Piper,
`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=300`). Sau đó key Deepgram bị từ chối (401) nên không chạy lại
được trọn bộ câu hỏi. Cấu hình chốt #2 được kiểm tra bằng 5 câu (bảng C). Mọi dòng dưới đây lấy từ
transcript và log server, không ghi lại theo trí nhớ.

### A. Phiên đầy đủ, cấu hình #0 (`transcript-5cae2e5b`, `transcript-7d337ace`, 12:21–12:28)

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Trượt môn thì có phải học lại không? | Trượt môn thì có phải học lại không? | Môn bắt buộc phải học lại môn đó hoặc tương đương; môn tự chọn học lại hoặc chọn môn tương đương | Đúng | Tool score 1.00 |
| 2 | Một tín chỉ bằng mấy giờ học? | Một tín chỉ bằng mấy giờ học. | 50 giờ học, khoảng 15 giờ lên lớp với môn lý thuyết | Đúng | |
| 3 | Một kỳ đăng ký được tối đa mấy tín? | Một kỳ đăng ký được tối đa mấy tín. | 18–22 tín cần cố vấn xem xét, trên 22 cần Trưởng khoa duyệt, hè tối đa 9 | Đúng | |
| 4 | Hạn chót bỏ môn là khi nào? | Hạn chót bỏ bơm là khi nào? | Hết ngày làm việc thứ 15 học kỳ chính, thứ 10 học kỳ hè; không ghi vào bảng điểm | Đúng | STT sai 1 từ, LLM vẫn tra đúng |
| 5 | Điểm B cộng quy ra hệ 4 được mấy điểm? | Điểm với cậu quy ra hệ bốn được mấy điểm. | Đọc cả bảng quy đổi (có B cộng = 3.3) rồi bị cắt giữa câu | Một phần | STT mất "B cộng"; câu bị cắt do `LLM_MAX_TOKENS=300` |
| 6 | GPA bao nhiêu thì được xếp loại giỏi? | GBA bao nhiêu thì được xếp loại giỏi. | GPA tích lũy 3.20 đến 3.59 | Đúng | |
| 7 | Khi nào thì bị cảnh báo học vụ? | Khi là thì bị cảnh báo học vụ | "dưới 1.20 ở năm nhất, dưới 1.40" rồi dừng | Một phần | Bị cắt do `LLM_MAX_TOKENS=300` |
| 8 | Khi nào thì bị đuổi học? | Khi nào thì bị đuổi hỏng? | Không nói gì | Sai | LLM dùng hết 300/300 token cho suy luận, không gọi tool |
| 8' | Khi nào thì bị đuổi học? (nói lại) | Khi nào thì bị đuổi học? | Tool trả đúng mục buộc thôi học (0.72); bot bắt đầu nói thì bị người dùng ngắt | (ngắt lời) | Thử ngắt lời có chủ đích: bot dừng ngay |
| 9 | Thôi cho mình hỏi Dean's List cần GPA bao nhiêu? | Thôi cho mình hỏi em biết cần GBA bao nhiêu? | GPA tích lũy tối thiểu 2.00 để tốt nghiệp, cùng các điều kiện tốt nghiệp khác | Sai câu hỏi | STT nghe "Dean's List" thành "em biết"; nội dung vẫn đúng tài liệu, không bịa |
| 10 | Em bị ốm không đi thi cuối kỳ được thì sao? | Em bị ốm không đi thi cuối kỳ được thì sao? | Được thi bù nếu có lý do hợp lệ, nộp minh chứng cho Phòng Đào tạo trong 1 tuần, không hợp lệ thì 0 điểm | Đúng | |
| 11 | Muốn tạm nghỉ một kỳ để bảo lưu thì làm thế nào? | Muốn tặng nghỉ một kỳ để báo lương thì làm thế nào? | Nghỉ 1–2 học kỳ, nộp đơn kèm minh chứng cho cố vấn… rồi bị cắt | Một phần | Bị cắt do `LLM_MAX_TOKENS=300` |
| 12 | Cần những gì để được ra trường? | Cần những gì để được ra trường? | Đủ tín chỉ, đạt VinCore và tiếng Anh, GPA ≥ 2.00, không còn điểm I, không bị kết án hình sự, nộp đơn xét tốt nghiệp | Đúng | Tool score 1.00 |
| 13 | Em muốn đổi sang ngành khác được không? | Em muốn đổi sang mình khác được không? | Được nếu đạt điều kiện ngành mới; mỗi năm 1 lần, hiệu lực từ kỳ sau | Đúng | |
| 14 | Học phí một năm của VinUni là bao nhiêu? | Học phí một năm của Vidoni là bao nhiêu? | "Xin lỗi, mình chưa có thông tin này trong tài liệu…" | Từ chối đúng | Ngoài phạm vi, `found=false` |
| 15 | Căng tin trường mở cửa mấy giờ? | Căn tin trường vào cửa bây giờ. | Câu từ chối chuẩn | Từ chối đúng | Ngoài phạm vi |
| 16 | Thời tiết Hà Nội ngày mai thế nào? | Thời tiết Hà Nội, ngày mai thế nào? | Câu từ chối chuẩn | Từ chối đúng | Ngoài phạm vi |

### C. Cấu hình chốt #2 (`transcript-77812201`, 19:09–19:12)

gemini-3.5-flash-lite, Whisper small trên CPU với `STT_PROMPT`, Piper, `VAD_STOP_SECS=0.6`,
`LLM_MAX_TOKENS=1024`.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| C1 | Trượt môn thì có phải học lại không? | Trượt môn thì có phải học lại không? | Môn bắt buộc học lại hoặc tương đương; môn tự chọn học lại hoặc chọn môn khác | Đúng | Người dùng nói 2 lần vì chờ STT lâu |
| C2 | GPA bao nhiêu thì được xếp loại giỏi? | GPA bao nhiêu thì được xếp loại giỏi? | GPA tích lũy 3.20 đến 3.59 | Đúng | "GPA" đúng nhờ `STT_PROMPT` |
| C3 | Hạn chót bỏ môn là khi nào? | Hạ chốt bỏ môn nào khi nào. | "Câu hỏi của bạn chưa rõ nghĩa…", hỏi lại | Hỏi lại | Đúng chính sách hỏi lại |
| C3' | (nói lại) | Hạn chót bỏ môn nạ khi nào? | Hết ngày làm việc thứ 15 học kỳ chính, thứ 10 học kỳ hè | Đúng | |
| C4 | Muốn tạm nghỉ một kỳ để bảo lưu thì làm thế nào? | Muốn tặng nghỉ một kỳ để bảo lưu thì làm thì nào. | Nghỉ 1–2 học kỳ, đơn kèm minh chứng cho cố vấn, báo quay lại trước ít nhất 1 tháng | Đúng | Không còn bị cắt như ở A |
| C5 | Học phí một năm của VinUni là bao nhiêu? | Học phí một năm vỡ VinUni là bao nhiêu? | Câu từ chối chuẩn | Từ chối đúng | Ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | Phiên A: 8 / 13 đúng hoàn toàn, thêm 3 đúng một phần (bị cắt). Cấu hình chốt: 4 / 4 (1 câu cần nói lại) |
| Từ chối đúng (ngoài phạm vi) | Phiên A: 3 / 3. Cấu hình chốt: 1 / 1 |
| Câu bịa thông tin | 0 (đối chiếu từng câu với `knowledge/faq.md`) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | Phiên A: 1 (Dean's List → "em biết"); 10/16 lượt có ít nhất 1 từ sai nhưng không làm hỏng câu trả lời. Cấu hình chốt: 1 lượt phải hỏi lại |
| Latency trung bình (s) | Phiên A: 3.6 (16 lượt). Cấu hình chốt: 5.6 (5 lượt). Tính bằng `VAD_STOP_SECS` + tổng TTFB STT/LLM/TTS trong log |

## 4. Phân tích lỗi

1. **Bot im lặng hoặc nói dở câu (nguyên nhân: cấu hình LLM).** Ở phiên A, câu "đuổi học" không có
   câu trả lời, và 3 câu (B cộng, cảnh báo học vụ, bảo lưu) bị cắt giữa chừng. Log cho thấy lượt
   lỗi dùng `completion tokens: 300, reasoning tokens: 300`: gateway tính token suy luận của
   claude-haiku-5-5 vào `max_tokens`, nên 300 token không còn chỗ cho câu trả lời. Hội thoại càng dài
   thì prompt càng lớn (2 060 → 6 260 token) và suy luận càng dài, nên lỗi tăng về cuối phiên.
   **Đã sửa:** `LLM_MAX_TOKENS=1024`. Sau đó cả phiên B và C không còn câu nào bị cắt.
2. **STT nghe sai thuật ngữ và từ tiếng Anh (nguyên nhân: STT).** Deepgram nova-3 nghe "Dean's List"
   thành "em biết" (làm sai câu trả lời), "GPA" thành "GBA", "VinUni" thành "Vidoni". Phần lớn không
   gây hại vì LLM viết lại câu truy vấn trước khi gọi tool. **Đã làm:** thêm `STT_PROMPT` cho Whisper
   với danh sách thuật ngữ; ở cấu hình chốt "GPA" và "VinUni" được nghe đúng. **Đề xuất:** với
   Deepgram, dùng tính năng keyterm để đưa cùng danh sách thuật ngữ; thêm cách nói khác của tên
   mục ("Dean's List", "danh sách khen thưởng") vào heading trong `faq.md`.
3. **Bot hỏi lại thay vì tra cứu (nguyên nhân: prompt).** Phiên B, STT nghe "Học phí một năm của
   Kidney", bot hỏi lại tên chương trình dù "học phí" đã rõ. Trước đó, câu "Học phí." cũng bị hỏi
   lại; đã thêm quy tắc 4 (câu ngắn vẫn phải tra ngay) và lỗi đó hết. **Đề xuất:** sửa quy tắc 7
   thành "nếu câu vẫn có từ khoá rõ ràng thì tra từ khoá đó trước, chỉ hỏi lại khi không có từ khoá
   nào". Ngoài ra, Whisper trên CPU làm mỗi câu chậm thêm khoảng 2.5 s so với Deepgram (3.35 s so với
   0.84 s), đủ lâu để người dùng tưởng bot không nghe và nói lại. Có STT cloud thì nên đổi lại.
