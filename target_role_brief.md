# Target Role Brief

Source: `New Text Document.txt` (identical to `JD_Tammi_Web_Frontend_Developer.docx` in Downloads)

## Candidate
- **Full name:** Nguyễn Đức Anh
- **Phone:** 0357643988
- **Email:** ngn.ducanhwork@gmail.com
- **LinkedIn:** linkedin.com/in/dawork
- **GitHub:** github.com/nducanh1010
- **Portfolio:** `nducanh1010.github.io` — **đã thêm vào CV** (dòng liên hệ, sau GitHub). Trước đó
  URL trả 404 vì GitHub Pages chưa bật — **cần xác nhận URL đang trả 200**, nếu không thì bỏ lại.
- **Employer:** Vivas (VNPT Media) — Hanoi
- **Role:** Frontend Developer
- **Tenure:** 10/2024 – present (2 years 1 month)
- **Flagship project:** Minapp GDS (VNPT Media) — autopay management mini-app + MyTV landing page
- **API spec written by the team:** `API Client MyTV SuperApp.docx.txt` (author listed as Ngô Trung
  Tuyên, 11/09/2026) — the candidate consumed this spec on the FE side; they did not write it.

## The role
- **Title:** Web Frontend Developer (Nhân viên phát triển phần mềm - Web)
- **Company:** Viettel Telecom (recruited via Techasians)
- **Project:** Tammi
- **Location:** Số 1 Giang Văn Minh, Hanoi
- **Apply to:** ntthuy@techasians.com (recruiter — *not* the candidate's address)
- **Subject line:** `[Tammi] – Web Frontend Developer – Nguyễn Đức Anh`

## Requirements — mandatory
- JavaScript (ES6+), TypeScript, HTML5, CSS3/SCSS
- At least one of **ReactJS or Angular** (both is an advantage)
- State management: ReactJS → Redux/Zustand; Angular → RxJS/NgRx
- RESTful API integration
- Responsive UI, cross-browser
- Git, CI/CD
- Teamwork, communication, problem solving

## Requirements — preferred
- Next.js, micro-frontend, unit testing (Jest/Jasmine)
- Experience with web mini-apps / H5 running in a SuperApp (WebView) or OTT products with large
  user numbers (> 1 million users)
- VueJS or Node.js

## Education
- University degree in IT, Computer Science, Software Engineering or a related field

## Tech stack — verified from source (14 repos under Vivas)

| Area | Technologies |
|---|---|
| Frameworks | ReactJS 19, **Next.js 16**, **Lynx** (`@lynx-js/react` 0.121 + lynx-ui 3.135), Vue 3, Nuxt, Angular |
| State | **Zustand 5** (landing page: SessionStore + PackageStore), **TanStack Query** (mini-app), **NgRx** + RxJS (nfm-*) |
| Languages | TypeScript 5.8–5.9, JavaScript ES6+, SCSS, Tailwind CSS |
| API | RESTful APIs, HTTP POST/JSON, AbortController, idempotency (`request_id`), 9 business error codes, SockJS realtime |
| Testing | Vitest, Testing Library, Jest, SonarQube, ESLint, Prettier |
| Build / DevOps | Rspack/rspeedy, Vite, GitLab CI, Jenkins, Dockerfile |
| i18n | next-intl, i18next/react-i18next, vue-i18n |

> **Important correction on Redux.** The Redux claim was checked against the source: the MyTV
> purchase flow uses **Zustand**, and the Lynx mini-app uses **TanStack Query**. **No Redux
> appears in any `package.json` under Vivas.** NgRx (Angular's Redux) is what appears, in the
> `nfm-*` projects. The CV claims Zustand / TanStack Query / NgRx / RxJS accordingly — never
> "Redux" for the React work.

## JD match

| JD requirement | Status |
|---|---|
| JavaScript ES6+, TypeScript, HTML5, CSS3/SCSS | ✅ |
| ReactJS **or** Angular (both is an advantage) | ✅ **both** |
| State: Redux/Zustand or RxJS/NgRx | ✅ Zustand + NgRx/RxJS |
| RESTful API | ✅ |
| Responsive, cross-browser | ✅ (device compatibility on iOS/Android, WebView on web) |
| Git, CI/CD | ✅ |
| **Preferred:** Next.js | ✅ |
| **Preferred:** Unit testing (Jest/Jasmine) | ⚠️ setup only, no test cases — not claimed |
| **Preferred:** mini-app in a SuperApp (WebView) or OTT, >1M users | ✅ **strongest evidence — Lynx + MyTV OTT on MyVNPT** |
| **Preferred:** micro-frontend | ❌ not claimed |
| Preferred: VueJS or Node.js | ✅ (Vue 3 / Nuxt, NestJS — personal projects) |
| Education in IT/CS/SE | ✅ Information Technology, HUNRE, 2024 |

---

# Evidence found in the working folder

## `API Client MyTV SuperApp.docx.txt` — MyVNPT SuperApp / MyTV (OTT) API spec

| | |
|---|---|
| Organisation | VNPT Media |
| Team | Digital transaction platform development |
| Document | Tài liệu API Client MyTV SuperApp, v1.0 |
| Author | Ngô Trung Tuyên |
| Date | 11/09/2026, Hanoi |
| Audience | MyVNPT application |

**Contents:** spec for the 3 APIs the SuperApp calls in the MyTV subscription flow:
1. `package-available` — package catalogue (parent/child categories, 90+ fields per package)
2. `check-sub-by-pkg-code` — subscription eligibility check
3. `package-register` — subscription registration

Technically notable:
- HTTP POST JSON, RESTful, `application` = IOS / ANDROID / **WEB** / WAP
- **Idempotency** via `request_id`, 600s window; safe retry on connection loss
- 300s quote validity between the check and register steps
- 9 business error codes (0, 1, 04, 400, 401, 402, 404, 408, 410)
- i18n `vi-VN` / `en-US`
- Display rules: never compute the discount percentage locally — only show a label when the API
  returns the rate

## `MiniApp - Thanh toán tự động | GDS wiki.html` and `miniApp - Tiện ích myTV | GDS wiki.html`

Confluence wiki exports of the **GDS** project for the **MyVNPT SuperApp**, including the screen
inventory and business flows:

- **Autopay management** (`UC_01`, `UC_03`, `UC_05`): retrieve autopay registrations and unpaid
  invoices for the logged-in number; register / edit autopay; set up autopay for electricity and
  water. Calls `getListReceiverSdk` (CoreApp Money) and `/get_bill` (Core Thu Hộ). Classifies the
  subscriber as prepaid / postpaid / roaming. De-duplicates payment codes and lazy-loads the
  remainder.
- **MyTV utilities**: onboarding → shop campaign → package catalogue (Featured / Add-on tabs) →
  package group detail → billing cycle → sign-in → payment source → transaction result, with the
  "not eligible to subscribe" and "transaction failed" states.
- Wider ecosystem: Home (personal / group, FEED, Internet / Mobile / Roaming widgets), Shop
  (VNPT Shop), Utilities, RewardHub & Loyalty, CMS configuration tools, API document set.

## `github.com/nducanh1010` — 22 public repositories

| Repository | Why it matters |
|---|---|
| `td-shop-app` (TypeScript) | e-commerce platform in three modules: td-api, td-erp, td-web |
| `next-soundcloud` (Next.js, TypeScript, Docker) | Next.js + Docker, dev/prod environments |
| `NestJs_Fundamental` (NestJS, Docker) | full-stack backend + frontend, Docker build and deploy |
| `coffee-wind` (Nuxt.js) | Nuxt landing page → supports the VueJS claim |
| `trello-web` + `trello-api` (JavaScript) | a web app with its own API |
| `Vue_BabylonJs` | Babylon.js 3D graphics in Vue |
| `element-plus` | fork — a Vue 3 UI library; **not original work**, do not claim it |
| `redux-fundamentals` | starter template for the "Hỏi Dân IT" tutorial series, credited to that author — **not original work**, but it justifies listing Redux as a skill |

## Personal portfolio

`nducanh1010.github.io` is a **Nuxt + Tailwind + i18n** site with two commits and no README. The
source is there but GitHub Pages is not enabled, so the live URL returns 404. Deploy it (Settings
→ Pages → deploy from branch) and add the link to the CV header.

---

# nFM — Network Fault Management (VNPT Net)

Two products, both Angular front-ends over the same codebase family:

| Repo | Product | Stack |
|---|---|---|
| `nfm-vvas`, `nfm-webapp` | **nFM RAN** — "ultima" v12.2.0 | **Angular 12**, NgRx 12.5, RxJS 6.6, PrimeNG 12.2, Nx monorepo |
| `nfm-fe` | **nFM Core** | **Angular 15.2**, NgRx 15.4, PrimeNG 15.3 |
| `new-web` | SmartQC-web v2.5.1 (different product) | Angular 16, no NgRx |

`nfm-vvas` and `nfm-webapp` have an **identical 52-module list** — same product, two deployments.
`nfm-fe` is a separate, smaller Core product (5 module groups).

### Candidate's own modules

**nFM RAN (`nfm-vvas`)**
| Module | What it does |
|---|---|
| `alarm-dashboard` | Disconnect analysis by province and region with drill-down charts (`chart-disconnect-by-province`, `chart-compare-disconnect-by-region`, `chart-disconnect-unprocess-by-province`) |
| `send-alarm-config` | Alarm notification rules — severity and device group → SMS to the on-call engineer |
| `send-alarm-manual` | Manual alert dispatch |
| alarm report modules | Excel / CSV export via the shared `Util.checkExportFile` (binary response → object URL → download) |
| i18n | Vietnamese / English translation of the affected screens (`@ngx-translate`) |

**nFM Core (`nfm-fe`)**
| Path | What it does |
|---|---|
| `shared/component/realtime-table/` | Shared realtime table component |
| `fms/component/ticket-monitoring/` | Incident / alarm ticket monitoring (the "điều hành" area) |
| `fms/component/category/ticket-creation-config/` | Ticket creation configuration |
| `fms/component/dashboard/` | Alarm dashboard |
| `fms/component/shift-dashboard/` | Shift dashboard |
| `fms/component/category/shift-kpi-dashboard/` | Shift-scoped KPI dashboard |
| `fms/component/report/report_ticket/` | Report / statistical data and KPI configuration APIs |

**Reporting service (`nfm-service-report`)** — Spring Boot, package `vn.vnpt.net.oss.report`:
`collectors → enrich → inserters → cache (Redis) → consumer (RabbitMQ) → web`, JPA + ClickHouse,
Apache POI for Excel, 533 Java files, `CLAUDE.md` at the repo root (AI-assisted workflow).

**55 feature modules** in `nfm-vvas/src/app/module`, domain = telecom OSS fault management:
- **Alarm lifecycle**: `alarm-dashboard` (45 files), `alarm-list` (26), `alarm-formula`,
  `alarm-severity`, `alarm-type`, `alarm-chain-config`, `alarm-handling-guide`,
  `send-alarm-config` / `-group` / `-history` / `-manual`, `enrich-alarm-data-config`,
  `hardware-alarm-library`, `time-deduction`
- **RAN entities**: cell / site-0, RRU, BBU, CPE, card, station, building, POI/VIP station
- **CORE entities**: NE, alarm network object, TSS ticket report
- **13 report modules**: BBU, RRU, cell, site-0, station availability / disconnect, hardware
  priority / EAS, cell disconnect, offline, TSS ticket
- **Admin**: permission-group, system-config-management, header-management, data-mapping,
  cpe-layout, user / user-info, activity-log, operation-document

**Supporting stack**: SockJS + STOMP (realtime), Leaflet + Google Maps (maps), Syncfusion
ej2-diagrams, Chart.js, FullCalendar, TinyMCE, xlsx + jsPDF/autoTable (export), @ngx-translate,
PrimeNG/PrimeFlex, **Jasmine + Karma + Protractor** (125 spec files), Karma coverage, 4
environments (dev / sandbox / prod), GitLab CI + Jenkinsfile + Dockerfile + nginx.

**nFM Core architecture** (from the source-code description document): 4 source blocks —
backend **Spring Boot**, frontend **Angular**, ETL **Groovy / NiFi**, detect engine
**Flink / Kafka**; data layer **ClickHouse**, Redis cache, Kafka topics.

**Delivery documentation set** (present in the working folder):
SRS (nFM Core v0.6, nFM RAN v1.0), URD, LLD, ATP (acceptance test plan), OAT, test result
reports, bug list, user manual (UM), pentest coordination, UAT mapping, source-code description
(3,525 paragraphs, produced with "Codex + 4 independent agents"), and evaluation reports for the
Vivas software team.

> **Confidentiality:** the CV must describe this generically — no module names, customer names,
> internal hosts, defect data or figures taken from VNPT documents. Use the stack and the scope,
> not the internals.

---

# Open items

| # | Item | Why it matters |
|---|---|---|
| 1 | **Angular project details** — name, dates, role, scope, scale | First half of the tenure; the last two placeholders in the CV |
| 2 | **Progression over 2 years** — independence, mentoring, ownership, code review | Turns "2 years" into "2 years with direction" |
| 3 | **Scale numbers** — see the strategy in `interview_notes.md` | JD states "> 1 million users" |
| 4 | **Agile / Scrum** — usable? | JD keyword |
| 5 | **Figma** — usable? | JD keyword ("Chuyển đổi thiết kế (Figma)") |
| 6 | **Deploy the portfolio** | Link đã đưa vào CV — cần xác nhận URL còn sống (không còn là dead link) |
| 7 | **GitHub / LinkedIn / Portfolio** | Cả 3 đã có trong header. Portfolio = `nducanh1010.github.io` |
