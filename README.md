# AI-Based Government Health Scheme & Benefits Navigation System

A modern, responsive, citizen-friendly healthcare assistance web application built with **Python**, **Streamlit**, and **SQLite**. It helps Indian citizens discover verified central and state government health schemes, estimate eligibility, prepare required documents, chat with an AI scheme assistant, and track application steps.

> **Disclaimer:** This platform is an informational navigation prototype — not an official government portal. Eligibility results are **estimated** based on user-entered details and verified public guidelines; final approval depends on official government verification. Pre-loaded application tracker entries are clearly labeled **Sample Demo Data**.

---

## Key Features

1. **Modern Healthcare Homepage**
   - Blue, white, and light green responsive UI with custom logo, top status ribbon, sidebar navigation, KPI cards, and footer.
   - Welcome hero (*"Find the Right Government Health Scheme for You"*), working search bar, **Check Eligibility** button, category explorer, popular schemes & benefits, **About Us**, and working **Contact Us** form persisted in SQLite.
2. **User Profile & AI-Based Eligibility Assessment**
   - Collects name, age, gender, state, annual family income, family size, occupation, ration card availability, existing health insurance, and healthcare requirements with friendly form validation.
   - Matches user profiles against verified central and state schemes, ranks results with an Altair match-score chart, explains *why* a user may qualify, notes caveats, and clearly states eligibility is estimated.
   - Privacy-friendly local SQLite storage with a one-click **Clear My Profile Data** button.
3. **Verified Government Health Schemes Directory**
   - Search and filter by level (Central / State), category, state focus, and keyword.
   - Includes **Ayushman Bharat PM-JAY** (including universal **70+ Ayushman Vay Vandana Card**), **ABHA Health ID (ABDM)**, **RSBY** (accurately noted as discontinued & subsumed into PM-JAY), **Janani Suraksha Yojana (JSY)**, **Janaushadhi (PMBJP)**, and major state schemes:
     - Maharashtra — **MJPJAY**
     - Tamil Nadu — **CMCHIS**
     - West Bengal — **Swasthya Sathi**
     - Kerala — **KASP**
     - Telangana — **Rajiv Aarogyasri**
     - Rajasthan — **Mukhyamantri Ayushman Arogya (MAA) Yojana**
     - Gujarat — **PMJAY-MA**
     - Karnataka — **AB-ArK**
   - Displays description, benefits, eligibility criteria, required documents, step-by-step application procedure, helpline, and clickable official website links.
4. **Interactive AI Chatbot Assistant**
   - Profile-aware conversational assistant running locally (no mandatory external API keys required).
   - Answers questions about eligibility, documents, application procedures, RSBY migration, 70+ senior citizen rules, maternity care, affordable medicines, state schemes, and emergency helplines, with clickable recommended scheme buttons.
5. **Personalized Document Assistant**
   - Interactive checklist for each scheme persisted in SQLite with completion progress bar, profile-specific tips, custom document reminders, and downloadable **.txt** / **.csv** checklists.
6. **Application Tracking Dashboard**
   - View selected schemes, Altair status breakdown chart, pending tasks, update status/progress/priority/notes, inspect full **Application History** timeline, add new schemes, or remove entries.
7. **Emergency Help & Official Links**
   - Verified toll-free helplines (`112`, `108`, `104`, `14555`, `1800-11-4477`, `1800-233-2200`, `1800-425-3993`), official government portals directory, privacy notes, and fraud-prevention tips.

---

## Project Structure

```text
ai_health_scheme_navigator/
├── app.py              # Main Streamlit multi-page application & UI
├── database.py         # SQLite schema, verified scheme seed data & CRUD helpers
├── agents.py           # EligibilityAgent, SchemeChatbotAgent & DocumentAssistantAgent
├── utils.py            # Healthcare CSS theme, validation, helplines, links & formatters
├── requirements.txt    # Python dependencies
└── README.md           # Documentation & local setup instructions
```

---

## Running Locally

### 1. Navigate to the Project Directory
```powershell
cd C:\Users\hp\.gemini\antigravity\scratch\ai_health_scheme_navigator
```

### 2. (Optional) Create & Activate a Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Launch the Application
```powershell
streamlit run app.py
```

The app will open automatically in your browser at **http://localhost:8501**.

> On first launch, `database.py` automatically creates `health_navigator.db` with verified scheme data, default checklists, a welcome chat message, and clearly labeled sample demo tracking entries.

---

## Verified Official Sources

- Ayushman Bharat PM-JAY: https://pmjay.gov.in | https://beneficiary.nha.gov.in
- ABHA Health ID / ABDM: https://abha.abdm.gov.in | https://abdm.gov.in
- PM Bhartiya Janaushadhi Pariyojana: https://janaushadhi.gov.in
- myScheme (Government of India): https://www.myscheme.gov.in
- State portals: Maharashtra MJPJAY (`mjpjay.gov.in`), Tamil Nadu CMCHIS (`cmchistn.com`), West Bengal Swasthya Sathi (`swasthyasathi.gov.in`), Kerala KASP (`sha.kerala.gov.in`), Telangana Rajiv Aarogyasri (`rajivaarogyasri.telangana.gov.in`), Rajasthan SSO (`sso.rajasthan.gov.in`), Karnataka SAST (`sast.karnataka.gov.in`).
