# Máy Sic Bo Mini — Promotion Game
### Tài liệu yêu cầu & tổng hợp phần cứng

**Đơn vị:** Club V E-Gaming
**Ngày lập:** 29/08/2026
**Trạng thái:** Bản nháp thiết kế — chưa chốt cơ khí

---

## 1. Tổng quan

Máy mini game khuyến mại đặt trên sàn, dành cho khách đã đạt điều kiện tham gia sau khi chơi game thật. Kết quả sinh ra từ **xúc xắc vật lý**, camera đọc kết quả, PC xử lý ảnh và điều khiển toàn bộ luồng game.

### Nguyên tắc thiết kế

| # | Nguyên tắc | Lý do |
|---|---|---|
| 1 | Kết quả đến từ xúc xắc thật, phần mềm chỉ **đọc**, không **tạo** | Audit dễ, minh bạch với khách, khác biệt với máy RNG |
| 2 | Phần mềm **không bao giờ** được ghi đè kết quả nhận diện | Giữ nguyên tính chất ở mục 1 |
| 3 | Tách rời hoàn toàn khỏi hệ thống điểm thật và tài khoản tiền thật | Giảm rủi ro kỹ thuật và thủ tục |
| 4 | Lượt chơi do nhân viên nạp thủ công | Đã chốt |
| 5 | Khách không đặt cược tiền — không thể thua, chỉ khác hạng giải | Đúng bản chất khuyến mại |
| 6 | Toàn bộ đường điều khiển trong tủ đi **có dây** | Loại bỏ điểm chết và điểm giả mạo |
| 7 | Giao diện phải chuyên nghiệp, hiện đại, bắt mắt | Yêu cầu kinh doanh |

---

## 2. Thể lệ game (đề xuất — chưa chốt giá trị giải)

### Lớp 1 — Khách chọn trước khi xóc

| Lựa chọn | Điều kiện thắng | Xác suất |
|---|---|---|
| Tài | Tổng 11–17, không phải bộ ba | 105/216 = 48.6% |
| Xỉu | Tổng 4–10, không phải bộ ba | 105/216 = 48.6% |
| Bộ Ba | Ba mặt giống nhau | 6/216 = 2.78% |

Đoán đúng → **nâng 1 hạng giải**.

### Lớp 2 — Kết quả quyết định hạng giải

Xét bộ ba trước, sau đó mới xét tổng.

| Kết quả | Tổ hợp | Xác suất | Hạng |
|---|---|---|---|
| Bộ ba bất kỳ | 6 | 2.78% | Đặc biệt |
| Tổng 4 hoặc 17 | 6 | 2.78% | Nhất |
| Tổng 5–6 hoặc 15–16 | 30 | 13.9% | Nhì |
| Tổng 7–14 | 174 | 80.6% | Khuyến khích |
| **Tổng** | **216** | **100%** | |

Quy tắc giải thích cho khách: *"Càng gần 3 hoặc 18 càng lớn — ba mặt giống nhau là Đặc biệt."*

### Công thức chi phí mỗi lượt

```
EV = 0.0278 × (Đặc biệt) + 0.0278 × (Nhất) + 0.139 × (Nhì) + 0.806 × (Khuyến khích)
```

Cộng thêm phần nâng hạng từ Lớp 1 (~48.6% lượt nếu khách chọn Tài/Xỉu).

**Chưa quyết định:** giá trị cụ thể từng hạng giải.

**Khuyến nghị:**
- Phát thưởng bằng **free-play credit** thay vì tiền mặt — dễ hạch toán, giữ khách ở lại sàn.
- Giải Đặc biệt nên là **suất quay số cuối tháng** thay vì trả ngay — biến chi phí biến động thành trần cố định.

---

## 3. Kiến trúc hệ thống

```
┌─────────────────────────────────────────────────┐
│  PC — AEWIN MB-8390 / AMD A10-4600M             │
│  ┌───────────────────────────────────────────┐  │
│  │ Vision (Python + OpenCV)                  │  │
│  │ Game logic + SQLite                       │  │
│  │ Backend FastAPI + WebSocket               │  │
│  │ UI: Chromium kiosk fullscreen             │  │
│  └───────────────────────────────────────────┘  │
└──┬──────────┬──────────┬──────────┬─────────────┘
   │ USB      │ HDMI 0   │ HDMI 1   │ COM1 (RS232)
   │ +USB     │ +USB     │          │
   ▼          ▼          ▼          ▼
 Camera    Màn hình   Màn hình   ESP32-C3
 C100      khách      điều khiển  ├─ 3× Solenoid
 (UVC)     (Kortek)   viên        ├─ LED WS2812
                                  ├─ Cảm biến nắp
                                  └─ Buzzer
```

**Phân vai rõ ràng:**
- **PC** giữ toàn bộ logic thưởng, database, nhận diện ảnh, giao diện.
- **ESP32-C3** chỉ là I/O controller. Không giữ logic thưởng, không quyết định kết quả.

### Ghi chú kiến trúc

> MB-8390 có **3 × HDMI + 1 × DP**, đủ để chạy cả màn khách và màn điều khiển viên từ cùng một máy. **Không cần** bảng nạp credit rời qua ESP32 + WiFi. Đường đi của credit là đường nhạy cảm nhất — không nên đặt trên link không dây.

---

## 4. Phần cứng đã có

### 4.1 Mainboard — AEWIN MB-8390

| Hạng mục | Thông số |
|---|---|
| Form factor | Mini-ITX, 170 × 170mm |
| CPU | AMD A10-4600M — Trinity, 4 nhân Piledriver, 2.3/3.2GHz, 35W |
| Socket | FS1r2 (PGA) |
| Chipset | AMD A75 |
| GPU | Radeon HD 7660G tích hợp (VLIW4, 2012) |
| RAM | 2 × SO-DIMM DDR3 1600, hiện có 8–16GB |
| Xuất hình | **3 × HDMI + 1 × DP** |
| LAN | 2 × Intel i211AT GbE |
| Serial | **2 × RS232** |
| USB | USB 3.0 + USB 2.0 |
| Lưu trữ | 1 × CFast socket, 1 × mSATA, 2 × SATA 6Gb/s |
| Mở rộng | PCIe X16 (tín hiệu X8), Mini-PCIe |
| Audio | Line-in / Line-out / Mic-in |
| Nguồn | DC 8V–32V |
| Nhiệt độ hoạt động | 0°C – 60°C |

**Điểm mạnh khai thác được:** 4 ngõ xuất hình, 2 cổng RS232 vật lý, socket CFast, dải nguồn DC rộng.

**Ràng buộc phải chấp nhận:** nền tảng 2012, GPU đời Terascale không còn driver mới, không chạy được Windows 11.

### 4.2 Lưu trữ — Innodisk CFast

Dùng làm ổ hệ điều hành. Cần thêm SSD SATA riêng cho database và ảnh log.

### 4.3 Màn hình cảm ứng Kortek

| Hạng mục | Trạng thái |
|---|---|
| Cảm ứng | USB — plug and play, không cần driver |
| Ngõ vào video | HDMI + DVI, hoặc DP + HDMI |
| Model cụ thể | **Chưa xác định** |
| Độ phân giải gốc | **Chưa xác định** |

### 4.4 Camera — C100

| Hạng mục | Thông số |
|---|---|
| Cảm biến | Sony Exmor R CMOS, 12MP, pixel 1.55µm (≈ 6.2 × 4.65mm, cỡ 1/2.3") |
| Ngàm ống kính | **C/CS** — đổi được ống kính |
| Ngõ ra USB | 1920×1080@30, 1280×720@30, 640×480@30 |
| Chuẩn USB | UVC / UAC — không cần driver, hỗ trợ Windows / macOS / Linux |
| Định dạng USB | MJPEG |
| Ngõ ra HDMI | Tới 2160P/30 |
| Phơi sáng | **Tự động** — bù phơi sáng 12 mức chỉ hoạt động ở chế độ HDMI |
| Cân bằng trắng | **Tự động** |
| Nguồn | 12V DC hoặc USB 5V/2A |

**Đánh giá:** dùng được. Ngàm C/CS là lợi thế lớn. Điểm yếu duy nhất là không khóa được phơi sáng ở chế độ USB theo tài liệu — xem mục 8 và 9.

---

## 5. Phần cứng cần bổ sung

### 5.1 Quang học

| Hạng mục | Yêu cầu |
|---|---|
| Ống kính | C-mount **6mm**, cho cảm biến 1/2.3" trở lên, **manual iris + manual focus** |
| Đèn | Vòng LED trắng, **đặt bên trong buồng**, ngay dưới cửa sổ, qua tấm tán sáng |
| Kính lọc (tùy chọn) | Polarizer nếu còn hiện tượng lóa |

**Công thức chọn ống kính** (chiều đứng là chiều bị giới hạn ở chế độ 16:9):

```
f = 3.5 × khoảng_cách / bề_rộng_vùng_quan_sát
```

Với khay đáp 180mm, camera cao 320mm → f ≈ 6.2mm.

**Ngân sách điểm ảnh:** 1080px / 180mm = 6 px/mm → viên 40mm chiếm ~240px, mỗi chấm ~48px. Rất dư cho nhận diện.

### 5.2 Buồng xóc

| Hạng mục | Quyết định | Ghi chú |
|---|---|---|
| Đường kính buồng | ~250mm | Theo yêu cầu |
| Hình dạng | **Thành trụ + mặt trên phẳng** | KHÔNG dùng vòm cầu — méo ảnh, lóa sáng |
| Vật liệu | **Polycarbonate** | KHÔNG dùng mica — sẽ rạn chân chim do va đập |
| Khay đáp | Lõm tròn ~180mm, vai dốc | Thu hẹp vùng quan sát, dễ chọn ống kính |
| Màng đáy | Silicone / EPDM căng | Truyền lực từ solenoid |
| Lót giảm ồn | Có | Xúc xắc 75g rất ồn |

### 5.3 Xúc xắc

| Phương án | Kích thước | Khối lượng (mica đặc) | Đánh giá |
|---|---|---|---|
| Theo yêu cầu | 40 × 40 × 40mm | **~75g/viên** | Hoành tráng, cần solenoid mạnh, mòn nhanh |
| **Khuyến nghị** | 30–32mm | **~32g/viên** | Nhẹ hơn 2.4×, cơ cấu đơn giản hơn nhiều, vẫn nhìn rõ ở 50–80cm |

> So sánh: xúc xắc casino tiêu chuẩn 19mm chỉ nặng ~9g. Phương án 40mm nặng gấp **8 lần**.

Yêu cầu chung: **đặc, không rỗng** (rỗng sẽ lệch trọng tâm), bề mặt nhám tránh lóa, chấm tương phản cao.

### 5.4 Cơ cấu xóc

| Hạng mục | Thông số |
|---|---|
| Actuator | **3 × solenoid đẩy**, 12–24V, lực 30–60N, bố trí lệch 120° |
| Mạch kích | **Xả tụ (capacitor discharge)** — cần cú đấm dứt khoát, không đẩy chậm |
| Kiểu bắn | Ngẫu nhiên thứ tự + độ trễ, 5–8 nhịp trong ~3 giây |
| Driver | MOSFET công suất + diode dập, hoặc module chuyên dụng |

> **Cảnh báo:** motor rung 1020 dự tính ban đầu **không đủ lực** cho xúc xắc 40mm. Nó chỉ làm xúc xắc trượt chứ không lật mặt — mà không lật mặt thì kết quả không ngẫu nhiên.

Ước lượng lực: nâng viên 75g lên 5cm cần v ≈ 1 m/s, xung lực ≈ 0.075 kg·m/s. Solenoid 30N trong 10ms là dư.

### 5.5 Điện tử điều khiển

| Hạng mục | Lựa chọn | Lý do |
|---|---|---|
| MCU | **ESP32-C3** | Chỉ điều khiển motor/LED/cảm biến, không cần S3 |
| Giao tiếp | **RS232 → COM1** qua MAX3232 | Số hiệu COM cố định, chống nhiễu tốt hơn TTL |
| Cảm biến | Nắp buồng (chống can thiệp), nhiệt độ | |
| Chiếu sáng trang trí | WS2812 | |

**Đã loại bỏ:**
- ~~USB CDC native của ESP32-S3~~ — Windows có thể gán lại số COM sau khi reset chip.
- ~~ESP32-S3 + Ethernet~~ — S3 không có MAC Ethernet tích hợp, phải thêm W5500 qua SPI. Thêm chip, thêm điểm chết, cho một sợi dây 30cm trong cùng tủ.
- ~~Bảng nạp credit rời qua ESP32 + WiFi/Bluetooth~~ — board đã có 4 ngõ xuất hình, cắm màn thứ hai trực tiếp.

### 5.6 Âm thanh

| Hạng mục | Lựa chọn |
|---|---|
| Ngõ ra | **USB audio interface** hoặc amp Class-D nguồn riêng |
| Lý do | Line-out onboard board 2012 thường nhiễu, nhất là khi có solenoid đóng cắt gần đó |
| Đi dây | Tách hoàn toàn khỏi dây động lực |

### 5.7 Cơ khí & nhiệt

- Nguồn DC riêng rail cho solenoid, tách khỏi rail PC.
- Lọc gió cho tủ — CPU 35W trong tủ kín, sàn nhiều bụi.
- Lịch vệ sinh định kỳ.

---

## 6. Phần mềm

### 6.1 Hệ điều hành

**Windows 10 IoT Enterprise LTSC 2021** — hỗ trợ tới tháng 01/2032.

Không dùng được Windows 11: CPU không nằm trong danh sách hỗ trợ, board chỉ có TPM 1.2 tùy chọn, driver GPU đã ngừng.

Không dùng bản ghost/tinh gọn không chính thức (tiny11, AtlasOS) — vấn đề license và audit không đáng đánh đổi cho máy đặt trên sàn kinh doanh.

**Ba tính năng bắt buộc bật:**

| Tính năng | Mục đích |
|---|---|
| **Shell Launcher v2** | Thay `explorer.exe` bằng app — boot vào thẳng game fullscreen, không thấy desktop |
| **Unified Write Filter (UWF)** | Khóa ổ CFast read-only, hủy mọi ghi khi reboot — chống hỏng flash do mất điện |
| **Keyboard Filter** | Chặn Ctrl+Alt+Del, Alt+Tab, phím Windows |

> **Quan trọng:** phải loại trừ thư mục database và ảnh log khỏi UWF, hoặc đặt chúng trên SSD SATA riêng.

### 6.2 Stack ứng dụng

| Lớp | Công nghệ |
|---|---|
| Vision | Python + OpenCV |
| Game logic | Python |
| Database | SQLite |
| Backend | FastAPI + WebSocket |
| UI | Chromium kiosk fullscreen (HTML/CSS/JS) |

### 6.3 Ràng buộc đồ họa — HD 7660G

Đây là ràng buộc trực tiếp lên yêu cầu "hiện đại, bắt mắt".

- Kiểm tra `chrome://gpu` trước. Có thể phải ép `--use-angle=d3d9` hoặc tắt GPU rasterization.
- CSS: **chỉ animate `transform` và `opacity`**.
- Tránh: `backdrop-filter`, `filter: blur()`, box-shadow động, particle system realtime.
- Hiệu ứng phức tạp → **pre-render thành video/sprite sheet**, không tính realtime.
- UI cố định 1080p, không 4K.
- **Cắm 2 thanh SO-DIMM giống nhau để chạy dual-channel** — trên APU, băng thông RAM là nút cổ chai của iGPU. Đây là cải thiện miễn phí.

### 6.4 Pipeline nhận diện

1. Chờ ổn định: frame-diff dưới ngưỡng liên tục ~500ms.
2. Undistort (đã calibrate sẵn bằng bảng cờ vua).
3. Grayscale + **Otsu adaptive threshold** — miễn nhiễm với biến động phơi sáng.
4. Connected components, lọc theo diện tích + tỉ lệ cạnh → phải ra đúng 3 khối.
5. Trong từng khối: đảo ảnh, tìm blob chấm, lọc theo diện tích và độ tròn → đếm 1–6.
6. Xác nhận 3 frame liên tiếp cho cùng kết quả mới chốt.
7. Bắt lỗi xúc xắc chồng/nghiêng → tự động xóc lại, **không trừ lượt**.

### 6.5 Giao thức PC ↔ ESP32

Khung lệnh đơn giản qua RS232:

```
PC  → ESP32:  SHAKE\n | STATUS\n | LED:<pattern>\n | PING\n
ESP32 → PC:   ACK\n | BUSY\n | DONE\n | LID_OPEN\n | PONG\n
```

- Heartbeat 1 giây.
- ESP32 tự ngắt solenoid nếu mất heartbeat quá 3 giây.

### 6.6 Toàn vẹn dữ liệu

- Ghi DB **trước** khi phát thưởng, trong một transaction: trừ lượt → lưu kết quả + ảnh → mới hiện giải.
- PC treo giữa ván: khởi động lại đọc DB thấy lượt đang dở → khôi phục, hiện lại kết quả cũ, **không cho xóc lại**.
- Watchdog + auto-restart kiosk qua Task Scheduler / service.
- Lưu ảnh mỗi ván kèm hash, giữ 90 ngày.
- Mỗi lần nạp lượt ghi **ID nhân viên + timestamp**; báo cáo tổng lượt phát ra theo ca.

### 6.7 Giám sát chất lượng

Chạy **kiểm định chi-square phân bố tổng hàng tháng** trên dữ liệu đã log. Lệch bất thường là tín hiệu xúc xắc đã mòn và cần thay. Tốn khoảng 20 dòng code.

---

## 7. Thư viện âm thanh

### 7.1 Nhà cung cấp

Ưu tiên **giọng nữ miền Nam** cho sàn TP.HCM.

| Nhà cung cấp | Ghi chú |
|---|---|
| **Vbee AIVoice** | Có giọng cả ba miền Bắc – Trung – Nam |
| **Viettel AI** | Có giọng miền Nam (ví dụ `hcm-diemmy`) |
| Zalo AI | 4 giọng Việt — 2 Bắc, 2 Nam |
| FPT.AI | Lựa chọn quen thuộc, API ổn định |
| ElevenLabs | Tự nhiên hơn, có voice cloning, nhưng ngữ điệu tiếng Việt đôi khi hơi "Tây" |

**Bắt buộc kiểm tra điều khoản license thương mại** — đây là máy trong cơ sở kinh doanh, gói cá nhân/miễn phí không đủ.

### 7.2 Ba nguyên tắc kỹ thuật

1. **Render sẵn ra file, tuyệt đối không gọi TTS lúc chạy.** Không phụ thuộc mạng, không độ trễ, giọng luôn nhất quán.
2. **Render nguyên câu, không ghép từ.** "Mười lăm — Tài!" thu nguyên câu nghe tự nhiên hơn hẳn ghép từng từ.
3. **Chuẩn hóa loudness về ~-16 LUFS** toàn thư viện; duck nhạc nền khi có giọng nói.

### 7.3 Danh mục cần thu (~100 file)

| Nhóm | Số lượng | Ví dụ |
|---|---|---|
| Attract loop | 4–6 | Mời khách khi máy rảnh |
| Nạp lượt / sẵn sàng | 3 | "Bạn có 3 lượt chơi" |
| Xác nhận cược | 3 | Tài / Xỉu / Bộ Ba |
| Đếm ngược + xóc | 4 | Build-up kịch tính |
| Đọc kết quả | 32 | 16 tổng × (Tài/Xỉu) |
| Bộ ba | 6 + 1 | Mỗi mặt + câu chung |
| Trúng theo hạng | 4 × 3 biến thể | Tránh nghe lặp |
| Trượt / khuyến khích | 4 | Giọng động viên |
| Xóc lại / lỗi | 2 | "Xúc xắc không hợp lệ" |

Làm **3 biến thể** cho mỗi câu hay lặp rồi random khi phát. Khách chơi 5 lượt liên tiếp mà nghe y hệt một câu là mất hết cảm giác sống động.

### 7.4 Âm thanh vật lý

- Ba viên 75g nảy trong buồng polycarbonate **rất ồn thật**. Đó là âm thanh tốt, authentic — có thể sẽ phải **giảm** bằng lớp lót đáy chứ không phải thêm SFX giả.

---

## 8. Hiển thị live view

**Quyết định: có.** Đây là lợi thế lớn nhất so với máy RNG thuần — khách nhìn thấy xúc xắc thật lăn.

| Hạng mục | Cách làm |
|---|---|
| Trong lúc xóc | Cửa sổ live nhỏ, **downscale xuống 640×480 để hiển thị** |
| Frame nhận diện | Giữ nguyên 1080p, không đưa lên UI |
| Khi dừng | Freeze khung cuối, **vẽ overlay khoanh 3 viên + số chấm nhận được** |
| Lợi ích kép | Vừa là tín hiệu minh bạch cho khách, vừa là công cụ debug cho kỹ thuật |

> **Bắt buộc:** khi xóc lại do xúc xắc chồng/nghiêng, phải hiện chữ **"XÓC LẠI — XÚC XẮC KHÔNG HỢP LỆ"** thật rõ. Khách đang xem live mà thấy máy tự xóc lại không giải thích sẽ hiểu là máy can thiệp kết quả.

---

## 9. Checklist cần xác minh

| # | Hạng mục | Cách kiểm tra | Ảnh hưởng nếu sai |
|---|---|---|---|
| 1 | **Model màn Kortek + touch controller** | Xem nhãn sau màn hình | Quyết định OS nếu là touch RS232 |
| 2 | **Ngõ vào video thực tế của màn Kortek** | Kiểm tra vật lý | Có thể phải mua adapter |
| 3 | **C100 có khóa được exposure qua UVC không** | Cắm USB → mở AMCap / DirectShow property page, xem có tick tắt Auto Exposure. Linux: `v4l2-ctl --list-ctrls` | Nếu không → bắt buộc bịt kín buồng + dựa vào Otsu |
| 4 | **HDMI và USB của C100 có xuất đồng thời không** | Test thực tế | Ảnh hưởng bố trí, nhưng không critical |
| 5 | **Driver GPU HD 7660G trên Win10 LTSC** | Cài thử, xem `chrome://gpu` | Quyết định mức độ phức tạp của UI |
| 6 | **RAM đang cắm 1 hay 2 thanh** | Mở máy kiểm tra | Dual-channel ảnh hưởng lớn tới hiệu năng iGPU |
| 7 | **License thương mại của nhà cung cấp TTS** | Đọc điều khoản | Rủi ro pháp lý |
| 8 | **Thủ tục đăng ký chương trình khuyến mại** | Chuyển compliance xác nhận thể lệ trước khi in | Khuyến mại có yếu tố may rủi thường phải đăng ký trước khi chạy |

---

## 10. Rủi ro đã nhận diện

| Rủi ro | Mức độ | Biện pháp |
|---|---|---|
| Solenoid không đủ lực cho xúc xắc 40mm | **Cao** | Prototype cơ cấu xóc trước mọi thứ khác; cân nhắc hạ xuống 30mm |
| Không khóa được exposure camera | Trung bình | Bịt kín buồng + Otsu adaptive threshold |
| GPU 2012 không kham nổi UI hiện đại | Trung bình | Pre-render hiệu ứng, chỉ animate transform/opacity |
| Buồng mica rạn do va đập | Trung bình | Dùng polycarbonate ngay từ đầu |
| Xúc xắc mòn gây lệch xác suất | Thấp nhưng tích lũy | Chi-square hàng tháng + lịch thay định kỳ |
| Nhân viên nạp lượt sai / lạm dụng | Thấp | Log ID nhân viên + báo cáo theo ca |
| Nhiễu audio do solenoid | Thấp | USB audio interface, tách dây |

---

## 11. Thứ tự triển khai đề xuất

1. **Prototype cơ cấu xóc** — rủi ro cao nhất, xác minh trước tiên. Dựng khay + màng + 3 solenoid, thử với xúc xắc thật, đo tỉ lệ lật mặt.
2. **Test camera C100** — kiểm tra khả năng khóa exposure, chọn ống kính, dựng module nhận diện OpenCV chạy độc lập.
3. **Dựng buồng hoàn chỉnh** với đèn trong, khay lõm, cửa sổ phẳng.
4. **Cài Win10 IoT LTSC** + kiểm tra driver GPU và màn Kortek.
5. **Backend + game logic + database.**
6. **UI** — thiết kế trong ràng buộc GPU đã biết.
7. **Thư viện âm thanh.**
8. **Tích hợp + burn-in test** 1000 ván liên tục trước khi đưa ra sàn.

---

## Phụ lục — Bảng phân bố tổng 3 xúc xắc

| Tổng | Tổ hợp | Tổng | Tổ hợp |
|---|---|---|---|
| 3 | 1 | 11 | 27 |
| 4 | 3 | 12 | 25 |
| 5 | 6 | 13 | 21 |
| 6 | 10 | 14 | 15 |
| 7 | 15 | 15 | 10 |
| 8 | 21 | 16 | 6 |
| 9 | 25 | 17 | 3 |
| 10 | 27 | 18 | 1 |

Tổng cộng: 216 tổ hợp.
