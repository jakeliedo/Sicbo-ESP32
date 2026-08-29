# CLAUDE.md — Sic Bo Mini Promotion Machine

Đây là file ngữ cảnh project. Đọc toàn bộ trước khi làm bất cứ việc gì.

---

## 0. Quy ước làm việc

- **Trả lời bằng tiếng Việt.** Code, tên biến, docstring, log message và commit message bằng **tiếng Anh**.
- Không tạo file ngoài cấu trúc ở mục 3 mà không hỏi trước.
- Không thêm tính năng ngoài phạm vi mô tả trong file này mà không hỏi trước.
- Khi hoàn thành một hạng mục trong mục 11, **cập nhật trạng thái ngay trong file này**.
- Chi tiết phần cứng, quang học, cơ khí: xem `docs/hardware-spec.md`. File đó là nguồn sự thật cho mọi con số vật lý.

---

## 1. Project là gì

Máy mini game khuyến mại đặt trên sàn casino. Khách đã đạt điều kiện được nạp lượt chơi thủ công bởi nhân viên. Máy xóc **3 viên xúc xắc vật lý** trong buồng kín, **camera đọc kết quả**, PC xử lý ảnh và chạy toàn bộ luồng game trên màn hình cảm ứng.

**Đây là game khuyến mại, không phải máy đánh bạc.** Khách không đặt cược tiền, không thể thua. Mọi lượt chơi đều trúng ít nhất giải Khuyến khích. Lượt chơi tách rời hoàn toàn khỏi hệ thống điểm thật và tài khoản tiền thật của khách.

---

## 2. Bảy quy tắc không được vi phạm

Đây là các ràng buộc thiết kế cốt lõi. Nếu một yêu cầu mâu thuẫn với các quy tắc này, **dừng lại và hỏi**, đừng tự ý xử lý.

1. **Kết quả chỉ đến từ xúc xắc vật lý.** Tuyệt đối không có đường dẫn code nào sinh kết quả bằng RNG — kể cả làm fallback khi nhận diện thất bại, kể cả trong chế độ demo trên production build. Nhận diện thất bại thì **xóc lại**, không đoán.
2. **Không ghi đè kết quả nhận diện.** Không có hàm nào cho phép set kết quả từ bên ngoài vision pipeline.
3. **Ghi database trước khi hiển thị giải.** Trừ lượt → lưu kết quả + ảnh → mới hiện kết quả. Tất cả trong một transaction.
4. **Không gọi API TTS lúc runtime.** Toàn bộ âm thanh phải là file đã render sẵn trên đĩa.
5. **Xóc lại không trừ lượt.** Xúc xắc chồng/nghiêng là lỗi của máy, không phải của khách.
6. **Mọi lần nạp lượt phải ghi ID nhân viên + timestamp.**
7. **Không tự ý đổi bảng xác suất hay bảng giải** ở mục 5. Chúng đã được tính toán và kiểm tra.

---

## 3. Cấu trúc repo

Nếu repo còn trống, scaffold đúng cấu trúc này:

```
sicbo-mini/
├── CLAUDE.md
├── README.md
├── pyproject.toml
├── .gitignore
├── config/
│   ├── config.example.yaml        # commit file này
│   ├── config.yaml                # gitignore, tạo từ example
│   └── prizes.yaml                # bảng giải, sửa được không cần đụng code
├── src/sicbo/
│   ├── __init__.py
│   ├── main.py                    # entrypoint, wiring
│   ├── config.py                  # pydantic-settings
│   ├── vision/
│   │   ├── camera.py              # UVC capture, exposure control
│   │   ├── calibrate.py           # chessboard calibration
│   │   ├── detector.py            # dice detection pipeline
│   │   └── types.py               # DiceReading, DetectionError
│   ├── hardware/
│   │   ├── serial_link.py         # RS232 framing + heartbeat
│   │   ├── protocol.py            # command constants
│   │   └── fake.py                # simulator, xem mục 8
│   ├── game/
│   │   ├── rules.py               # bet types, tiers, probability tables
│   │   ├── session.py             # state machine
│   │   └── payout.py
│   ├── db/
│   │   ├── schema.sql
│   │   └── repository.py
│   ├── audio/
│   │   ├── library.py             # clip index + random variant picker
│   │   └── build_library.py       # script sinh thư viện TTS
│   └── web/
│       ├── app.py                 # FastAPI + WebSocket
│       └── static/
│           ├── player/            # UI màn hình khách
│           └── operator/          # UI màn hình nhân viên
├── firmware/esp32c3/              # PlatformIO
│   ├── platformio.ini
│   └── src/main.cpp
├── scripts/
│   ├── calibrate_camera.py
│   ├── capture_dataset.py
│   └── chisquare_report.py
├── tests/
│   ├── test_rules.py
│   ├── test_detector.py
│   └── fixtures/                  # ảnh xúc xắc mẫu
└── docs/
    └── hardware-spec.md
```

---

## 4. Stack và ràng buộc môi trường

| Hạng mục | Giá trị | Ghi chú |
|---|---|---|
| Máy đích | AEWIN MB-8390, AMD A10-4600M, GPU Radeon HD 7660G | Phần cứng 2012 |
| OS đích | **Windows 10 IoT Enterprise LTSC 2021** | Không chạy được Windows 11 |
| Python | 3.11 hoặc 3.12 | |
| Vision | `opencv-python` (bản có GUI, không dùng headless) | Cần cửa sổ debug |
| Backend | FastAPI + uvicorn + WebSocket | |
| DB | SQLite qua `sqlite3` chuẩn, WAL mode | Không cần ORM |
| UI | HTML/CSS/JS thuần, chạy trong Chromium kiosk | |
| Serial | `pyserial` | |
| Firmware | ESP32-C3, Arduino framework qua PlatformIO | |

### Ràng buộc quan trọng

- **Code phải chạy được cả trên Windows lẫn Linux.** Dev có thể diễn ra trên Linux, deploy trên Windows. Không hardcode `COM1` hay `/dev/ttyUSB0` — luôn đọc từ config.
- **GPU rất yếu (Terascale, 2012).** Trong CSS chỉ được animate `transform` và `opacity`. Cấm `backdrop-filter`, `filter: blur()`, box-shadow động, particle system realtime. Hiệu ứng phức tạp phải pre-render thành video hoặc sprite sheet.
- **UI cố định 1920×1080.** Không thiết kế responsive đa kích thước, đây là kiosk màn hình cố định.
- Hệ điều hành sẽ bật **Unified Write Filter** — ổ hệ thống là read-only. Database, ảnh log và mọi thứ cần ghi bền phải nằm ở đường dẫn cấu hình được (`data_dir` trong config), mặc định trỏ sang ổ SSD riêng.

---

## 5. Luật game — KHÔNG ĐƯỢC TỰ Ý SỬA

Ba xúc xắc, 216 tổ hợp đồng xác suất.

### Lớp 1 — Khách chọn trước khi xóc

| Lựa chọn | Điều kiện thắng | Tổ hợp |
|---|---|---|
| `TAI` | Tổng 11–17, không phải bộ ba | 105 |
| `XIU` | Tổng 4–10, không phải bộ ba | 105 |
| `BO_BA` | Ba mặt giống nhau | 6 |

Đoán đúng → **nâng đúng 1 hạng giải** (Khuyến khích → Nhì → Nhất → Đặc biệt; đã ở Đặc biệt thì giữ nguyên).

### Lớp 2 — Hạng giải theo kết quả

**Xét bộ ba trước, sau đó mới xét tổng.**

| Điều kiện | Tổ hợp | Xác suất | Tier |
|---|---|---|---|
| Bộ ba bất kỳ | 6 | 2.78% | `DAC_BIET` |
| Tổng 4 hoặc 17 | 6 | 2.78% | `NHAT` |
| Tổng 5–6 hoặc 15–16 | 30 | 13.89% | `NHI` |
| Tổng 7–14 | 174 | 80.56% | `KHUYEN_KHICH` |

Tổng phải luôn bằng **216**. Viết unit test khẳng định điều này bằng cách duyệt cạn toàn bộ 216 tổ hợp.

### Phân bố tổng 3 xúc xắc (dùng cho test)

```
3:1   4:3   5:6   6:10  7:15  8:21  9:25  10:27
11:27 12:25 13:21 14:15 15:10 16:6  17:3  18:1
```

Giá trị cụ thể của từng hạng giải nằm trong `config/prizes.yaml`, **chưa chốt**. Code phải đọc từ file, không hardcode.

---

## 6. State machine

```
IDLE ──(nhân viên nạp lượt)──> READY
READY ──(khách chọn Tài/Xỉu/Bộ Ba)──> BET_PLACED
BET_PLACED ──(gửi SHAKE)──> SHAKING
SHAKING ──(ESP32 báo DONE)──> READING
READING ──(nhận diện thành công)──> RESULT
READING ──(nhận diện thất bại)──> RESHAKE ──> SHAKING
RESULT ──(hiển thị xong)──> READY nếu còn lượt, ngược lại IDLE
* ──(LID_OPEN hoặc mất heartbeat)──> FAULT
```

- `RESHAKE` **không trừ lượt**. Đếm số lần reshake liên tiếp; quá 5 lần thì vào `FAULT` và báo kỹ thuật.
- Khi khởi động lại, đọc DB: nếu có round ở trạng thái dở dang thì **khôi phục và hiển thị lại kết quả cũ**, không cho xóc lại.

---

## 7. Giao thức PC ↔ ESP32-C3

RS232 qua MAX3232, cổng COM cấu hình trong config. 115200 8N1. Mỗi lệnh kết thúc bằng `\n`.

```
PC   → ESP32:  SHAKE | STATUS | LED:<pattern> | PING
ESP32 → PC:    ACK | BUSY | DONE | LID_OPEN | FAULT:<code> | PONG
```

- Heartbeat `PING`/`PONG` mỗi **1 giây**.
- ESP32 tự ngắt solenoid nếu mất heartbeat quá **3 giây**. Logic này nằm trong firmware, không phụ thuộc PC.
- ESP32 **không** giữ logic thưởng, không biết gì về luật game, không quyết định kết quả.

---

## 8. Chế độ simulator — làm sớm, ưu tiên cao

Phần cứng chưa có. Code phải chạy được đầy đủ mà không cần camera hay ESP32.

Bật bằng `--simulate` hoặc `SICBO_SIMULATE=1`:

- `hardware/fake.py` giả lập ESP32: nhận lệnh, trả `ACK`/`DONE` sau độ trễ ngẫu nhiên 2–4 giây.
- Camera giả lập đọc ảnh từ `tests/fixtures/`, xoay vòng qua các ảnh mẫu.
- Toàn bộ game logic, DB, UI, âm thanh chạy y hệt production.

**Lưu ý quan trọng:** simulator được phép chọn ảnh ngẫu nhiên từ fixtures, nhưng kết quả vẫn phải đi qua **đúng pipeline nhận diện thật** trên ảnh đó. Không được bịa thẳng ra con số — như vậy mới test được cả pipeline. Đây không phải ngoại lệ của quy tắc số 1 ở mục 2.

---

## 9. Pipeline nhận diện

Đầu vào: 1 frame BGR 1920×1080. Đầu ra: `DiceReading(values: tuple[int,int,int])` hoặc raise `DetectionError`.

1. Chờ ổn định — frame-diff dưới ngưỡng liên tục ~500ms.
2. `cv2.undistort` bằng ma trận đã calibrate sẵn.
3. Crop ROI (vùng khay đáp, cấu hình được).
4. Grayscale + **Otsu adaptive threshold** — bắt buộc dùng Otsu, không dùng ngưỡng cố định, vì camera không khóa được phơi sáng.
5. `connectedComponentsWithStats`, lọc theo diện tích và tỉ lệ cạnh → phải ra **đúng 3 khối**, sai số lượng thì raise.
6. Từng khối: đảo ảnh, tìm blob chấm, lọc theo diện tích và độ tròn → đếm. Mỗi viên phải ra 1–6.
7. Yêu cầu **3 frame liên tiếp cho cùng kết quả** mới chốt.

Mọi ngưỡng số học phải nằm trong `config.yaml`, không hardcode trong `detector.py`.

Ngân sách điểm ảnh tham khảo: ~6 px/mm, viên xúc xắc ~240px, mỗi chấm ~48px. Đây là bài toán dễ — nếu phải viện tới machine learning thì nghĩa là lắp đặt hoặc chiếu sáng đang sai, hãy báo lại chứ đừng chuyển sang ML.

---

## 10. Database

SQLite, WAL mode, đặt tại `data_dir` cấu hình được.

```sql
staff          (id, name, pin_hash, role, active)
credit_issues  (id, staff_id, member_ref, plays, note, created_at)
sessions       (id, credit_issue_id, plays_remaining, opened_at, closed_at)
rounds         (id, session_id, state, bet_choice,
                die_1, die_2, die_3, total, tier, upgraded, prize_code,
                image_path, image_sha256, reshake_count,
                started_at, resolved_at)
```

- Ảnh mỗi ván lưu kèm SHA-256, giữ **90 ngày**, có job dọn dẹp.
- `member_ref` chỉ là chuỗi tham chiếu do nhân viên nhập. **Không kết nối tới hệ thống điểm thật, không lưu thông tin cá nhân của khách.**
- `scripts/chisquare_report.py` chạy kiểm định chi-square phân bố tổng theo tháng, phát hiện xúc xắc mòn gây lệch xác suất.

---

## 11. Thứ tự triển khai và trạng thái

| # | Hạng mục | Trạng thái |
|---|---|---|
| 1 | Scaffold repo + config + pyproject | ✅ Xong |
| 2 | `game/rules.py` + unit test duyệt cạn 216 tổ hợp | ⬜ Chưa làm |
| 3 | DB schema + repository | ⬜ Chưa làm |
| 4 | Simulator (`hardware/fake.py` + camera giả) | ⬜ Chưa làm |
| 5 | State machine `game/session.py` | ⬜ Chưa làm |
| 6 | Backend FastAPI + WebSocket | ⬜ Chưa làm |
| 7 | UI màn hình khách | ⬜ Chưa làm |
| 8 | UI màn hình nhân viên | ⬜ Chưa làm |
| 9 | `vision/detector.py` + calibrate | ⬜ Chưa làm |
| 10 | `hardware/serial_link.py` thật | ⬜ Chưa làm |
| 11 | Firmware ESP32-C3 | ⬜ Chưa làm |
| 12 | `audio/build_library.py` + thư viện âm thanh | ⬜ Chưa làm |
| 13 | Burn-in test 1000 ván | ⬜ Chưa làm |

**Bắt đầu từ mục 1–4.** Chúng không cần phần cứng và tạo nền cho mọi thứ còn lại.

---

## 12. Lệnh

```bash
# setup
python -m venv .venv
.venv/bin/pip install -e ".[dev]"        # Windows: .venv\Scripts\pip

# chạy ở chế độ simulator
python -m sicbo.main --simulate

# chạy production
python -m sicbo.main --config config/config.yaml

# test
pytest
pytest tests/test_rules.py -v

# tiện ích
python scripts/calibrate_camera.py
python scripts/chisquare_report.py --month 2026-09
```

---

## 13. Quy ước code

- Type hints đầy đủ, chạy được `mypy --strict` trên `src/sicbo/`.
- Format bằng `ruff format`, lint bằng `ruff check`.
- Dataclass cho value object, không dùng dict trần để truyền dữ liệu giữa các module.
- Logging bằng `logging` chuẩn, format có timestamp. **Không dùng `print()`** ngoài các script trong `scripts/`.
- Mọi hằng số vật lý và ngưỡng đi vào config, không nằm trong code.
- Test cho `game/rules.py` phải là duyệt cạn 216 tổ hợp, không phải test mẫu vài trường hợp.
