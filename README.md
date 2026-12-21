# bondU Academy

**Family law education for couples in Rwanda — Django implementation (v1.0 pilot).**

bondU teaches intending and married couples their rights, responsibilities, and choices under Rwandan family law — before a disagreement becomes a court case. This repository contains the server-rendered Django web platform with an offline-capable learner flow, rule-based chatbot with legal citations, and staff analytics/CMS/case-management pages.

---

## Table of contents

1. [What's in this build](#1-whats-in-this-build)
2. [Out of scope for v1.0](#2-out-of-scope-for-v10)
3. [Requirements](#3-requirements)
4. [Quick start (Windows / PowerShell)](#4-quick-start-windows--powershell)
5. [Quick start (macOS / Linux)](#5-quick-start-macos--linux)
6. [First-run walkthrough](#6-first-run-walkthrough)
7. [URL map](#7-url-map)
8. [Offline test](#8-offline-test)
9. [Fixtures](#9-fixtures)
10. [Project layout](#10-project-layout)
11. [How the pieces fit together](#11-how-the-pieces-fit-together)
12. [Content model and admin](#12-content-model-and-admin)
13. [Chatbot rules and citations](#13-chatbot-rules-and-citations)
14. [Staff portal](#14-staff-portal)
15. [Deploying to a pilot host](#15-deploying-to-a-pilot-host)
16. [PRD coverage checklist](#16-prd-coverage-checklist)
17. [Troubleshooting](#17-troubleshooting)
18. [Credits and disclaimer](#18-credits-and-disclaimer)

---

## 1. What's in this build

### Learner-facing

- **Public site** — Home (with NISR 2025 statistics), About, How it works, Resources (FAQs + glossary), Contact
- **Accounts** — register a couple account, log in, log out, profile
- **Courses** — 3 courses in the catalog: *Marriage Foundations*, *Matrimonial Regimes & Property*, *Conflict Resolution & Divorce*
- **Lesson player** — module-by-module reading with sidebar navigation, mark-complete action, progress bar
- **Final exam** — 3 questions per course, server-side scoring, pass mark 70%, retake allowed
- **Grades and awards** — per-course progress, best score, certificates
- **Certificate** — printable *Certificate of Family Law Literacy* with a UUID, QR code, and public verification URL
- **Public verification** — `/verify/<uuid>/` works without a login and shows only holder name, course, score, date, and ID
- **Referral directory** — district-filtered list of Abunzi committees, legal aid, family counsellors, civil registrars
- **Ask bondU** — plain-language chatbot that answers from a vetted rule set, cites the relevant article, refuses out-of-scope questions, and shows a safeguarding notice for signs of domestic violence
- **Offline learning** — service worker caches learner/public pages; module-completion and exam-answer writes are queued in IndexedDB and replayed via a JSON sync API when connectivity returns

### Staff-facing (requires `CoupleProfile.is_staff_role = True`)

- **Analytics dashboard** — NISR 2025 distributions (province + marriage duration) plus live counts of learners, enrollments, exam attempts, passes, and certificates, and per-course breakdown
- **Content management** — one-click publish/unpublish per course, with preview and kiosk links
- **Users and cases** — list of learners with district, module progress, best exam score, certificates, deterministic signals (e.g., "exam failed", "asked about Article 156"), and a persisted Refer toggle (`FlaggedCase`)

### Cross-cutting

- **Role-based access** — public / learner / staff, enforced by decorators (`@login_required`, `staff_required`)
- **Kiosk mode** — `?kiosk=1` on any learner URL hides the nav, enlarges targets, and widens the layout; the same templates are reused
- **Sticky footer** — the footer stays at the bottom on every page
- **Print styles** — printing a certificate hides the header, footer, sync bar, and non-printing controls
- **Data-driven content** — courses, modules, questions, choices, chatbot rules, NISR statistics, and referral services all live in fixtures / Django admin, not code

---

## 2. Out of scope for v1.0

These are deliberately deferred. All of them are **additive** on top of the existing models and API endpoints:

- Android app and USSD/SMS channel
- Kinyarwanda and French translations
- Kinyarwanda speech-to-text and text-to-speech
- Retrieval-augmented chatbot (v1 is rule-based with citations)
- Adaptive learning paths
- Risk analytics beyond deterministic signals
- Content export (PDF/CSV) for institutional users
- Certificate verification against CRVS / civil registration data
- Audit log
- Kiosk hardware integration (Raspberry Pi, fingerprint/ID reader, thermal printer, solar module)

---

## 3. Requirements

- Python **3.11+** (works on 3.14 as tested)
- pip
- SQLite (bundled with Python) — PostgreSQL recommended for pilot deployment
- A modern browser for DevTools and offline testing (Chrome, Edge, Firefox, Safari)

Python packages (`requirements.txt`):

```text
Django>=5.0,<6.2
qrcode[pil]>=7.4
Pillow>=10.0

## 4. Quick start (Windows / PowerShell)

# 1. Enter the project root
cd A:\bondU

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create the database
python manage.py migrate

# 5. Load content and statistics fixtures
python manage.py loaddata fixtures/courses.json
python manage.py loaddata fixtures/nisr_2025.json
python manage.py loaddata fixtures/referral.json
python manage.py loaddata fixtures/bot_rules.json

# 6. Create a superuser (for Django admin)
python manage.py createsuperuser

# 7. Run the development server
python manage.py runserver

Open http://localhost:8000/ in your browser.

## 5. Quick start (macOS / Linux)

cd /path/to/bondU
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata fixtures/courses.json
python manage.py loaddata fixtures/nisr_2025.json
python manage.py loaddata fixtures/referral.json
python manage.py loaddata fixtures/bot_rules.json
python manage.py createsuperuser
python manage.py runserver



