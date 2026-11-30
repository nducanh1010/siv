# Nghiệp vụ Telecom OSS — ghi chú để phỏng vấn

> Mục đích: hiểu **nghiệp vụ** đủ sâu để trả lời "cái này dùng để làm gì?" — không cần thuộc code.
> Mọi thứ trong đây lấy từ **code + đặc tả API + tên module thật** của dự án bạn đã làm.
> Chỗ nào tôi suy luận thì đánh dấu ⚠️.

---

## 1. Mạng viễn thông: các thiết bị (Network Element)

Từ `NE_TYPE_LIST` trong `module/alarm-list/utils/constants.ts:304`:

| Mã | Là gì |
|---|---|
| `CELL3G` / `CELL4G` / `CELL5G` | **Cell** — vùng phủ sóng. 3G/4G/5G. Mỗi cell thuộc 1 trạm |
| `NODEB` / `ENODEB` / `GNODEB` | **Baseband radio** — NodeB (3G), eNodeB (4G LTE), gNodeB (5G NR). Xử lý tín hiệu |
| `RNC` | Radio Network Controller — điều khiển vô tuyến 3G |
| `MBSC` | ⚠️ loại thiết bị khác trong danh mục NE của hệ thống |
| `RRU` | Remote Radio Unit — radio đầu cuối đặt ngoài trạm (trên cột) |
| `BBU` | Baseband Unit — phần xử lý tín hiệu đặt trong nhà trạm |
| `Card` | Board mạng lắp trong thiết bị (NE) |

**Hiểu đúng tầng:** `RRU + BBU + card` là **một trạm (site)**. Một trạm có **nhiều cell** (mỗi cell 1 sector, 1 tần số). Cell là **đơn vị người dùng thấy** — mất cell = mất sóng ở một hướng.

**Các loại trạm** (`SITE_GROUP_LIST`, `SITE_TYPE_LIST`):
- **Trạm VIP** — trạm quan trọng, sự cố ở đây ảnh hưởng nhiều
- **Trạm POI** — trạm tại điểm công cộng (sân bay, trung tâm thương mại)
- **Trạm Dự án** — trạm thuộc dự án triển khai riêng
- Trạm viễn thông loại 1 / 2 / 3 — phân loại theo quy mô, hiện trạng

---

## 2. Vòng đời một cảnh báo (alarm)

```
Thiết bị báo lỗi  →  Cảnh báo RAISED  →  Kỹ sự xử lý  →  Cảnh báo CLEARED
                          ↓                      ↓
                     Định mức (severity)     Tạo phiếu (ticket)
                          ↓                      ↓
                   Gửi SMS cho kỹ sự      Theo dõi & báo cáo
```

| Khái niệm | Nghĩa là gì |
|---|---|
| **Cảnh báo (alarm)** | Tín hiệu từ thiết bị mạng báo lỗi: mất kết n l��i, mất nguồn, chất lượng tín hiệu kém, cảnh báo phần cứng |
| **Định mức (severity)** | Mức nghiêm trọng. **Quyết định ai được báo, báo qua kênh nào, và có tính vào availability hay không** |
| **Loại cảnh báo (alarm type)** | Nhóm lỗi — dùng để gom nhóm báo cáo và áp luật |
| **Nguyên nhân (reason type)** | Lý do cụ thể khiến cảnh báo phát sinh |
| **Đã xử lý / Chưa xử lý** | Trạng thái nghiệp vụ (`STATUS_LIST`: `1` = Đã xử lý, `0` = Chưa xử lý) |
| **Clear** | Cảnh báo kết thúc — thiết bị báo lại "tôi đã ổn" hoặc kỹ sự xác nhận |
| **Time deduction** | Khoảng thời gian được **trừ khỏi thời gian gián đoạn** (bảo trì có kế hoạch, mưa, sự cố đã biết) → **không tính vào availability**. Đây là lý do có module riêng và phải import file thủ công |
| **Alarm formula** | Quy tắc tính toán từ dữ liệu cảnh báo (vd đếm theo nhóm, tính chỉ số) |
| **Alarm chain config** | Chuỗi leo thang: cảnh báo này → thông báo ai → sau N phút chưa xử lý → báo tiếp ai |
| **Handling guide** | Hướng dẫn xử lý cho kỹ sự, gắn theo loại cảnh báo |
| **Enrich alarm data** | Làm giàu dữ liệu cảnh báo từ nguồn vendor về chuẩn của hệ thống |

**Điểm cốt lõi cần nhớ:** trong OSS, **availability** (tỷ lệ khả dụng) là KPI số một của nhà mạng.
Nó được tính từ **thời gian cell gián đoạn**. Vậy nên:
- Báo cáo theo **tỉnh / quận / trạm / thiết bị** là để trả lời "hạ tầng yếu ở đâu"
- **Time deduction** là để **công bằng** — không tính sự cố do bảo trì có kế hoạch vào availability

---

## 3. Các module của bạn → nó là gì trong nghiệp vụ

### nFM RAN — chính sách thông báo

| Module của bạn | Nghĩa nghiệp vụ |
|---|---|
| `send-alarm-config` | **Chính sách thông báo**: cảnh báo nào (theo severity + nhóm thiết bị) → báo cho ai → kênh nào (SMS). Đây là "luật chơi" của bộ phật trực |
| `send-alarm-group-config` | Phiên bản **theo nhóm** — vì kỹ sự trực theo địa bàn chứ không theo từng thiết bị, nếu không phải copy rule cho từng cell |
| `send-alarm-history` | **Nhật ký đã gửi** — ai đã báo ai, lúc nào. Đây là dữ liệu audit |
| `send-alarm-manual` | **Gửi thủ công** — trường hợp luật tự động không đủ, cần báo ngay |

### nFM RAN — dashboard & báo cáo

| Module của bạn | Nghĩa nghiệp vụ |
|---|---|
| `alarm-dashboard` | **"Mất liên lạch ở đâu?"** — theo tỉnh, theo vùng, có drill-down. Và biểu đồ "nhiều nhất trong tháng" để thấy xu hướng |
| `alarm-bbu-report` / `alarm-rru-report` / `alarm-cell-report` / `alarm-site-0-report` / `alarm-card-site-0-report` | Báo cáo cảnh báo **theo từng loại thiết bị** — cùng một bài toán, 5 góc nhìn |
| `hardware-all-report` | Tổng hợp theo **phần cứng** |
| `hardware-eas-report` | ⚠️ EAS — chưa xác minh là gì trong hệ thống (có thể là một hệ alarm riêng của vendor) |
| `hardware-priority-report` | Báo cáo theo **mức ưu tiên** phần cứng |

### nFM Core — vận hành theo ca & điều hành phiếu

| Module của bạn | Nghĩa nghiệp vụ |
|---|---|
| `shift-dashboard` | **Bàn giao ca trực.** Mạng vận hành theo ca (ngày/đêm/khác) nên KPI phải tính **theo ca**, không tính cả ngày — nếu không ca trực không biết tình hình lúc mình phụ trách thế nào |
| `ticket-creation-config` | **Quy tắc biến cảnh báo thành phiếu**: loại cảnh báo nào được escalate thành phiếu, dispatcher phải điền những trường gì, phiếu đi tới team nào |
| `ticket-monitoring` | **Giám sát phiếu** — bảng realtime, đánh dấu đã xử lý, ghi chú, sửa, tạo phiếu từ cảnh báo |
| `shared/realtime-table` | Bảng cảnh báo dùng chung cho mọi màn hình |

### Minapp GDS — VNPT SuperApp

| Module của bạn | Nghĩa nghiệp vụ |
|---|---|
| `AutoPaymentScene` (Lynx) | **Mini-app thanh toán tự động**: nạp điện thoại, hóa đơn điện, hóa đơn nước. Luồng: tra cứu → đăng ký → xác nhận |
| MyTV landing page | **Trang đăng ký gói MyTV** (OTT). Ngoài SuperApp cũng dùng được |
| — | `MyVNPT` = **app mẹ**; các mini-app chạy **bên trong** nó (Lynx = render native, H5 = WebView) |

**Hệ sinh thái VNPT (cần hiểu để nói chuyện):**
- **VNPT Media (Vivas)** — media, OTT (MyTV), quảng cáo
- **VNPT Net** — mạng viễn thông, nơi nFM nằm
- **MyVNPT SuperApp** — app mẹ của hệ sinh thái, chứa mini-app
- **MyTV** — OTT của VNPT Media
- **VNPT Money / CoreApp Money** — hệ thanh toán (autopay, nạp điện thoại)
- **Core Thu Hộ** — hệ tra cứu hóa đơn điện/nước
- **VNPT Package** — hệ quản lý gói cước (MyTV dùng cái này)

---

## 4. Vì sao luồng đăng ký gói MyTV có "request_id"?

Đặc tả API: `package-register` nhận `request_id` do App sinh ra, BE giữ kết quả **600 giây**.

**Lý do nghiệp vụ:** user bấm "Đăng ký" → request timeout → **nhưng server đã tạo gói xong**. Nếu không có `request_id`, user bấm lại → đăng ký trùng, mất tiền. Có `request_id` thì lần gọi lại **trả về kết quả cũ**, không tạo giao dịch mới.

Liên quan: **quote** (kết quả kiểm tra điều kiện) chỉ hợp lệ **300 giây** → App phải hoàn tất đăng ký trong khoảng đó, không thì nhận lỗi `410`.

**Mã lỗi cần nhớ** (từ đặc tả):

| Mã | Nghĩa |
|---|---|
| `0` | Thành công (danh sách, đăng ký) |
| `1` | **Đủ điều kiện đăng ký** — không phải lỗi! |
| `04` | Thiếu/sai tham số bắt buộc (`session` và `msisdn` phải cùng có hoặc cùng không) |
| `400` | Lỗi hệ thống / lỗi tích hợp |
| `401` | Session không hợp lệ hoặc không khớp msisdn |
| `402` | Cùng `request_id` đang được xử lý |
| `404` | Không tìm thấy gói MyTV đang hoạt động trên CMS |
| `408` | Timeout khi gọi MyTV |
| `410` | Chưa check gói, hoặc quote đã hết hạn |

---

## 5. Câu hỏi nghiệp vụ có thể gặp + cách trả lời

**Q: Cảnh báo và phiếu khác nhau thế nào?**
> "The alarm is the raw signal from the network. The ticket is the work item
> the dispatch team actually acts on. Not every alarm becomes a ticket — the
> ticket creation configuration decides which ones do and where they go."

**Q: Vì sao KPI tính theo ca chứ không theo ngày?**
> "Operations run in shifts, so the shift is the unit people actually work in.
> A daily number that spans two shifts doesn't tell you whether things are
> getting worse in your shift or someone else's."

**Q: Time deduction dùng để làm gì?**
> "It subtracts planned maintenance windows and known issues from the outage
> time, so a cell under maintenance doesn't count against availability. It's
> imported as a file, which is why there's a module for it rather than it
> being automatic."

**Q: Vì sao có cả rule đơn lẻ và rule theo nhóm?**
> "Operators work by area — a whole province, a whole vendor. A single rule
> covers one device type. Without group rules you'd copy the same rule for
> every cell."

**Q: Báo cáo theo RRU và theo cell khác nhau thế nào?**
> "Same problem, different angle. The RRU report shows the physical radio
> units and the alarms on them; the cell report shows the coverage areas and
> how many subscribers each one lost."

**Q: Vì sao cần drill-down theo tỉnh?**
> "Because the operator's first question is always where. A national number
> doesn't tell you where to send a technician."

**Q: Mini-app khác web landing page ở chỗ nào?**
> "The mini-app runs inside the SuperApp container, so it can use the
> SuperApp session and payment sources directly. The landing page is the same
> purchase flow for people arriving from a link, outside the app — it prompts
> sign-in only at checkout."

**Q: Autopay là gì?**
> "Automatic bill payment — a customer registers a phone number or a utility
> account once, and the bills get paid automatically each month. In the app
> it's a lookup screen, a registration screen, and a confirmation sheet."

**Q: Điều gì khó nhất khi làm mini-app Lynx?**
> "Lynx uses the React API but renders native components instead of the DOM,
> so some things you take for granted on the web aren't available — and the
> component set is smaller. Everything you want to use has to exist in the
> Lynx UI library."

---

## 6. Câu hỏi KHÔNG nên trả lời

| Không nói | Vì sao |
|---|---|
| Số lượng cảnh báo / người dùng bịa | Hỏi "metric định nghĩa thế nào?" → mất lý do được gọi |
| Chi tiết nội bộ VNPT (tên khách hàng, host, DB, số liệu lỗi) | Rủi ro bảo mật |
| "Tôi xây realtime WebSocket" | Không phải việc bạn |
| "Tôi viết unit test" | Chưa có test thật |
| Kiến trúc nội bộ (`Scene → ViewModel → Model`) | Không liên quan vai trò FE |

---

## 7. Tự kiểm tra trước khi phỏng vấn

Nếu bạn trả lời trôi được các câu ở §5 bằng **đúng ngôn ngữ nhà mạng** (cell, trạm, severity,
availability, ca trực, phiếu, gián đoạn, time deduction) thì bạn đã ở mức **hiểu nghiệp vụ tốt** —
đó là thứ interviewer's Viettel Telecom quan tâm nhất, nhiều hơn cả thuộc code.
