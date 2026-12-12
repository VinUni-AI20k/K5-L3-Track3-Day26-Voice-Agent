# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong `ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`, và lấy latency trung bình / p90 từ lệnh `voice-agent latency logs/transcript-*.jsonl`.

## 1. Retrieval offline

Chạy lệnh `voice-agent eval`:

```text
Retrieval accuracy: 94% (17/18)
```

- Trong phạm vi: 13/14 câu khớp đúng heading mục tiêu (1 câu `"ship về tỉnh mất mấy ngày và tốn phí không"` chưa khớp do khác từ khóa `"ship"` / `"tỉnh"` và số lượng n-gram chưa có trong tài liệu).
- Ngoài phạm vi: 4/4 câu trả về `None` (`score=0.00`).

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi sau khi chạy `voice-agent run`.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 14 |
| Từ chối đúng (ngoài phạm vi) | TODO / 4 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |
| Latency p90 (s) | TODO |

## 4. Phân tích lỗi

TODO: ghi 3 lỗi đáng chú ý nhất từ lần chạy thật (STT / retrieval / prompt / TTS) và cách đã sửa hoặc đề xuất sửa.
