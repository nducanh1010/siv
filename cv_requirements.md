# Đặc tả CV — Nguyễn Đức Anh

> File này ghi lại **toàn bộ yêu cầu và quyết định** đã chốt trong quá trình làm CV.
> Mục đích: lần sau chỉ cần đọc file này + `resume.json`, không phải đoán lại.
> File sinh CV: `resume.json` (nguồn duy nhất) → `output/` (docx, pdf, tex, txt).

---

## 1. Format (bắt buộc — copy từ file mẫu `CV_Extracted.docx`)

| Hạng mục | Giá trị |
|---|---|
| Khổ giấy | A4 (Letter 12240×15840 twips) |
| Margin | 0.8" cạnh · 0.7" trên/dưới |
| Font | Calibri, **một font duy nhất** (điều kiện ATS) |
| Cỡ chữ | Heading 12pt · tên 14pt · thân 10pt · dòng phụ 9.5pt |
| Heading | IN HOA, đậm, **dưới có đường kẻ ngang full-width** |
| Bullet | **style `ListBullet` thật của Word** (có `word/numbering.xml`), không phải ký tự `•` gõ tay |
| Bullet lề | indent 0.25", hanging 0.25" |
| Ngày / địa điểm | **tab stop phải tại 9360 twips** (cách mép phải 0.4") |
| Màu | **đen tuyệt đ absoli** — không dùng xám. File mẫu không có màu nào |
| Trang | **1 trang** |

### Hình dạng entry (giống hệt file mẫu)

```
Frontend Developer — Vivas                                    Hanoi
TypeScript, Angular, NgRx, ...                 Oct 2024 – Present
```
- Dòng 1: **đậm** (vai trò + công ty) · tab · *nghiêng* (địa điểm)
- Dòng 2: *nghiêng 9.5pt* (dòng tech stack) · tab · *nghiêng* (ngày)

### Hình dạng project block (concept của file mẫu)

```
nFM — Network Fault Management                  Nov 2025 – Present
Angular, NgRx, RxJS, PrimeNG, Chart.js
  • bullet
  • bullet
```
- Dòng 1: **đậm** (tên project) · tab · *nghiêng* (ngày)
- Dòng 2: *nghiêng* (tech stack của project)
- Sau đó là bullet của project đó

**Đây là điểm khác biệt "concept" giữa file mẫu và CV của bạn** — mỗi dự án là 1 block đầy đủ, không phải sub-heading trần.

---

## 2. Thứ tự section

```
1. Tên + headline + liên hệ
2. PROFESSIONAL EXPERIENCE
3. EDUCATION
4. LANGUAGES
5. TECHNICAL SKILLS        ← cuối cùng, giống file mẫu
```

> **Lưu ý:** `resume-section-builder` khuyên đặt Skills thứ 2 cho vai trò kỹ thuật.
> Ta đặt cuối **theo yêu cầu của bạn**, khớp file mẫu. Nếu sau này đổi ý, chỉ cần sửa thứ tự trong
> `build_resume.py`.

---

## 3. Quy tắc viết bullet (rút từ file mẫu)

**Công thức giọng file mẫu:**
> *[Động từ] + [thứ bạn tạo ra] **– giải thích bằng lời thường nó làm gì –** + [phạm vi]*

| Nên | Không nên |
|---|---|
| Giải thích bằng lời thường | Liệt kê cơ chế kỹ thuật liên tiếp |
| Dấu `–` để giải thích | Dấu `—` hoặc mệnh đề kỹ thuật dài |
| Nói **tác dụng** cho người dùng | Nói kiến trúc (`Scene → ViewModel → Model`) |
| Nêu kỹ thuật, không nêu tên máy | Liệt kê iPhone/Samsung/Vivo |
| 1–2 dòng | 4 dòng |
| Dùng số thật | Bịa số, hoặc dùng cụm mơ hồ |

**Cụm đã bị loại vì không có ý nghĩa:**
- `at a glance` — rỗng, ai cũng nói
- `end to end` — mơ hồ, không kiểm chứng được (**không có nghĩa là "confirm dữ liệu đúng"**)
- `normalised error handling around business error codes` — kỹ thuật thuần, recruiter không quan tâm
- `Scene → ViewModel → Model` — kiến trúc nội bộ, không liên quan tới vai trò FE
- `localised it for vi-VN / en-US` — trùng với mục LANGUAGES
- Tên máy cụ thể (iPhone, Samsung, Vivo)

**Từ đã loại khỏi TECHNICAL SKILLS** (vì không phải việc của bạn / không liên quan):
`WebSocket` · `STOMP` · `Tailwind CSS` · `Nuxt` · `NestJS` · `Node.js` · `Vite` *(giữ lại ở block stack chỗ nó dùng)*

---

## 4. TECHNICAL SKILLS — 2 dòng, đúng kiểu file mẫu

```
Programming:   TypeScript, JavaScript (ES6+), HTML5, CSS3/SCSS
Technologies: ReactJS, Next.js, Angular, VueJS / Vue 3, Lynx (cross-platform),
              PrimeNG, Redux, Zustand, NgRx, RxJS, RESTful APIs, HTTP POST / JSON,
              Rspack, Vite, Git, CI/CD (GitLab, Jenkins, Docker)
```

**Quy tắc:** chỉ ghi công nghệ **thực sự liên quan** và **bạn bảo vệ được**.
i18n (`@ngx-translate` / `i18next` / `next-intl`) đặt ở **tech stack của block**, không đặt trong TECHNICAL SKILLS.

---

## 5. BẢNG SỞ HỮU CODE — dùng để kiểm tra mọi claim

Nguồn: `git log` trên 10 repo tại `C:\Users\Admin\Desktop\Vivas`.
Bạn = `ducanh` / `anhnd1` / `Nguyễn Đức Anh 1` — **cùng email `anhnd1@vivas.vn`, 2 git identity**.

### nFM RAN — `nfm-vvas` + `nfm-webapp` (Angular 12)

| Module | Của bạn |
|---|---|
| `send-alarm-config` | 45/47 + 63/66 → **95%** |
| `send-alarm-manual` | 31/33 + 37/40 → **93%** |
| `send-alarm-group-config` | 25/28 + 29/32 → **90%** |
| `send-alarm-history` | 14/16 + 16/19 → **86%** |
| `alarm-dashboard` | 27/63 + 50/86 → 42–58% |
| `alarm-bbu-report`, `alarm-cell-report`, `alarm-rru-report`, `alarm-site-0-report`, `alarm-card-site-0-report`, `hardware-all-report`, `hardware-eas-report`, `hardware-priority-report` | **100%** |

### nFM Core — `nfm-fe` (Angular 15)

| Module | Của bạn |
|---|---|
| `shift-dashboard` | 40/70 → **57% (#1)** |
| `ticket-creation-config` | 26/67 → **38% (#1)** |
| `dashboard` | 27/96 → 28% (#2) |
| `ticket-monitoring` | 12/46 → 26% |
| `realtime-table` | 18/199 → 9% |

### Mini-app Lynx — `miniappmyvnpt`

`AutoPaymentScene` 32/94 (34%) · `Manager` 9/20 (45%).
File bạn sửa nhiều nhất: `PhoneTopUpView`, `PhoneTopUpRegisterView`, `AutoPaymentView/Model/ViewModel`,
`ElectricityBillRegisterView`, `WaterBillPayment*`, `BillConfirmBottomSheet`, `API.ts`, `AutoPaymentService`.
**Scene của bạn là thanh toán tự động. Mini-app Lynx KHÔNG có scene MyTV.**

### Vue — `omni-chanel` (369), `omni-client` (164), `bis-fe` (155), `2nd-brand-*` (73)

### VNPT AI Camera — `vivas-vqec-fe` (repo tên: **camera-ai-web**)

| | |
|---|---|
| Sản phẩm | Admin web platform cho **VNPT AI Camera** — camera AI, live view, PTZ, playback, quản lý sự kiện, quản lý thiết bị |
| Của bạn | **96 commit** · 14/09/2026 → 22/10/2026 · 15% repo (640 commit) |
| Stack | Vue 3.5, TypeScript, Tailwind CSS 4, Pinia, Vue Router, Element Plus, PrimeVue |
| File bạn sửa nhiều nhất | `index.vue` (68) · `vi.ts` (21) + `en.ts` (20) **i18n** · `SideBar.vue` (15) · `tailwind.css` (13) · `global.css` (9) · `Table.vue` (7) · `ImportExport.vue` (7) · `AppBreadcrumb.vue` (7) · `BaseDynamicTabs.vue` (6) · `useOsdConfig.ts` (5) · `OperationLog.vue` (5) · `coding-rule.md` (4) |
| Việc thật | Dựng UI từ **spec Figma** (`aside: áp dụng Figma spec`, `button: primary dùng pt passthrough theo Figma spec`, `Pagination: áp dụng Figma spec`) · UI tab WiFi (Available/Manual) + validate form · checklist triển khai các tab Network (WiFi/NAT/4G-5G/ONVIF) · sidebar + breadcrumb + layout · bản dịch vi/en |

### Tổng công sức theo repo (đếm `--all`, tất cả nhánh)

> ⚠️ **Sửa lỗi phương pháp:** lần đầu tôi chỉ đọc **nhánh mặc định** → **thiếu sót** phần làm việc trên
> nhánh feature chưa merge. Phải luôn dùng `git log --all`. Số % ở đây thấp hơn vì tính cả nhánh của
> người khác; **số % theo module** (bảng trên) mới là con số có ý nghĩa "bạn sở hữu module này".

| Repo | Của bạn | Tổng | % | Giai đoạn |
|---|---|---|---|---|
| nfm-fe (Core) | 208 | 1298 | 16% | 11/2025 → 10/2026 |
| nfm-webapp | 165 | 1229 | 13% | 01/2026 → 06/2026 |
| nfm-vvas (RAN) | 119 | 1017 | 11% | 01/2026 → 05/2026 |
| miniappmyvnpt (Lynx) | 55 | 1442 | 3% | 08/2026 → 10/2026 |
| omni-chanel | 377 | 2190 | 17% | 04/2025 → 11/2025 |
| omni-client | 177 | 2277 | 7% | 04/2025 → 11/2025 |
| bis-fe | 158 | 861 | 18% | 07/2025 → 10/2025 |
| 2nd-brand-ctv | 50 | 84 | **59%** | 07/2026 → 08/2026 |
| 2nd-brand-portal | 38 | 124 | 30% | 07/2026 → 08/2026 |
| **vivas-vqec-fe** | **96** | 640 | 15% | **09/2026 → 10/2026** |
| vivas-bhtm-web | 1 | 193 | 0% | 07/2026 |
| new-web | 5 | 3260 | 0% | 06/2026 |

### ⚠️ KHÔNG PHẢI CỦA BẠN — không được khai

| Thứ | Ai viết |
|---|---|
| Toàn bộ `surveillance-warning-v2` (WebSocket channel, `DEFAULT_BATCH_MS = 50`, `runOutsideAngular`, store merge, tombstone, backoff/watchdog) | **`PhatVh`**, 1 commit 14/10/2026 — bạn **0 commit** |
| `src/Utils/SafeArea.ts` | `hieunguyen952710` |
| `src/Utils/Keyboard.ts` | `dangth` |
| 22/23 spec file ở `nfm-fe` (12 file trong v2) | người khác |
| `checkExportFile` — **phần thân** | bạn viết lại (blob, anchor, `.xlsx`/`.csv`, revoke) → claim export hợp lệ |

### 3 spec file thật của bạn — đều là scaffolding mặc định

`send-alarm-config.component.spec.ts` · `send-alarm-group-config.component.spec.ts` ·
`chart-nearest-month-by-province.spec.ts` — tất cả chỉ có `it('should create')` + `toBeTruthy()`.

---

## 6. Con số đang dùng trong CV — và nguồn của từng số

> Mỗi số dưới đây đều **đếm được từ git**, không phải ước lượng. Đây là bảng để bạn tra khi
> interviewer hỏi "con số đó từ đâu?".

| Số / claim trong CV | Nguồn xác minh | Cách giải thích khi bị hỏi |
|---|---|---|
| **"all eight alarm and hardware report modules"** | 8 module report trong `nfm-vvas` + `nfm-webapp`: `alarm-bbu`, `alarm-cell`, `alarm-rru`, `alarm-site-0`, `alarm-card-site-0`, `hardware-all`, `hardware-eas`, `hardware-priority` — **100% commit của bạn** | "There were eight report modules on the alarm and hardware side, and I wrote all of them — the module, the query behind it and the export." |
| **"shipped in both the RAN deployments"** | Cùng bộ module tồn tại ở 2 repo: `nfm-vvas` (RAN) + `nfm-webapp` (deploy thứ 2) | "The same codebase is deployed twice — one instance per tenant — and the notification rules and reports work the same in both." |
| **"the two modules I led on the Core product"** | `shift-dashboard` 40/70 (57%, **#1**), `ticket-creation-config` 26/67 (38%, **#1**) trong `nfm-fe` | "Those were the two modules I wrote most of on the Core side — the shift dashboard and the ticket creation settings." |
| "the alarm, cell, RRU, site and hardware" (5 nhóm thiết bị) | `NE_TYPE_LIST` + tên module report trong code | "The reports are split by what failed: the radio unit, the cell, the card, the site and the hardware as a whole." |
| "96 commit ở VNPT AI Camera" *(chưa đưa vào CV — để dự phòng)* | `vivas-vqec-fe`, 14/09–22/10/2026 | "I was on it for about six weeks — the network and WiFi settings screens." |
| **"the Mini-app mini-app"** — số **màn hình** | Chưa có | ⚠️ **Cần bạn đếm**: bao nhiêu màn hình trong `AutoPaymentScene` + landing page? Đây là số dễ nhất để lấy và có giá trị nhất |
| **quy mô người dùng / cảnh báo** | Chưa có, và bạn nói không đưa được | Xem mục "số liệu" bên dưới |

### Chiến lược khi KHÔNG có số lượng

Đừng bịa. Thay vào đó dùng **3 loại số thay thế** đã verify:
1. **Số module bạn sở hữu**: 8 report · 4 module notification · 2 module Core (#1) · 16 module tổng
2. **Số deployment**: 2 bản deploy của cùng sản phẩm nFM · 2 sản phẩm VNPT (Net + Media)
3. **Số nhóm nghiệp vụ**: 5 loại thiết bị trong báo cáo · 3 nhóm rule notification (đơn / nhóm / thủ công)

Và câu trả lời khi bị hỏi "bao nhiêu cảnh báo?":
> "I don't have the exact figure, but the design point is that the operator only receives the alarms
> they're responsible for — filtering happens on the server through the alarm session, the client-side
> queue is hard-capped, and events are batched on a timer rather than rendered one by one."

---

## 7. Đối chiếu JD Viettel (Tammi)

| Yêu cầu | Trạng thái |
|---|---|
| JavaScript ES6+, TypeScript, HTML5, CSS3/SCSS | ✅ |
| ReactJS **hoặc** Angular (cả hai = lợi thế) | ✅ **có cả hai** |
| State: Redux/Zustand / RxJS/NgRx | ✅ Zustand + NgRx + RxJS |
| RESTful API | ✅ |
| Responsive, cross-browser | ✅ (bullet landing page) |
| Git, CI/CD | ✅ |
| **Ưu tiên:** Next.js | ✅ |
| **Ưu tiên:** Unit Test (Jest/Jasmine) | ⚠️ **chưa có test thật** — xem `interview_prep.md` §5 |
| **Ưu tiên:** mini-app/H5 trong SuperApp (WebView) hoặc OTT >1M users | ✅ **mạnh nhất** |
| **Ưu tiên:** micro-frontend | ❌ không có, không khai |
| Ưu tiên: VueJS hoặc Node.js | ✅ VueJS |
| Học vấn CNTT/KHMT/KTPM | ✅ CNTT, HUNRE, 2024 |

---

## 8. Còn phải làm

| # | Việc | Ghi chú |
|---|---|---|
| 1 | **Số liệu** | 3 số chắc chắn có thể khai: 8 module report (100%), 2 deployment (RAN + Core), 5 nhóm thiết bị (alarm/cell/RRU/site/hardware). Cần thêm: quy mô người dùng / cảnh báo, số màn hình |
| 2 | **Hiểu nghiệp vụ** | Xem `domain_notes.md` — đây là thứ thay cho việc viết test. Không khai Jasmine (chưa có test thật); bù lại bằng chiều sâu nghiệp vụ |
| 3 | **Portfolio** | `nducanh1010.github.io` — **đã thêm vào dòng liên hệ** của CV. Trước đó trả 404 (GitHub Pages chưa bật) — cần xác nhận URL còn sống |
| 4 | **Dòng ngày của "Frontend Developer"** | Đang nằm lệch dòng (vì đã bỏ dòng stack cấp job cho khớp concept file mẫu). Chọn: để trống, hay đưa `TypeScript` vào? |

---

## 9. Toolchain

```bash
# build lại từ resume.json
python ~/.claude/skills/resume-builder/scripts/build_resume.py resume.json --outdir output

# kiểm tra ATS + format
python ~/.claude/skills/resume-builder/scripts/ats_scan.py     output/Nguyen_Duc_Anh_CV.docx
python ~/.claude/skills/resume-builder/scripts/verify_format.py output/Nguyen_Duc_Anh_CV.docx
python ~/.claude/skills/resume-builder/scripts/validate_tex.py output/Nguyen_Duc_Anh_CV.tex
python ~/.claude/skills/resume-builder/scripts/analyze_docx.py  output/Nguyen_Duc_Anh_CV.docx

# sinh PDF (phải chạy INLINE, không spawn process con — Word COM sẽ treo)
# xem SKILL.md của resume-builder, phần "PDF (optional)"
```

> **Bẫy đã gặp:** mở file CV trong Word sẽ khoá file → build báo `PermissionError`.
> Đóng file CV trong Word trước khi rebuild (script tự đóng được, nhưng bạn đang mở để review thì mất tab).

---

## 10. Bài học rút ra trong quá trình này (để không lặp lại)

1. **Đọc code trước khi viết.** "50ms batch" và "WebSocket ngoài Angular zone" nghe rất đúng — nhưng là của đồng nghiệp. `git blame` mất 5 phút, hơn là đưa sai công lên CV rồi bị hỏi trong phỏng vấn.
2. **"Kiểm tra bằng công cụ" chứ không "khẳng định bằng lời."** Đã có nhiều lần tôi nói "đã chuyển xong" trong khi thực tế chưa (format, bullet, LaTeX). Giờ mọi thay đổi đều có script kiểm chứng: `ats_scan.py`, `verify_format.py`, `validate_tex.py`, và đo số dòng thật bằng `Range.ComputeStatistics(1)`.
3. **Bullet nên nói tác dụng, không nói cơ chế.** Đây là xu hướng bạn nhắc 3 lần — tôi đã sửa sai 2 lần rồi mới nắm.
4. **Sở hữu code = thứ đáng kê nhất.** CV của bạn mạnh hơn hẳn bản "nói về kiến trúc" khi nói đúng phần bạn sở hữu: 8 module report 100%, shift-dashboard #1, send-alarm-config 95%.
