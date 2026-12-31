"""UI styling, constants, validation, and formatting helpers."""

from __future__ import annotations

import csv
import html
import io
import re
from typing import Any, Dict, List, Tuple

APP_NAME = "AI-Based Government Health Scheme & Benefits Navigation System"
APP_SHORT_NAME = "Health Scheme Navigator"
APP_TAGLINE = "Citizen-First Healthcare Benefits & Eligibility Assistant"

INDIAN_STATES: List[str] = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chhattisgarh",
    "Delhi (NCT)",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Puducherry",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal",
    "Jammu & Kashmir",
    "Ladakh",
    "Chandigarh",
    "Andaman & Nicobar Islands",
    "Dadra & Nagar Haveli and Daman & Diu",
    "Lakshadweep",
]

GENDER_OPTIONS: List[str] = ["Female", "Male", "Transgender", "Prefer not to say"]

OCCUPATION_OPTIONS: List[str] = [
    "Salaried (Private Sector)",
    "Government Employee / Pensioner",
    "Self-Employed / Small Business",
    "Farmer / Agricultural Worker",
    "Daily Wage / Construction Worker",
    "Unorganized Sector / Street Vendor / Domestic Worker",
    "Student",
    "Homemaker",
    "Retired / Senior Citizen",
    "Unemployed",
    "Other",
]

RATION_CARD_OPTIONS: List[str] = [
    "None / Not Available",
    "Antyodaya Anna Yojana (AAY)",
    "Below Poverty Line (BPL) / Priority Household (PHH)",
    "Yellow / Orange Ration Card (State-specific)",
    "Above Poverty Line (APL) / White Ration Card",
    "Jan Aadhaar / Food Security Card",
    "Applied / Pending",
]

EXISTING_INSURANCE_OPTIONS: List[str] = [
    "None",
    "Private Individual / Family Insurance",
    "Employer Group Health Insurance",
    "ESIC (Employees' State Insurance)",
    "CGHS / State Govt. Employee Medical Scheme",
    "Existing Ayushman / State Health Card",
    "Not Sure",
]

HEALTHCARE_NEEDS_OPTIONS: List[str] = [
    "General Hospitalization & Surgery",
    "Senior Citizen Care (70+ yrs)",
    "Maternity & Newborn Care",
    "Affordable Generic Medicines",
    "Digital Health Records (ABHA ID)",
    "Critical Illness / Tertiary Care",
    "Chronic Disease Management",
    "Preventive Checkups & Diagnostics",
    "Accidental / Emergency Care",
]

APPLICATION_STATUSES: List[str] = [
    "Draft",
    "Documents Ready",
    "Submitted",
    "Under Verification",
    "Approved",
    "Action Needed",
]

STATUS_PROGRESS_MAP: Dict[str, int] = {
    "Draft": 15,
    "Documents Ready": 40,
    "Submitted": 60,
    "Under Verification": 80,
    "Approved": 100,
    "Action Needed": 50,
}

STATUS_COLOR_MAP: Dict[str, Tuple[str, str]] = {
    "Draft": ("#F1F5F9", "#475569"),
    "Documents Ready": ("#E0F2FE", "#0369A1"),
    "Submitted": ("#DBEAFE", "#1D4ED8"),
    "Under Verification": ("#FEF3C7", "#92400E"),
    "Approved": ("#DCFCE7", "#166534"),
    "Action Needed": ("#FEE2E2", "#991B1B"),
}

NAV_PAGES: List[str] = [
    "Home",
    "My Profile & Eligibility",
    "Explore Schemes",
    "AI Chatbot Assistant",
    "Document Assistant",
    "Application Tracker",
    "Emergency & Official Links",
]

EMERGENCY_HELPLINES: List[Dict[str, str]] = [
    {
        "number": "112",
        "title": "National Emergency Response (ERSS)",
        "desc": "Single toll-free number across India for medical, ambulance, police, and fire emergencies.",
        "availability": "24×7 Toll-Free",
        "accent": "danger",
    },
    {
        "number": "108",
        "title": "Emergency Medical Ambulance",
        "desc": "Dedicated ambulance dispatch for accidents, trauma, critical illness, and maternity emergencies (active across most states).",
        "availability": "24×7 Toll-Free",
        "accent": "danger",
    },
    {
        "number": "104",
        "title": "Health Information Helpline",
        "desc": "Non-emergency medical advice, hospital directory details, and public health grievance support (available in many states).",
        "availability": "24×7 Toll-Free",
        "accent": "blue",
    },
    {
        "number": "14555",
        "title": "Ayushman Bharat PM-JAY Helpline",
        "desc": "Official helpline for eligibility checks, card status, empanelled hospitals, and complaints (alternate: 1800-111-565).",
        "availability": "24×7 Toll-Free",
        "accent": "green",
    },
    {
        "number": "1800-11-4477",
        "title": "ABHA / ABDM Digital Health Helpline",
        "desc": "Official support for creating an ABHA Health ID, linking digital records, and technical queries (short code: 14477).",
        "availability": "Toll-Free Support",
        "accent": "blue",
    },
    {
        "number": "1800-233-2200",
        "title": "Maharashtra MJPJAY Helpline",
        "desc": "State helpline for Mahatma Jyotirao Phule Jan Arogya Yojana support and hospital queries (alternate: 155388).",
        "availability": "Toll-Free",
        "accent": "green",
    },
    {
        "number": "1800-425-3993",
        "title": "Tamil Nadu CMCHIS Helpline",
        "desc": "24×7 toll-free support for Chief Minister's Comprehensive Health Insurance Scheme in Tamil Nadu.",
        "availability": "24×7 Toll-Free",
        "accent": "green",
    },
]

OFFICIAL_PORTALS: List[Dict[str, str]] = [
    {
        "name": "Ayushman Bharat PM-JAY Official Portal",
        "url": "https://pmjay.gov.in",
        "category": "Central Scheme",
        "description": "Official scheme guidelines, hospital network, and updates from the National Health Authority.",
    },
    {
        "name": "PM-JAY Beneficiary Verification Portal",
        "url": "https://beneficiary.nha.gov.in",
        "category": "Eligibility Check",
        "description": "Check official family eligibility, complete e-KYC, and download your Ayushman Card.",
    },
    {
        "name": "ABHA Health ID Portal (ABDM)",
        "url": "https://abha.abdm.gov.in",
        "category": "Digital Health",
        "description": "Create your voluntary 14-digit Ayushman Bharat Health Account and manage digital records.",
    },
    {
        "name": "Ayushman Bharat Digital Mission (ABDM)",
        "url": "https://abdm.gov.in",
        "category": "Digital Health",
        "description": "Official mission portal, FAQs, privacy policies, and citizen support (abdm@nha.gov.in).",
    },
    {
        "name": "PM Bhartiya Janaushadhi Pariyojana",
        "url": "https://janaushadhi.gov.in",
        "category": "Affordable Medicines",
        "description": "Official directory of Janaushadhi Kendras and affordable quality generic medicines.",
    },
    {
        "name": "myScheme — National Scheme Discovery",
        "url": "https://www.myscheme.gov.in",
        "category": "National Directory",
        "description": "Government of India portal covering central and state welfare schemes including health.",
    },
    {
        "name": "Maharashtra MJPJAY",
        "url": "https://www.mjpjay.gov.in",
        "category": "State Portal",
        "description": "Official portal for Mahatma Jyotirao Phule Jan Arogya Yojana in Maharashtra.",
    },
    {
        "name": "Tamil Nadu CMCHIS",
        "url": "https://www.cmchistn.com",
        "category": "State Portal",
        "description": "Official portal for Chief Minister's Comprehensive Health Insurance Scheme, Tamil Nadu.",
    },
    {
        "name": "West Bengal Swasthya Sathi",
        "url": "https://www.swasthyasathi.gov.in",
        "category": "State Portal",
        "description": "Official Swasthya Sathi portal for West Bengal residents and empanelled hospitals.",
    },
    {
        "name": "Kerala State Health Agency (KASP)",
        "url": "https://sha.kerala.gov.in",
        "category": "State Portal",
        "description": "Official portal for Karunya Arogya Suraksha Padhathi (KASP) in Kerala.",
    },
    {
        "name": "Telangana Rajiv Aarogyasri",
        "url": "https://www.rajivaarogyasri.telangana.gov.in",
        "category": "State Portal",
        "description": "Official Rajiv Aarogyasri Health Care Trust portal, Telangana.",
    },
    {
        "name": "Rajasthan SSO / MAA Yojana",
        "url": "https://sso.rajasthan.gov.in",
        "category": "State Portal",
        "description": "Official Rajasthan Single Sign-On portal for Mukhyamantri Ayushman Arogya Yojana.",
    },
    {
        "name": "Karnataka SAST (AB-ArK)",
        "url": "https://sast.karnataka.gov.in",
        "category": "State Portal",
        "description": "Suvarna Arogya Suraksha Trust portal for Ayushman Bharat – Arogya Karnataka.",
    },
]

BRAND_LOGO_SVG = (
    '<svg width="42" height="42" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" '
    'style="flex-shrink:0;" aria-label="Health Scheme Navigator Logo">'
    '<defs><linearGradient id="hsGrad" x1="0" y1="0" x2="48" y2="48" gradientUnits="userSpaceOnUse">'
    '<stop stop-color="#0B5CAD"/><stop offset="1" stop-color="#1E9E6B"/></linearGradient></defs>'
    '<rect width="48" height="48" rx="12" fill="url(#hsGrad)"/>'
    '<path d="M24 8L37 13.5V22.8C37 31.1 31.4 37.9 24 40.5C16.6 37.9 11 31.1 11 22.8V13.5L24 8Z" '
    'fill="white" fill-opacity="0.18" stroke="white" stroke-width="2" stroke-linejoin="round"/>'
    '<rect x="21.2" y="16" width="5.6" height="15" rx="1.8" fill="white"/>'
    '<rect x="16.5" y="20.7" width="15" height="5.6" rx="1.8" fill="white"/></svg>'
)


def safe_html(value: Any) -> str:
    """Escape text for safe insertion into HTML templates."""
    return html.escape(str(value if value is not None else ""))


def format_inr(amount: float | int) -> str:
    """Format an integer amount in Indian Rupee numbering (e.g., ₹5,00,000)."""
    try:
        num = int(round(float(amount)))
    except (TypeError, ValueError):
        return "₹0"
    negative = num < 0
    s = str(abs(num))
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        chunks = []
        while len(rest) > 2:
            chunks.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            chunks.append(rest)
        chunks.reverse()
        formatted = ",".join(chunks) + "," + last3
    else:
        formatted = s
    return f"-₹{formatted}" if negative else f"₹{formatted}"


def validate_profile(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate user profile inputs and return friendly error messages."""
    errors: List[str] = []
    name = str(data.get("name", "")).strip()
    if len(name) < 2:
        errors.append("Please enter your full name (at least 2 characters).")
    elif len(name) > 80:
        errors.append("Name should be 80 characters or fewer.")

    try:
        age = int(data.get("age", -1))
        if age < 0 or age > 120:
            errors.append("Age must be between 0 and 120 years.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid age.")

    try:
        income = float(data.get("annual_income", -1))
        if income < 0 or income > 100_000_000:
            errors.append("Annual family income must be between ₹0 and ₹10,00,00,000.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid annual family income.")

    try:
        family_size = int(data.get("family_size", 0))
        if family_size < 1 or family_size > 25:
            errors.append("Family size must be between 1 and 25 members.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid family size.")

    if data.get("state") not in INDIAN_STATES:
        errors.append("Please select a valid Indian State or Union Territory.")

    return (len(errors) == 0, errors)


def validate_contact_form(name: str, email: str, topic: str, message: str) -> Tuple[bool, List[str]]:
    """Validate Contact Us form submissions."""
    errors: List[str] = []
    if len(name.strip()) < 2:
        errors.append("Please enter your name (at least 2 characters).")
    email_clean = email.strip()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email_clean):
        errors.append("Please enter a valid email address (for example, name@example.com).")
    if not topic.strip():
        errors.append("Please choose a query topic.")
    if len(message.strip()) < 10:
        errors.append("Please describe your question in at least 10 characters.")
    return (len(errors) == 0, errors)


def generate_checklist_text(scheme_name: str, items: List[Dict[str, Any]], user_name: str = "") -> str:
    """Build a downloadable plain-text document checklist."""
    lines = [
        "==============================================================",
        APP_NAME,
        f"Personalized Document Checklist: {scheme_name}",
        "==============================================================",
    ]
    if user_name:
        lines.append(f"Prepared for: {user_name}")
    done_count = sum(1 for item in items if item.get("is_checked"))
    lines.append(f"Progress: {done_count} of {len(items)} items ready")
    lines.append("")
    for idx, item in enumerate(items, start=1):
        box = "[x]" if item.get("is_checked") else "[ ]"
        req = "Required" if item.get("is_mandatory") else "Optional / Conditional"
        lines.append(f"{idx}. {box} {item['document_name']} ({req})")
        if item.get("description"):
            lines.append(f"   Tip: {item['description']}")
    lines.extend(
        [
            "",
            "Disclaimer: Always verify final document requirements on the official scheme portal",
            "before visiting a hospital helpdesk (Ayushman Mitra / Arogya Mitra) or service center.",
        ]
    )
    return "\n".join(lines)


def generate_checklist_csv(scheme_name: str, items: List[Dict[str, Any]]) -> str:
    """Build a downloadable CSV checklist."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Scheme", "Document", "Type", "Status", "Guidance"])
    for item in items:
        writer.writerow(
            [
                scheme_name,
                item.get("document_name", ""),
                "Required" if item.get("is_mandatory") else "Optional / Conditional",
                "Ready" if item.get("is_checked") else "Pending",
                item.get("description", ""),
            ]
        )
    return buffer.getvalue()


def get_custom_css() -> str:
    """Return modern healthcare-themed responsive CSS (blue, white, light green)."""
    return """
    <style>
    :root {
        --hs-navy: #0B3A67;
        --hs-blue: #0D63A5;
        --hs-blue-light: #EAF4FC;
        --hs-green: #168055;
        --hs-green-light: #E7F7EF;
        --hs-green-border: #B7E4CC;
        --hs-white: #FFFFFF;
        --hs-bg: #F4F9FC;
        --hs-border: #D6E4F0;
        --hs-text: #16324F;
        --hs-muted: #526B82;
        --hs-amber-bg: #FFF7E6;
        --hs-amber-border: #F5D08A;
        --hs-amber-text: #8A5300;
        --hs-red-bg: #FEF2F2;
        --hs-red-border: #FECACA;
        --hs-red-text: #991B1B;
    }

    /* Prevent horizontal overflow and give top ribbon breathing room below Streamlit header */
    .stApp {
        background: linear-gradient(180deg, #F0F7FC 0%, #F7FBF9 55%, #FFFFFF 100%);
        color: var(--hs-text);
        overflow-x: hidden;
    }
    .block-container {
        padding-top: 4.5rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1200px !important;
        box-sizing: border-box !important;
    }
    .hs-card, .hs-kpi, .hs-helpline, .hs-gov-ribbon, .hs-hero, .hs-footer {
        box-sizing: border-box !important;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B3A67 0%, #0D558B 65%, #116D6E 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.14);
        overflow-x: hidden;
    }
    section[data-testid="stSidebar"] > div {
        overflow-x: hidden;
    }
    section[data-testid="stSidebar"] * {
        color: #F4FAFF !important;
    }
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {
        gap: 0.35rem;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 10px;
        padding: 0.52rem 0.75rem !important;
        margin-bottom: 0.1rem;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255, 255, 255, 0.18);
        border-color: rgba(183, 228, 204, 0.65);
    }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.18) !important;
    }
    section[data-testid="stSidebar"] .stButton button,
    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {
        background: #1E8E63 !important;
        border: 1px solid #48BB8E !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
    }
    section[data-testid="stSidebar"] .stButton button p,
    section[data-testid="stSidebar"] .stButton button span {
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        background: #146E4B !important;
        border-color: #8FE0BC !important;
    }

    /* Primary / Form Submit / Link Buttons in blue-green healthcare palette */
    .stButton > button[kind="primary"],
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primaryFormSubmit"],
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #0D63A5 0%, #168055 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 0.55rem 1.05rem !important;
        box-shadow: 0 3px 10px rgba(13, 99, 165, 0.22);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button[kind="primary"] p,
    button[data-testid="stBaseButton-primary"] p,
    button[data-testid="stBaseButton-primaryFormSubmit"] p,
    .stFormSubmitButton > button p {
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
    .stFormSubmitButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(13, 99, 165, 0.30);
    }
    .stButton > button[kind="secondary"],
    button[data-testid="stBaseButton-secondary"],
    .stLinkButton > a,
    a[data-testid="stBaseLinkButton-secondary"] {
        background: #FFFFFF !important;
        border: 1px solid #B8D2E8 !important;
        color: #0B3A67 !important;
        font-weight: 500 !important;
        border-radius: 10px !important;
    }
    .stButton > button[kind="secondary"]:hover,
    button[data-testid="stBaseButton-secondary"]:hover,
    .stLinkButton > a:hover,
    a[data-testid="stBaseLinkButton-secondary"]:hover {
        border-color: #0D63A5 !important;
        background: #EAF4FC !important;
    }

    /* Multiselect chips (override default Streamlit coral-red) */
    span[data-baseweb="tag"] {
        background-color: #E7F7EF !important;
        border: 1px solid #B7E4CC !important;
        color: #0B3A67 !important;
        border-radius: 8px !important;
    }
    span[data-baseweb="tag"] span {
        color: #0B3A67 !important;
    }
    /* Sidebar brand block */
    .hs-sb-brand {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        padding: 0.2rem 0 0.6rem 0;
    }
    .hs-sb-brand-title {
        font-weight: 800;
        font-size: 0.98rem;
        line-height: 1.2;
        color: #FFFFFF;
    }
    .hs-sb-brand-sub {
        font-size: 0.74rem;
        color: rgba(255, 255, 255, 0.85);
    }

    /* Official top ribbon */
    .hs-gov-ribbon {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        background: #FFFFFF;
        border: 1px solid var(--hs-border);
        border-top: 3px solid var(--hs-green);
        border-radius: 12px;
        padding: 0.55rem 1rem;
        margin-bottom: 1rem;
        font-size: 0.85rem;
        color: var(--hs-muted);
    }
    .hs-gov-ribbon strong {
        color: var(--hs-navy);
    }
    .hs-ribbon-pill {
        background: var(--hs-green-light);
        color: var(--hs-green);
        border: 1px solid var(--hs-green-border);
        border-radius: 999px;
        padding: 0.15rem 0.65rem;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* Brand Header */
    .hs-brand-bar {
        display: flex;
        align-items: center;
        gap: 0.85rem;
        margin-bottom: 0.9rem;
    }
    .hs-brand-title {
        font-size: 1.32rem;
        font-weight: 800;
        color: var(--hs-navy);
        line-height: 1.2;
        margin: 0;
    }
    .hs-brand-sub {
        font-size: 0.88rem;
        color: var(--hs-muted);
        margin: 0.12rem 0 0 0;
    }

    /* Hero Banner */
    .hs-hero {
        background: linear-gradient(125deg, #0B3A67 0%, #0D63A5 58%, #168055 100%);
        color: #FFFFFF;
        border-radius: 18px;
        padding: 2rem 2.2rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 28px rgba(11, 58, 103, 0.16);
        position: relative;
        overflow: hidden;
    }
    .hs-hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.30);
        color: #E7F7EF;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        margin-bottom: 0.8rem;
    }
    .hs-hero h1 {
        color: #FFFFFF !important;
        font-size: 2.05rem !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
        margin: 0 0 0.6rem 0 !important;
        padding: 0 !important;
    }
    .hs-hero p {
        color: rgba(255, 255, 255, 0.92);
        font-size: 1.03rem;
        line-height: 1.55;
        max-width: 720px;
        margin: 0;
    }

    /* KPI / Stat cards */
    .hs-kpi {
        background: #FFFFFF;
        border: 1px solid var(--hs-border);
        border-left: 4px solid var(--hs-blue);
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: 0 2px 10px rgba(11, 58, 103, 0.05);
        height: 100%;
    }
    .hs-kpi.green {
        border-left-color: var(--hs-green);
    }
    .hs-kpi-label {
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--hs-muted);
        margin-bottom: 0.25rem;
    }
    .hs-kpi-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--hs-navy);
        line-height: 1.2;
    }
    .hs-kpi-sub {
        font-size: 0.82rem;
        color: var(--hs-muted);
        margin-top: 0.2rem;
    }

    /* Content cards */
    .hs-card {
        background: #FFFFFF;
        border: 1px solid var(--hs-border);
        border-radius: 14px;
        padding: 1.2rem 1.25rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 10px rgba(11, 58, 103, 0.045);
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .hs-card:hover {
        border-color: #9AC3E4;
        box-shadow: 0 6px 18px rgba(11, 58, 103, 0.08);
    }
    .hs-card-green {
        background: linear-gradient(180deg, #F3FBF7 0%, #FFFFFF 100%);
        border: 1px solid var(--hs-green-border);
    }
    .hs-card-blue {
        background: linear-gradient(180deg, #F0F7FD 0%, #FFFFFF 100%);
        border: 1px solid #C2DCF2;
    }
    .hs-card-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: var(--hs-navy);
        margin: 0.25rem 0 0.35rem 0;
    }
    .hs-card-text {
        font-size: 0.92rem;
        color: var(--hs-muted);
        line-height: 1.5;
        margin: 0;
    }

    /* Badges */
    .hs-badge {
        display: inline-block;
        padding: 0.2rem 0.62rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.25rem;
    }
    .hs-badge-blue {
        background: var(--hs-blue-light);
        color: var(--hs-blue);
        border: 1px solid #BBD9F2;
    }
    .hs-badge-green {
        background: var(--hs-green-light);
        color: var(--hs-green);
        border: 1px solid var(--hs-green-border);
    }
    .hs-badge-amber {
        background: var(--hs-amber-bg);
        color: var(--hs-amber-text);
        border: 1px solid var(--hs-amber-border);
    }
    .hs-badge-red {
        background: var(--hs-red-bg);
        color: var(--hs-red-text);
        border: 1px solid var(--hs-red-border);
    }
    .hs-badge-slate {
        background: #F1F5F9;
        color: #475569;
        border: 1px solid #CBD5E1;
    }

    /* Disclaimers / Alerts */
    .hs-notice {
        background: var(--hs-amber-bg);
        border: 1px solid var(--hs-amber-border);
        border-left: 4px solid #D97706;
        border-radius: 12px;
        padding: 0.85rem 1.05rem;
        color: var(--hs-amber-text);
        font-size: 0.9rem;
        margin: 0.75rem 0 1rem 0;
        line-height: 1.45;
    }
    .hs-notice-green {
        background: var(--hs-green-light);
        border: 1px solid var(--hs-green-border);
        border-left: 4px solid var(--hs-green);
        color: #115E3F;
    }
    .hs-notice-blue {
        background: var(--hs-blue-light);
        border: 1px solid #BBD9F2;
        border-left: 4px solid var(--hs-blue);
        color: var(--hs-navy);
    }
    .hs-notice-red {
        background: var(--hs-red-bg);
        border: 1px solid var(--hs-red-border);
        border-left: 4px solid #DC2626;
        color: var(--hs-red-text);
    }

    /* Section Header */
    .hs-section-head {
        margin: 1.35rem 0 0.75rem 0;
        padding-bottom: 0.45rem;
        border-bottom: 2px solid #E3EEF7;
    }
    .hs-section-head h2 {
        color: var(--hs-navy) !important;
        font-size: 1.35rem !important;
        font-weight: 800 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    .hs-section-head p {
        color: var(--hs-muted);
        font-size: 0.9rem;
        margin: 0.18rem 0 0 0;
    }

    /* Emergency cards */
    .hs-helpline {
        background: #FFFFFF;
        border: 1px solid var(--hs-border);
        border-top: 4px solid var(--hs-blue);
        border-radius: 14px;
        padding: 1rem 1.1rem;
        height: 100%;
    }
    .hs-helpline.danger { border-top-color: #DC2626; }
    .hs-helpline.green { border-top-color: var(--hs-green); }
    .hs-helpline-num {
        font-size: 1.55rem;
        font-weight: 800;
        color: var(--hs-navy);
        margin: 0.1rem 0;
    }
    .hs-helpline.danger .hs-helpline-num { color: #B91C1C; }
    .hs-helpline.green .hs-helpline-num { color: var(--hs-green); }

    /* History timeline */
    .hs-timeline-item {
        border-left: 3px solid var(--hs-blue);
        padding: 0.35rem 0 0.55rem 0.95rem;
        margin-left: 0.4rem;
        position: relative;
    }
    .hs-timeline-meta {
        font-size: 0.79rem;
        color: var(--hs-muted);
    }
    .hs-timeline-body {
        font-size: 0.91rem;
        color: var(--hs-text);
        font-weight: 500;
    }

    /* Footer */
    .hs-footer {
        margin-top: 2.2rem;
        padding: 1.1rem 1.25rem;
        background: #FFFFFF;
        border: 1px solid var(--hs-border);
        border-top: 3px solid var(--hs-blue);
        border-radius: 14px;
        font-size: 0.84rem;
        color: var(--hs-muted);
        text-align: center;
    }
    .hs-footer strong { color: var(--hs-navy); }

    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .hs-hero { padding: 1.35rem 1.2rem; }
        .hs-hero h1 { font-size: 1.5rem !important; }
        .hs-kpi-value { font-size: 1.35rem; }
        .hs-brand-title { font-size: 1.08rem; }
    }
    </style>
    """
