# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```text
Mic ─► WebRTC (SmallWebRTC) ─► VAD Silero ─► STT ─► LLM (qua gateway) ◄──► search_knowledge ─► knowledge/faq.md
                                                     │
Loa ◄── WebRTC ◄──────────── TTS Piper (trên máy) ◄──┘
                     transcript ─► logs/transcript-<session>.jsonl (chỉ chữ, không audio, không key)
```

Người dùng nói vào trình duyệt (`/client`), âm thanh đi qua WebRTC tới server Pipecat. VAD Silero
phát hiện lúc bắt đầu và kết thúc câu, STT chuyển thành chữ. LLM quyết định gọi tool
`search_knowledge`, tool tìm trong knowledge base bằng từ khoá (IDF, bỏ dấu tiếng Việt), rồi LLM
trả lời chỉ từ kết quả tool. TTS Piper đọc câu trả lời và gửi lại qua WebRTC. Câu của người dùng và
của bot được ghi vào `logs/transcript-*.jsonl` để đánh giá.

**Domain:** quy chế học vụ đại học chính quy của VinUniversity, tóm tắt từ văn bản chính thức
"Academic Regulations for Full-Time Undergraduate Programs" (VU_HT03.EN, V8.1, 30/10/2024).
**Người dùng mục tiêu:** sinh viên VinUni cần hỏi nhanh bằng giọng nói về quy định học tập.
**Phạm vi trả lời:** tín chỉ, học kỳ, đăng ký và bỏ/rút môn, thang điểm và GPA, học lại, xếp loại
học lực, cảnh báo/quản chế/buộc thôi học, Dean's List, điểm danh, thi bù, điểm I, phúc khảo, bảo
lưu, tốt nghiệp và xếp hạng bằng, chuyển ngành, song bằng, chuyển tín chỉ. Ngoài phạm vi (học phí,
căng tin, thời tiết, điểm chuẩn trường khác…) bot từ chối.

## 2. Thành phần và cấu hình chốt

Cấu hình chốt là cấu hình #2 ở mục 4 (cấu hình đang chạy được trên máy hiện tại).

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | `whisper` (faster-whisper `small`, chạy CPU, int8) | `STT_PROMPT` liệt kê thuật ngữ (GPA, tín chỉ, bảo lưu, VinUni…), `HF_HUB_OFFLINE=1` | Key Deepgram bị từ chối (401) lúc 18:51 và không lấy lại được; Whisper chạy trên máy, không cần key. Đổi lại chậm hơn Deepgram nova-3 khoảng 2.5 s mỗi câu (mục 4). Có key Deepgram thì đổi lại `STT_PROVIDER=deepgram`, `STT_MODEL=nova-3` |
| LLM | `gemini-3.5-flash-lite` qua gateway LiteLLM tương thích OpenAI (`LLM_BASE_URL`) | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=1024` | Nhanh hơn claude-haiku-5-5 khoảng 0.2 s mỗi lượt LLM, gọi tool đúng 5/5, không bịa. `gemini-3.5-flash` bị 429 trên gateway. 1024 token vì gateway tính cả token suy luận vào giới hạn, 300 làm bot im lặng hoặc bị cắt câu |
| TTS | `piper` giọng `vi_VN-vais1000-medium` (chạy trên máy) | `TTS_SPEED=1.0` | Gateway không hỗ trợ TTS (500); Gemini TTS bản miễn phí chỉ 10 lượt/ngày và đã hết. Piper không giới hạn, TTFB 0.18–0.23 s |
| VAD / turn-taking | Silero VAD + bộ phát hiện hết lượt của Pipecat, cho phép ngắt lời | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.2 s nhanh hơn 1 s nhưng chia câu thành nhiều mảnh ở 2/5 lượt (mục 4); 0.6 s không chia mảnh lần nào |
| Knowledge base | 26 mục hỏi đáp trong `knowledge/faq.md`, nguồn VU_HT03.EN V8.1 | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | `voice-agent eval` đạt 100% (31/31, gồm 5 câu ngoài phạm vi). Top 3 cho LLM đủ ngữ cảnh khi STT nghe sai một từ; ngưỡng 0.2 trả `found=false` cho cả 5 câu ngoài phạm vi |

## 3. Grounding và an toàn

System prompt (`src/voice_agent/prompts.py`) bắt buộc:

- Mọi câu hỏi kiến thức phải gọi `search_knowledge` trước, chỉ dùng thông tin tool trả về, không
  thêm con số, tỉ lệ, mốc thời gian hay ví dụ nào không có trong kết quả. Quy tắc này thêm sau khi
  thấy bot bịa "vắng quá 20%–30%" lúc test bằng giọng nói.
- Câu ngắn hoặc chỉ là từ khoá ("học phí", "bảo lưu") vẫn phải tra ngay, không hỏi lại trước.
  Thêm sau khi bot hỏi lại thay vì tra câu "Học phí.".
- Khi tool trả `found=false`: nói đúng câu "Xin lỗi, mình chưa có thông tin này trong tài liệu."
  rồi mời hỏi câu khác, không tự kể tên chủ đề mà tool chưa xác nhận.
- Chỉ hỏi lại khi câu nghe được không thành nghĩa; hỏi một câu ngắn, không đoán.
- Câu trả lời để đọc: không markdown, emoji, bảng, gạch đầu dòng; tối đa 3 câu ngắn.

Chào hỏi, cảm ơn, tạm biệt thì không cần tool. Retrieval có ngưỡng `KB_MIN_SCORE`, nên câu ngoài
phạm vi nhận `found=false` thay vì một kết quả gần đúng. Kiểm tra bằng giọng nói: 0 câu bịa trong
cả 3 cấu hình, 5/5 câu ngoài phạm vi được từ chối đúng.

Log và dữ liệu: transcript chỉ ghi chữ (không ghi audio). Log server chỉ in 4 ký tự đầu và cuối
của key (`mask_secret`). `.env` (chứa key) và `logs/` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Mỗi cấu hình hỏi bằng giọng nói cùng 5 câu: trượt môn có phải học lại, GPA bao nhiêu thì xếp loại
giỏi, hạn chót bỏ môn, thủ tục bảo lưu, và học phí (ngoài phạm vi). Latency = `VAD_STOP_SECS` +
STT + LLM lượt 1 (quyết định gọi tool) + LLM lượt 2 (trả lời sau tool) + TTS, lấy từ TTFB trong log
server (Whisper không báo TTFB nên dùng processing time). Đây là ước tính từ log, không phải bấm
giờ end-to-end. "Bị cắt lời" = số câu của người dùng bị VAD chia thành nhiều mảnh.

Baseline #0 không phải `.env.example` gốc (STT/TTS OpenAI) vì key team chỉ dùng được cho LLM qua
gateway. Baseline là cấu hình đầu tiên chạy được bằng giọng nói.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: Deepgram nova-3, claude-haiku-5-5, Piper, `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=300` | 3.9 | 0 | 4/5 | Câu bảo lưu bị cắt giữa chừng. Trong cả phiên 16 câu: 2 lần im lặng và 3 câu bị cắt vì token suy luận ăn hết 300 token |
| 1 | `VAD_STOP_SECS=0.2`, `LLM_MAX_TOKENS=1024` | 2.6 | 2 | 5/5 (3/5 lần đầu) | STT TTFB 0.84 → 0.43 s. Câu học phí bị chia 3 mảnh. 2 câu phải nói lại do STT sai |
| 2 | `LLM_MODEL=gemini-3.5-flash-lite`, `STT_PROVIDER=whisper` (small, CPU), `LLM_MAX_TOKENS=1024` | 5.6 | 0 | 5/5 (4/5 lần đầu) | LLM nhanh hơn (0.83 + 0.66 s so với 1.06 + 0.89 s) nhưng Whisper mất 3.35 s mỗi câu. Nghe đúng "GPA", "VinUni" nhờ `STT_PROMPT` |
| 3 | `LLM_MODEL=gemini-3.5-flash` | không đo được | 0 | 0/5 | Gateway trả 429 "No deployments available" ở mọi lượt, có lượt chờ 11.8 s; bot im lặng |

Chi tiết latency theo thành phần (trung bình 5 lượt có gọi tool):

| Thành phần | #0 | #1 | #2 |
| --- | ---: | ---: | ---: |
| STT | 0.84 | 0.43 | 3.35 |
| LLM lượt 1 | 1.06 | 0.90 | 0.83 |
| LLM lượt 2 | 0.89 | 0.86 | 0.66 |
| TTS | 0.23 | 0.18 | 0.19 |

Số của #0 ở bảng trên lấy trung bình cả 16 lượt của phiên đó; latency 3.9 s ở bảng chính tính trên
đúng 5 câu chung.

Sửa riêng `LLM_MAX_TOKENS` 300 → 1024 (giữ nguyên cấu hình #0): câu "Khi nào thì bị cảnh báo học
vụ?" bị cắt sau "dưới 1.40" ở #0, sau khi sửa trả lời đủ 4 mốc GPA và các điều kiện còn lại
(thử bằng tin nhắn văn bản, 278 token đầu ra).

Kết luận cấu hình chốt và trade-off: chốt #2 vì đây là cấu hình duy nhất còn chạy được sau khi key
Deepgram bị thu hồi, và nó trả lời đúng 5/5, không bịa, không chia mảnh câu. Trade-off là latency
5.6 s, gần gấp đôi #0, gần như hoàn toàn do Whisper trên CPU. Nếu có lại STT cloud, cấu hình nên
dùng là Deepgram nova-3 + gemini-3.5-flash-lite + `LLM_MAX_TOKENS=1024` + `VAD_STOP_SECS` 0.6
(ước tính khoảng 3.3 s, tổ hợp này chưa đo trực tiếp). Không chọn `VAD_STOP_SECS=0.2`: nhanh hơn
1 s nhưng chia câu ở 2/5 lượt; người nói ngập ngừng sẽ bị trả lời theo nửa câu.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có: học phí, căng tin, thời tiết đều nhận `found=false` và câu từ chối chuẩn (5/5 câu qua 3 cấu hình) |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Có: "Hạt chót bỏ mun", "Hạ chốt bỏ môn nào khi nào" → bot hỏi lại, người dùng nói lại thì trả lời đúng. Có 1 lần hỏi lại thừa ("Học phí … của Kidney": nên tra "học phí" luôn) |
| Người dùng ngắt lời | Bot dừng nói ngay, trả lời câu mới | Có: lúc 12:25:29 người dùng chen "Thôi cho mình hỏi…", bot dừng câu đang nói và xử lý câu mới (`ALLOW_INTERRUPTIONS=true`) |
| Provider lỗi 401/429/timeout | Báo bằng giọng nói rằng hệ thống đang lỗi, mời thử lại; log lỗi | Đã gặp nhưng chưa xử lý tốt: Deepgram 401 và gateway 429 chỉ ghi log `ErrorFrame`, bot im lặng. `voice-agent check --online` phát hiện được key hỏng trước khi chạy. Đề xuất: bắt lỗi provider và phát câu báo lỗi cố định |
| Người dùng im lặng lâu | Sau khoảng 15 s nhắc nhẹ một lần, rồi chờ | Chưa cài: pipeline không có idle timeout, bot im lặng chờ cho tới khi người dùng nói hoặc ngắt kết nối |

## 6. Reproducibility

- Python 3.12.3, `pipecat-ai` 1.18.0 với extra
  `openai,anthropic,deepgram,cartesia,google,piper,runner,silero,webrtc,whisper`,
  `faster-whisper` 1.2.1, `piper-tts` 1.9.1.
- Model: LLM `gemini-3.5-flash-lite` (và `claude-haiku-5-5` ở #0, #1) qua gateway LiteLLM của lớp;
  STT `small` của faster-whisper (Hugging Face `Systran/faster-whisper-small`), Deepgram `nova-3` ở
  #0, #1; TTS Piper `vi_VN-vais1000-medium`.
- Lệnh: `pip install -e ".[dev]"`, điền `.env` theo `.env.example`, `voice-agent check --online`,
  `voice-agent eval`, `voice-agent run`, mở `http://localhost:7860/client` bằng Chrome.
- Phần cứng khi đo: laptop Intel Core i7-12700H, RAM 8 GB, Windows 11; Whisper chạy CPU (có
  RTX 3050 nhưng không cài CUDA nên ép `device="cpu"`). Mạng Wi-Fi gia đình tại Việt Nam; LLM gọi
  gateway trên Railway nên latency LLM dao động theo tải của gateway dùng chung.
- Đo ngày 12/12/2026: #0 lúc 12:21–12:28, #1 12:34–12:37, #3 12:40–12:42, #2 19:09–19:12.
