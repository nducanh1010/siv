# Chuẩn bị phỏng vấn — Nguyễn Đức Anh

> **Nguyên tắc:** chỉ trả lời về phần **bạn thật sự sở hữu** (xem bảng ở `cv_requirements.md` §5).
> Với phần không phải của bạn → gọi tên đồng nghiệp hoặc nói "đó là phần team quyết định, tôi phụ trách phần X".
> Đáp án mẫu viết bằng **tiếng Anh đơn giản**, dùng để nói ra. Phần giải thích tiếng Việt để bạn hiểu ý.

---

## 0. Câu mở đầu — 30 giây tự giới thiệu

> "I'm a frontend developer at Vivas, VNPT Media, where I work on two products.
> On the nFM side it's an internal fault management platform for telecom network
> operations — I built the alarm notification rules, the dashboards and the
> report modules.
> On the SuperApp side I build mini-apps and web pages for MyVNPT, including an
> autopay mini-app in Lynx and the MyTV subscription page.
> Before that I worked on Vue projects — an admin CMS and a BI dashboard."

**Đừng** kể từng dự án. Kể **2 sản phẩm + 1 dòng lý lịch Vue**. Người nghe sẽ tự hỏi chi tiết.

---

## 1. nFM RAN — phần bạn sở hữu 90–95%

### 1.1 Alarm notification settings (`send-alarm-config` — 95%)

**Q: Tell me about the alarm notification configuration.**
> "It holds the rules that decide who gets notified when an alarm fires. Each rule
> matches a set of conditions — severity, device group, alarm type — and points
> at a recipient and a channel, which is SMS. I built the whole module: the
> search form, the add and edit screens, the group rules, the send history and
> the API layer on top of the backend."

**Q: Why do you need group rules on top of single rules?**
> "A single rule covers one device type. But operators work by area — a whole
> province, a whole vendor — so a rule often has to match a group of devices.
> Without group rules you'd copy the same rule for every cell in the network."

**Q: What happens when the same device matches two rules?**
> ⚠️ **Cần bạn kiểm tra code thật** — đây là câu hỏi kinh điển của recruiter, hãy trả lời được.

**Q: How do you make sure a rule is valid before saving it?**
> "The form validates before it's sent. Each field has its own error message, and
> the messages are built from a single map so the same field always reports the
> same way."

*(Đây là `invalidMap` ở `send-alarm-config.component.ts:257` — hãy mở code nhìn lại trước khi phỏng vấn.)*

### 1.2 Manual send flow (`send-alarm-manual` — 93%)

**Q: What is the manual send flow for?**
> "Some alarms need to be pushed to an engineer by hand rather than automatically —
> the rule didn't cover this case, or the engineer needs to be told now.
> The screen lets the operator pick the alarms and send them, and every send is
> recorded in the history so you can see who was told what."

### 1.3 Alarm dashboard (`alarm-dashboard` — 42–58%)

**Q: What's on the alarm dashboard?**
> "Two things: where connections are dropping, broken down by province and
> region, and how that changes month over month. The charts read from the
> reporting service, and I drilled into the underlying numbers to confirm they
> matched production."

**Q: Why break it down by province?**
> "Because the operator's first question is always where. A national number
> doesn't tell you where to send a technician — a provincial one does."

**Q: How did you check the numbers were right?**
> "I compared the aggregated figures the reporting service returned against
> production data before wiring the charts up."

### 1.4 Report modules (8 module — 100% của bạn)

**Q: Walk me through one of the reports.**
> "Take the RRU report. It lists the remote radio units with the alarms raised
> against them over a period — how many, the worst severity, when the last one
> came in. I built the module, the query behind it, and the Excel and CSV
> export."

**Q: How does the export work?**
> "The backend generates the file, and the front end downloads it. The export
> helper takes the binary response, wraps it in a blob, and triggers the
> download with the right extension and file name — .xlsx for Excel, .csv
> otherwise."

*(Đúng code bạn đã viết lại trong `checkExportFile` — `util.class.ts`.)*

---

## 2. nFM Core — phần bạn là #1

### 2.1 Shift dashboard (`shift-dashboard` — 57%, #1)

**Q: What is the shift dashboard for?**
> "Network operations run in shifts. The shift dashboard shows the KPIs for the
> current shift and the ones before it, so the outgoing shift can hand over
> with a clear picture of where things stand."

**Q: Why KPIs per shift and not just for the day?**
> "Because the shift is the unit people actually work in. A daily number that
> spans two shifts doesn't tell you whether things are getting worse in your
> shift or someone else's."

**Q: What KPIs are on it?**
> ⚠️ **Xem lại `shift-dashboard.model.ts` và `shift-kpi-dashboard/` — nêu đúng tên KPI thật.**

### 2.2 Ticket creation settings (`ticket-creation-config` — 38%, #1)

**Q: What does the ticket creation configuration do?**
> "It's the settings that decide how an alarm becomes a ticket — which alarm
> types get escalated, what the dispatcher has to fill in, and which team it
> goes to. I owned the module."

**Q: What is the difference between an alarm and a ticket?**
> "The alarm is the raw signal from the network. The ticket is the work item the
> dispatch team acts on. The configuration decides which alarms become
> tickets and how they're routed."

---

## 3. Minapp GDS — SuperApp MyVNPT

### 3.1 Autopay mini-app (Lynx) — `AutoPaymentScene` 34%, các file bạn sửa nhiều nhất

**Q: Why Lynx, and not React Native or a plain web app?**
> "Lynx uses the React API but renders native components instead of the DOM. So
> the same code runs inside the SuperApp container without shipping ReactDOM
> and a CSS runtime. For a mini-app that lives inside a host app, that matters
> for startup time and memory."

**Q: What did you build in it?**
> "The autopay mini-app: topping up a phone number, and paying electricity and
> water bills. Each one has a lookup screen, a register screen showing the bill
> details, and a confirmation sheet."

**Q: How did you handle the on-screen keyboard on the confirmation sheet?**
> "The sheet sits at the bottom of the screen, so the keyboard covered it. I
> read the keyboard inset and offset the sheet by that amount so it stays
> visible."

**Q: What did you do about the device safe area?**
> "The top bar has to clear the notch and the status bar, so the bar is offset
> by the safe area inset."

> ⚠️ **Lưu ý trung thực:** `SafeArea.ts` và `Keyboard.ts` do **người khác viết** — bạn **dùng**, không
> phải người viết. Nếu interviewer hỏi "bạn viết phần này à?" → trả lời thật: *"The safe-area and
> keyboard helpers were shared utilities in the codebase. I used them in the payment confirmation
> sheets and handled the offsetting."* Đây là câu trả lời chấp nhận được và tạo thiện chí.

### 3.2 MyTV landing page (Next.js + Zustand)

**Q: Why Zustand?**
> "The purchase flow has a lot of shared state — the selected package group, the
> chosen billing cycle, the payment source — and several screens read it.
> Zustand gives me that with very little boilerplate, and its persist
> middleware lets me keep the user's selection when they navigate back, without
> storing the whole package list."

**Q: Why a landing page as well as the mini-app?**
> "The mini-app runs inside the SuperApp, but a lot of people arrive from a
> message or a link. The landing page is the same purchase flow on the open
> web, so it also works outside the app."

**Q: What did you do for responsiveness?**
> "The layouts are mobile-first, with breakpoints, hover detection so hover
> effects don't stick on touch devices, and reduced-motion support. The viewport
> is set with safe-area insets so it renders correctly in the SuperApp WebView."

### 3.3 VNPT AI Camera — admin web (`vivas-vqec-fe`, 96 commit, 09–10/2026)

**Q: Tell me about the AI Camera project.**
> "It's the admin web platform for VNPT's AI cameras — live view, PTZ, playback,
> event and device management. I worked on the network and WiFi settings
> screens and the system area, implementing them from the Figma designs, and
> on the shared layout, table and import/export components."

**Q: What does "implementing from Figma" mean in practice?**
> "The designs give spacing, colour, typography and gradient specs. Translating
> that into code means turning those specs into shared CSS tokens and
> components, so the screens stay consistent instead of every screen having
> its own values."

**Q: How did you handle the Vietnamese and English versions?**
> "The strings live in separate vi and en files, so the layout components are
> written once and only the text changes between languages."

**Q: What was the most recent thing you shipped there?**
> "The WiFi tab UI for the network settings, with form validation, following
> the Figma spec for the tab layout."

---

## 4. Các câu hỏi xuyên suốt

**Q: Why Angular for nFM but React for the SuperApp?**
> "Each product has its own stack. nFM is an internal operations platform on
> Angular; the SuperApp mini-app is a consumer product on React and Lynx.
> I worked in whatever the product needed."

**Q: You've written a lot of Vue before. Why?**
> "The team needed it and the code was Vue, so I picked it up. The Angular and
> React work came later on the same platform."

**Q: Your most recent project was Vue. Are you keeping up with React?**
> "The SuperApp work is React and Lynx, and that's where I'm working now.
> The Vue projects are the admin platforms and the AI camera console."

**Q: How do you keep things consistent across so many repositories?**
> "Each product has its own conventions, so I follow the repo — the structure,
> the naming, the tooling. For the shared part I lean on the same patterns:
> a scene or module per business area, a service layer for the API, and the
> state in one place."

**Q: Describe a hard bug you had to chase.**
> ⚠️ **Cần chuẩn bị 1–2 câu chuyện thật.** Gợi ý từ code của bạn:
> - Vì sao `loadCatalog` phải single-flight (tránh 3 request trùng)
> - Vì sao chèn dòng mới lên đầu nhưng `appendPage/reset = 0` (giữ scroll)
> - Vì sao `MAX_REPLAY_QUEUE` có trần (tránh queue phình khi snapshot chưa tải xong)
>
> Kể theo cấu trúc: **Triệu chứng → Bạn tìm ra gì → Bạn sửa gì → Kết quả là gì.**

**Q: How do you handle code review?**
> "Reviews are spec-driven and automated. Every change starts from a written
> spec — what the feature should do and, just as important, what it shouldn't
> — and a webhook runs a review against that spec on every pull request. So the
> question being asked is not 'does this look right' but 'does this do what the
> spec says'. The repo-level agent rules are what make that useful: they tell
> the reviewer the project's structure, naming and tooling conventions, so the
> feedback comes back in the project's own terms instead of generic advice.
> When a pull request is contentious, the spec is the tie-breaker — we argue
> about the requirement, not about personal preference."

> ⚠️ **Không nói "tôi review code của người khác"** — quy trình là tự động theo spec, không
> phải bạn ngồi đọc PR của đồng nghiệp. Nói đúng: *review chạy tự động, và bạn là người xây
> / duy trì phần agent rules và luồng webhook đó.* Nếu interviewer hỏi "bạn có bao giờ
> reject PR không?" → trả lời thật: phần đó do team quyết định, bạn phụ trách phần spec và
> cấu hình để review chạy đúng.

**Q: Tell me about the AI-assisted workflow.**
> "We keep agent instructions at the repository level, so the assistant reads the
> conventions of the repo before it changes anything — the structure, the
> naming, the tooling. For me it took over the repetitive parts: finding where
> a behaviour lives across a large codebase, generating test scaffolding, and
> drafting technical documentation from the source. The same rules also drive
> the pull-request review, so the review knows what the project is supposed to
> look like."

> ⚠️ **Nói thẳng phần test scaffolding:** *"The scaffolding was generated. That's fine for
> boilerplate, but the actual test cases still need someone who knows the behaviour."*

---

## 5. Câu hỏi về test (JD ưu tiên "Jest/Jasmine")

**Hiện trạng:** bạn có **3 spec file**, đều là scaffolding mặc định (`it('should create')`).
→ **Đừng khai Jasmine** nếu chưa viết test thật.

**Nếu interviewer hỏi "Bạn viết test thật ở đâu?":**
> "Honestly, in the projects I owned I set up the test scaffolding but the
> meaningful test cases are still thin. The part of the codebase with proper
> unit coverage is the realtime alarm store — the merge logic and the queueing
> — and that was written by a colleague."

*Câu trả lời này trung thực, ngắn, và không làm mất uy tín.*

**Câu hỏi "Vì sao Jasmine mà không Vitest/Jest?"**
> "Angular's default is Jasmine with Karma, so that's what the projects were
> set up with. Vitest is faster and has better ESM support, and I'd use it for
> a new standalone package, but for an existing Angular app I'd stay with
> what the CLI already wires up."

**Câu hỏi "Component test vs e2e — khi nào dùng gì?"**
> "Unit tests for logic — validation, mapping the payload, handling API
> errors. Component tests for a component's own behaviour. End-to-end only for
> the one or two journeys that actually matter, like completing a subscription,
> because e2e is slow and flaky."

**Câu hỏi "Protractor đã bị bỏ — làm lại e2e thì chọn gì?"**
> "Playwright. It's faster, more stable, and has built-in support for multiple
> browsers and devices."

**Nếu bạn muốn khai được Jasmine:** viết 3 test thật cho `send-alarm-config` (module bạn sở hữu 95%) —
xem §6 bên dưới.

---

## 6. Test — không viết, nhưng phải hiểu và trả lời được

**Quyết định: không viết test mới, không khai Jasmine.** Bù lại bằng **chiều sâu nghiệp vụ** —
xem `domain_notes.md`.

Nếu interviewer hỏi "Bạn viết test thật ở đâu?" → trả lời trung thực ở §5.
Nếu hỏi "Bạn hiểu phần này không?" → **đó là lúc để dùng `domain_notes.md`.**

---

## 6b. Bảng mã lỗi API cần thuộc (để trả lời "bạn hiểu contract không")

| Mã | Nghĩa |
|---|---|
| `0` | Thành công |
| `1` | **Đủ điều kiện đăng ký** (không phải lỗi) |
| `04` | Thiếu/sai tham số bắt buộc — `session` và `msisdn` phải cùng có hoặc cùng không |
| `400` | Lỗi hệ thống / tích hợp |
| `401` | Session không hợp lệ hoặc không khớp msisdn |
| `402` | Cùng `request_id` đang được xử lý |
| `404` | Không có gói MyTV đang hoạt động trên CMS |
| `408` | Timeout gọi MyTV |
| `410` | Chưa check gói, hoặc quote đã hết hạn |

---

## 7. Kiến thức nền — KHÔNG phải việc của bạn

Cần để trả lời khi interviewer hỏi về codebase (vì nó là phần lớn của nFM Core).

**Realtime alarm stream (v2)** — viết bởi `PhatVh`:
- Native WebSocket trên kênh riêng "alarm", handshake `POST /realtimegw/token` → `WS ?token=`
- Toàn bộ socket + timer chạy **ngoài Angular zone** → frame không kích hoạt `ApplicationRef.tick()` của cả app
- Batch 50ms (`DEFAULT_BATCH_MS`) — v1 dùng `bufferTime(1000)` nên trễ ~1s
- `MAX_REPLAY_QUEUE = 20000` — queue khi snapshot chưa tải xong, vượt thì bỏ cũ nhất
- `MAX_CLEARED_TOMBSTONES = 10000` — tombstone cho dòng đã clear
- Store: đếm severity có clamp 0, chèn dòng mới lên đầu, `appendPage/reset = 0` để giữ scroll
- Watchdog 5 phút im lặng → check 30s → reconnect backoff vô hạn trần 30s → nút reconnect tay

**Cách trả lời nếu bị hỏi về phần này:**
> "That was a colleague's work — the realtime stream itself. I worked on the
> screens around it: the ticket monitoring area and the shared alert table."

### Vì sao FE phải xử lý stream cảnh báo lớn (câu hỏi hay)

| Tầng | Nguyên tắc |
|---|---|
| 1 | Socket chỉ là **đầu vào**, không phải chỗ render. `frame → normalize → store → selector → table` |
| 2 | **Batch** theo timer: render ≤ 1 lần mỗi frame budget, không phải 1 lần mỗi event |
| 3 | **Mọi collection phía client phải có trần** — không có trần = memory leak âm thầm |
| 4 | **Filter ở server** (`PUT /internal/realtime-sessions/{id}/filter`) — client chỉ nhận phần mình cần |
| 5 | **Store là nguồn sự thật duy nhất**, table chỉ là một *projection* — tách dữ liệu khỏi cách hiển thị |
| 6 | Render: paging + tô màu theo severity (UX quan trọng hơn tốc độ) |
| 7 | **Degrade gracefully**: mất mạng phải hiện ra, không được đóng băng UI |
| 8 | Backpressure: khi không kịp thì giữ critical, gộp bỏ low-severity |

**Câu trả lời 1 câu (không cần con số):**
> "The front end never renders an event — it renders a view of state. The socket
> is just an input into a bounded store: events are batched on a timer, every
> client-side collection has a hard cap, and filtering is pushed to the alarm
> session server-side, so an operator only receives the alarms they're
> responsible for."

---

## 8. Những câu KHÔNG nên trả lời

| Tuyệt đối không nói | Vì sao |
|---|---|
| "Khoảng 1,2 triệu cảnh báo" (bịa số) | Hỏi "lấy số liệu ở đâu, metric định nghĩa thế nào?" → mất luôn lý do được gọi |
| "Tôi build realtime WebSocket" | Không phải của bạn |
| "Tôi viết unit test" | Hiện chưa có test thật |
| "Kiến trúc Scene → ViewModel → Model" | Không liên quan, và bạn không phải người thiết kế |
| So sánh tiêu cực với đồng nghiệp/team khác | |
| Chi tiết nội bộ VNPT (tên khách hàng, host, cấu trúc DB, số lỗi) | Rủi ro bảo mật |

---

## 9. 5 câu nên hỏi lại interviewer

1. "How large is the team I'd be working with, and who does the FE work with on the backend?"
2. "What does the release process look like — how often do you ship?"
3. "What's the biggest frontend problem the team is facing right now?"
4. "How do you decide what's worth automating, and where do you want human review?"
5. "Which part of Tammi would I own end to end in the first three months?"
