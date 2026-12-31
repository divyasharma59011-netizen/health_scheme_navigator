"""SQLite database layer with verified Indian government health scheme data."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

DB_PATH = Path(__file__).resolve().parent / "health_navigator.db"

VERIFIED_SCHEMES: List[Dict[str, Any]] = [
    {
        "code": "pmjay",
        "name": "Ayushman Bharat Pradhan Mantri Jan Arogya Yojana (AB-PM-JAY)",
        "short_name": "Ayushman Bharat PM-JAY",
        "category": "Health Insurance",
        "level": "Central",
        "state_scope": "All India",
        "coverage_amount": "Up to ₹5,00,000 / family / year",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "India's flagship cashless hospitalization scheme for eligible low-income families and all senior citizens aged 70+.",
        "description": (
            "Ayushman Bharat PM-JAY provides cashless and paperless secondary and tertiary care "
            "hospitalization across empanelled public and private hospitals nationwide. It also includes "
            "a universal expansion for all senior citizens aged 70 years and above (Ayushman Vay Vandana Card), "
            "regardless of income."
        ),
        "benefits": [
            "Cashless coverage up to ₹5 lakh per family per year for secondary and tertiary hospitalization.",
            "No cap on family size, age, or gender for eligible households.",
            "Covers pre-hospitalization, diagnostics, medicines, physician fees, ICU charges, surgeries, and post-hospitalization follow-up.",
            "Nationwide portability across empanelled public and private hospitals.",
            "Senior citizens aged 70+ qualify universally irrespective of income; if their family is already covered, they receive an additional top-up cover of up to ₹5 lakh exclusively for 70+ members.",
        ],
        "eligibility": [
            "Vulnerable rural and urban families listed in the SECC 2011 database under deprivation/occupational criteria.",
            "Families mapped from legacy RSBY enrollment where applicable.",
            "All Indian senior citizens aged 70 years and above (via Ayushman Vay Vandana Card), irrespective of income or socio-economic status.",
            "Note: State-specific expanded eligibility may also apply through converged state schemes.",
        ],
        "documents": [
            {"name": "Aadhaar Card", "desc": "Primary identity proof for e-KYC and OTP verification.", "mandatory": True},
            {"name": "Ration Card / Family ID", "desc": "Helps verify household members in the beneficiary portal.", "mandatory": True},
            {"name": "Active Mobile Number", "desc": "Linked to Aadhaar for OTP verification and card download.", "mandatory": True},
            {"name": "Age Proof (for 70+ Vay Vandana)", "desc": "Aadhaar showing date of birth confirming age 70 years or above.", "mandatory": False},
            {"name": "Legacy RSBY Card (if held)", "desc": "Useful when checking migrated beneficiary status.", "mandatory": False},
        ],
        "application_steps": [
            "Visit beneficiary.nha.gov.in or open the official Ayushman App (Google Play Store).",
            "Log in with your mobile number and select your State, Scheme, and search parameter (Aadhaar, Ration Card, or Name).",
            "If your family name appears, complete Aadhaar e-KYC verification.",
            "Senior citizens aged 70+ should register specifically for the Ayushman Vay Vandana Card.",
            "Alternatively, visit an Ayushman Mitra helpdesk at any empanelled hospital or a Common Service Centre (CSC).",
            "Download your verified Ayushman Card for cashless treatment.",
        ],
        "official_url": "https://pmjay.gov.in",
        "portal_label": "beneficiary.nha.gov.in",
        "helpline": "14555 / 1800-111-565 (24×7 Toll-Free)",
        "tags": ["hospitalization", "surgery", "cashless", "senior citizen", "70+", "vay vandana", "bpl", "secc", "family"],
        "is_popular": 1,
    },
    {
        "code": "abha",
        "name": "ABHA Health ID (Ayushman Bharat Health Account)",
        "short_name": "ABHA Health ID",
        "category": "Digital Health",
        "level": "Central",
        "state_scope": "All India",
        "coverage_amount": "Free Digital Health Account",
        "max_coverage_num": 0,
        "status_badge": "Active",
        "summary": "A voluntary 14-digit digital health ID to store and securely share your medical records across India.",
        "description": (
            "Created under the Ayushman Bharat Digital Mission (ABDM), ABHA gives citizens a unique, "
            "standardized 14-digit health identification number. It lets you link prescriptions, lab reports, "
            "and hospital records digitally and share them with verified doctors only with your consent."
        ),
        "benefits": [
            "Unique 14-digit health ID accepted across ABDM-participating hospitals and clinics nationwide.",
            "Paperless digital storage for prescriptions, lab reports, discharge summaries, and vaccination records.",
            "Consent-based secure sharing with verified doctors—you can grant or revoke access anytime.",
            "Faster OPD registration at participating hospitals using ABHA QR code scan-and-share.",
            "Helps unify public health programs, insurance policies, and CoWIN records in one account.",
        ],
        "eligibility": [
            "Available to all Indian citizens voluntarily.",
            "No income limit, age restriction, or ration card requirement.",
            "Note: ABHA is a digital health identity, not a health insurance policy.",
        ],
        "documents": [
            {"name": "Aadhaar Card", "desc": "Recommended for instant online e-KYC creation.", "mandatory": True},
            {"name": "Aadhaar-linked Mobile Number", "desc": "Needed to receive OTP for quick verification.", "mandatory": True},
            {"name": "Alternative Valid ID (if no Aadhaar)", "desc": "Can enroll via alternative officially valid ID options at an ABDM-empanelled facility.", "mandatory": False},
        ],
        "application_steps": [
            "Visit the official ABHA portal at abha.abdm.gov.in or install the official ABHA App.",
            "Choose 'Create ABHA Number' using your Aadhaar Card (or alternative assisted flow).",
            "Enter your Aadhaar number and verify via the OTP sent to your linked mobile number.",
            "Choose a memorable ABHA Address (username@abdm) and confirm your profile details.",
            "Download your ABHA Card and start linking digital medical records.",
        ],
        "official_url": "https://abha.abdm.gov.in",
        "portal_label": "abha.abdm.gov.in",
        "helpline": "1800-11-4477 / 14477",
        "tags": ["abha", "abdm", "digital", "health id", "records", "prescriptions", "qr", "free"],
        "is_popular": 1,
    },
    {
        "code": "rsby",
        "name": "Rashtriya Swasthya Bima Yojana (RSBY) — Subsumed into PM-JAY",
        "short_name": "RSBY (Merged into PM-JAY)",
        "category": "Legacy / Migrated",
        "level": "Central",
        "state_scope": "All India",
        "coverage_amount": "Legacy ₹30,000 → Upgraded to ₹5,00,000 (PM-JAY)",
        "max_coverage_num": 500000,
        "status_badge": "Subsumed into PM-JAY",
        "summary": "Discontinued standalone scheme officially merged into Ayushman Bharat PM-JAY with much higher coverage.",
        "description": (
            "Rashtriya Swasthya Bima Yojana (RSBY) was the foundational public health insurance scheme "
            "offering up to ₹30,000 per year (typically capped at 5 family members). It has been officially "
            "discontinued and fully subsumed into Ayushman Bharat PM-JAY. Old RSBY smart cards are no longer "
            "active for fresh claims—eligible families were mapped into PM-JAY for ₹5 lakh annual coverage."
        ),
        "benefits": [
            "Historical context: RSBY previously covered up to ₹30,000/year for up to 5 members.",
            "Current migrated benefit under PM-JAY: Up to ₹5,00,000 per family per year.",
            "No family size cap or age cap under PM-JAY.",
            "Nationwide cashless portability across empanelled hospitals under PM-JAY.",
        ],
        "eligibility": [
            "Fresh RSBY enrollments are closed because the scheme is subsumed into PM-JAY.",
            "Families who previously held active RSBY cards should verify their mapped eligibility under PM-JAY.",
            "Current eligibility follows SECC 2011 criteria, state extensions, or the 70+ senior citizen rule under PM-JAY.",
        ],
        "documents": [
            {"name": "Old RSBY Smart Card / URN (if available)", "desc": "Helps locate your legacy family record when checking PM-JAY.", "mandatory": False},
            {"name": "Aadhaar Card", "desc": "Required to verify identity and issue a new Ayushman Card.", "mandatory": True},
            {"name": "Ration Card", "desc": "Used to look up household members in beneficiary.nha.gov.in.", "mandatory": True},
            {"name": "Active Mobile Number", "desc": "For OTP login on the PM-JAY beneficiary portal.", "mandatory": True},
        ],
        "application_steps": [
            "Do not rely on an old RSBY smart card for new hospital claims.",
            "Visit beneficiary.nha.gov.in or use the Ayushman App.",
            "Search using your Ration Card number, name, or legacy RSBY/SECC details.",
            "If eligible under PM-JAY, complete Aadhaar e-KYC to generate your Ayushman Card.",
            "For help with legacy migration, visit an Ayushman Mitra desk or call 14555.",
        ],
        "official_url": "https://pmjay.gov.in",
        "portal_label": "pmjay.gov.in",
        "helpline": "14555 (PM-JAY Helpline)",
        "tags": ["rsby", "legacy", "merged", "subsumed", "pmjay", "smart card", "bpl"],
        "is_popular": 0,
    },
    {
        "code": "jsy",
        "name": "Janani Suraksha Yojana (JSY)",
        "short_name": "Janani Suraksha Yojana",
        "category": "Maternity Care",
        "level": "Central",
        "state_scope": "All India",
        "coverage_amount": "Cash Assistance (₹1,000–₹1,400+ in LPS model)",
        "max_coverage_num": 1400,
        "status_badge": "Active",
        "summary": "Safe motherhood cash-transfer scheme under NHM promoting institutional deliveries for pregnant women.",
        "description": (
            "Janani Suraksha Yojana (JSY) is a 100% centrally sponsored conditional cash transfer scheme "
            "under the National Health Mission (NHM). It aims to reduce maternal and neonatal mortality by "
            "encouraging institutional deliveries in government or accredited private health facilities."
        ),
        "benefits": [
            "Direct cash assistance to eligible mothers delivering at a government or accredited private facility (e.g., ₹1,400 rural and ₹1,000 urban in Low Performing States).",
            "Incentives for ASHA workers who support antenatal care and institutional delivery.",
            "Small cash assistance component for eligible BPL women in home delivery cases.",
            "Works alongside JSSK (Janani Shishu Suraksha Karyakram) providing free delivery, drugs, diagnostics, and diet at public facilities.",
        ],
        "eligibility": [
            "Low Performing States (LPS): All pregnant women delivering in a government or accredited private health facility.",
            "High Performing States (HPS): Pregnant women from BPL or SC/ST families delivering in a government or accredited facility.",
            "Final payout amounts vary by state category and rural/urban area.",
        ],
        "documents": [
            {"name": "MCH (Mother & Child Protection) Card", "desc": "Issued when registering pregnancy with ANM / ASHA / health center.", "mandatory": True},
            {"name": "Aadhaar Card / Valid Photo ID", "desc": "Identity proof of the expectant mother.", "mandatory": True},
            {"name": "Bank Account Passbook (Aadhaar-seeded)", "desc": "Required for direct benefit transfer (DBT) of cash assistance.", "mandatory": True},
            {"name": "BPL / Ration Card or SC/ST Certificate", "desc": "Required in High Performing States (HPS).", "mandatory": False},
        ],
        "application_steps": [
            "Register the pregnancy early at the nearest Primary Health Centre (PHC), Sub-Centre, Anganwadi, or with your local ASHA worker.",
            "Obtain your Mother & Child Protection (MCP/MCH) card and attend antenatal checkups.",
            "Submit Aadhaar, bank account details, and applicable BPL/SC/ST proof to the ANM/facility.",
            "Complete delivery at a government or accredited private health facility.",
            "Cash assistance is transferred directly to the mother's bank account as per NHM guidelines.",
        ],
        "official_url": "https://www.myscheme.gov.in",
        "portal_label": "myscheme.gov.in",
        "helpline": "104 (State Health Helpline) / Local ASHA Worker",
        "tags": ["maternity", "pregnancy", "mother", "newborn", "delivery", "women", "jsy", "asha", "cash"],
        "is_popular": 1,
    },
    {
        "code": "pmbjp",
        "name": "Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)",
        "short_name": "Janaushadhi (PMBJP)",
        "category": "Affordable Medicines",
        "level": "Central",
        "state_scope": "All India",
        "coverage_amount": "50%–90% Lower Medicine Prices",
        "max_coverage_num": 0,
        "status_badge": "Active",
        "summary": "Quality generic medicines at 50% to 90% lower prices through dedicated Janaushadhi Kendras across India.",
        "description": (
            "Launched by the Department of Pharmaceuticals, Government of India, PMBJP makes quality "
            "generic medicines affordable for every citizen through dedicated outlets called "
            "Pradhan Mantri Bhartiya Janaushadhi Kendras (PMBJK)."
        ),
        "benefits": [
            "Quality generic medicines typically priced 50% to 90% lower than branded alternatives.",
            "Wide range covering chronic illnesses (diabetes, heart, blood pressure), surgical items, and everyday essentials.",
            "Open to all citizens without income limit or enrollment card.",
            "Available through thousands of Kendras across districts and government hospital premises.",
        ],
        "eligibility": [
            "Purchasing medicines: Open to ALL citizens of India—no income card, registration, or eligibility test required.",
            "Opening a Janaushadhi Kendra (separate application): Pharmacists (D.Pharm/B.Pharm), NGOs, trusts, or entrepreneurs employing registered pharmacists.",
        ],
        "documents": [
            {"name": "Doctor's Prescription", "desc": "Recommended/required for prescription-only medicines.", "mandatory": True},
            {"name": "No Income / Ration Card Needed", "desc": "Any citizen can buy medicines directly at subsidized rates.", "mandatory": False},
        ],
        "application_steps": [
            "Visit janaushadhi.gov.in to find the nearest Pradhan Mantri Bhartiya Janaushadhi Kendra.",
            "Search for generic salt equivalents of your prescribed medicines.",
            "Bring your doctor's prescription to the Kendra to purchase quality generic medicines directly.",
            "Keep your bills and link prescriptions to your ABHA Health ID if you track them digitally.",
        ],
        "official_url": "https://janaushadhi.gov.in",
        "portal_label": "janaushadhi.gov.in",
        "helpline": "See official portal janaushadhi.gov.in",
        "tags": ["medicines", "generic", "pharmacy", "chronic", "diabetes", "bp", "affordable", "kendra", "all"],
        "is_popular": 1,
    },
    {
        "code": "mh_mjpjay",
        "name": "Mahatma Jyotirao Phule Jan Arogya Yojana (MJPJAY) — Maharashtra",
        "short_name": "Maharashtra MJPJAY",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Maharashtra",
        "coverage_amount": "Up to ₹5,00,000 / family / year",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "Cashless family floater health coverage up to ₹5 lakh/year integrated with PM-JAY for Maharashtra residents.",
        "description": (
            "Integrated with Ayushman Bharat PM-JAY, MJPJAY is the flagship cashless health assurance "
            "scheme of the Government of Maharashtra covering secondary and tertiary care hospitalizations "
            "and surgeries across empanelled hospitals."
        ),
        "benefits": [
            "Up to ₹5 lakh per family per year on a family floater basis.",
            "Covers thousands of specialized medical and surgical procedures.",
            "Pre-existing diseases covered from day one.",
            "Cashless treatment processed at the hospital via an on-site Arogya Mitra helpdesk.",
        ],
        "eligibility": [
            "Families residing in Maharashtra.",
            "Expanded universal access covers holders of Yellow, Orange, Antyodaya Anna Yojana (AAY), Annapurna, and White ration cards, plus PM-JAY SECC verified families.",
        ],
        "documents": [
            {"name": "Maharashtra Ration Card", "desc": "Yellow, Orange, AAY, Annapurna, or White Ration Card.", "mandatory": True},
            {"name": "Valid Photo ID Proof", "desc": "Aadhaar Card (or PAN, Voter ID, Driving License, or Bank Passbook with photo).", "mandatory": True},
            {"name": "MJPJAY / Ayushman Card (if issued)", "desc": "Speeds up verification at the Arogya Mitra counter.", "mandatory": False},
        ],
        "application_steps": [
            "Check empanelled hospitals and scheme guidelines at www.mjpjay.gov.in.",
            "Carry your Ration Card and Aadhaar / valid photo ID when visiting an empanelled hospital.",
            "Meet the Arogya Mitra helpdesk inside the hospital for eligibility verification.",
            "Once approved, receive cashless treatment as per the approved package.",
        ],
        "official_url": "https://www.mjpjay.gov.in",
        "portal_label": "mjpjay.gov.in",
        "helpline": "155388 / 1800-233-2200 (Toll-Free)",
        "tags": ["maharashtra", "mjpjay", "jeevandayee", "cashless", "state", "surgery", "hospitalization", "ration card"],
        "is_popular": 1,
    },
    {
        "code": "tn_cmchis",
        "name": "Chief Minister's Comprehensive Health Insurance Scheme (CMCHIS) — Tamil Nadu",
        "short_name": "Tamil Nadu CMCHIS",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Tamil Nadu",
        "coverage_amount": "Up to ₹5,00,000 / family / year",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "Cashless medical and surgical coverage up to ₹5 lakh/year for eligible Tamil Nadu families.",
        "description": (
            "Tamil Nadu's flagship CMCHIS scheme offers quality cashless healthcare through empanelled "
            "government and private hospitals for permanent residents meeting the state income ceiling."
        ),
        "benefits": [
            "Standard coverage up to ₹5 lakh per family per year on a floater basis.",
            "Covers hospitalization, surgeries, diagnostics, follow-up care, and specified critical illnesses (1,000+ procedures).",
            "Family floater includes head of family, spouse, dependent children, and dependent parents on the ration card.",
        ],
        "eligibility": [
            "Permanent resident of Tamil Nadu.",
            "Annual family income within the revised ceiling of ₹2,50,000 (historically ₹1,20,000—confirm current threshold at district kiosk/portal).",
            "Family members must be listed together on the Tamil Nadu Family Ration Card.",
        ],
        "documents": [
            {"name": "Tamil Nadu Family Ration Card", "desc": "Mandatory to prove family composition and state residency.", "mandatory": True},
            {"name": "Income Certificate", "desc": "Issued by the VAO / competent revenue authority confirming annual income limit.", "mandatory": True},
            {"name": "Aadhaar Card (All Family Members)", "desc": "Identity and address proof for enrolling members.", "mandatory": True},
            {"name": "Self-Declaration Form", "desc": "Signed by the head of the family.", "mandatory": True},
            {"name": "Passport-size Photographs", "desc": "Carry recent photos and an active mobile number.", "mandatory": False},
        ],
        "application_steps": [
            "Collect your Income Certificate from the Village Administrative Officer (VAO) or revenue portal.",
            "Visit the CMCHIS card-issuing center at your District Collector's Office (District Kiosk) or authorized service center.",
            "Submit Ration Card, Income Certificate, Aadhaar cards, and self-declaration form.",
            "Complete biometric capture to receive your CMCHIS smart card.",
            "Call 1800-425-3993 or visit www.cmchistn.com for hospital lists and queries.",
        ],
        "official_url": "https://www.cmchistn.com",
        "portal_label": "cmchistn.com",
        "helpline": "1800-425-3993 (24×7 Toll-Free)",
        "tags": ["tamil nadu", "cmchis", "tn", "cashless", "state", "surgery", "income certificate", "ration card"],
        "is_popular": 0,
    },
    {
        "code": "wb_ss",
        "name": "Swasthya Sathi — West Bengal",
        "short_name": "WB Swasthya Sathi",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "West Bengal",
        "coverage_amount": "Up to ₹5,00,000 / family / year",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "Basic health cover up to ₹5 lakh/year per family for secondary and tertiary care in West Bengal.",
        "description": (
            "Swasthya Sathi is West Bengal's flagship universal basic health assurance scheme providing "
            "secondary and tertiary cashless treatment up to ₹5 lakh per annum per family."
        ),
        "benefits": [
            "Up to ₹5 lakh per family per year for secondary and tertiary care hospitalization.",
            "Cashless access at empanelled public and private hospitals under the Swasthya Sathi network.",
            "Paperless smart-card based verification for covered family members.",
        ],
        "eligibility": [
            "Residents/families of West Bengal registered under the Swasthya Sathi scheme guidelines.",
            "Confirm current household enrollment and exclusions on swasthyasathi.gov.in.",
        ],
        "documents": [
            {"name": "Aadhaar Card / Valid ID", "desc": "Identity proof of enrolling family members.", "mandatory": True},
            {"name": "Ration Card / Family Proof", "desc": "Helps establish family composition and West Bengal residence.", "mandatory": True},
            {"name": "Active Mobile Number", "desc": "For application SMS updates and card verification.", "mandatory": True},
        ],
        "application_steps": [
            "Check your family enrollment status on swasthyasathi.gov.in.",
            "If not enrolled, submit the official Swasthya Sathi Form B at designated local camps/offices as notified by the state.",
            "Complete family verification and photo/biometric capture to receive the smart card.",
            "Present the smart card at empanelled hospitals for cashless care.",
        ],
        "official_url": "https://www.swasthyasathi.gov.in",
        "portal_label": "swasthyasathi.gov.in",
        "helpline": "See official portal swasthyasathi.gov.in",
        "tags": ["west bengal", "wb", "swasthya sathi", "state", "cashless", "family", "smart card"],
        "is_popular": 0,
    },
    {
        "code": "kl_kasp",
        "name": "Karunya Arogya Suraksha Padhathi (KASP) — Kerala",
        "short_name": "Kerala KASP",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Kerala",
        "coverage_amount": "Up to ₹5,00,000 / family / year",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "Converged AB-PM-JAY and Kerala state health scheme protecting vulnerable families with cashless care.",
        "description": (
            "Managed by State Health Agency (SHA) Kerala, KASP converges Ayushman Bharat PM-JAY with "
            "state health packages to provide financial protection for vulnerable families across Kerala."
        ),
        "benefits": [
            "Up to ₹5 lakh per family per year for eligible secondary and tertiary care packages.",
            "Cashless treatment across empanelled public and private hospitals.",
            "Converged single-window administration under SHA Kerala.",
        ],
        "eligibility": [
            "Vulnerable and eligible families residing in Kerala mapped under PM-JAY / state KASP beneficiary lists.",
            "Confirm inclusion via sha.kerala.gov.in or beneficiary.nha.gov.in.",
        ],
        "documents": [
            {"name": "Aadhaar Card", "desc": "Required for e-KYC verification.", "mandatory": True},
            {"name": "Kerala Ration Card", "desc": "Helps verify family eligibility category.", "mandatory": True},
            {"name": "Active Mobile Number", "desc": "For OTP verification during card activation.", "mandatory": True},
        ],
        "application_steps": [
            "Visit sha.kerala.gov.in or beneficiary.nha.gov.in to verify household eligibility.",
            "Visit an empanelled hospital kiosk or authorized Akshaya / service center if e-KYC is pending.",
            "Complete Aadhaar e-KYC to generate your converged KASP / Ayushman card.",
            "Use the card for cashless treatment at empanelled hospitals.",
        ],
        "official_url": "https://sha.kerala.gov.in",
        "portal_label": "sha.kerala.gov.in",
        "helpline": "See official portal sha.kerala.gov.in",
        "tags": ["kerala", "kasp", "karunya", "sha", "state", "cashless", "pmjay"],
        "is_popular": 0,
    },
    {
        "code": "ts_aarogyasri",
        "name": "Rajiv Aarogyasri Health Scheme — Telangana",
        "short_name": "Telangana Aarogyasri",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Telangana",
        "coverage_amount": "Up to ₹10,00,000 / family / year",
        "max_coverage_num": 1000000,
        "status_badge": "Active",
        "summary": "Enhanced cashless medical and surgical coverage up to ₹10 lakh/year for eligible BPL families in Telangana.",
        "description": (
            "Managed by the Rajiv Aarogyasri Health Care Trust in convergence with the PM-JAY framework, "
            "this scheme provides cashless treatment for serious ailments, specialized therapies, and "
            "high-end procedures to BPL families holding a valid Food Security Card in Telangana."
        ),
        "benefits": [
            "Enhanced annual health coverage up to ₹10 lakh per eligible family.",
            "Cashless medical and surgical care across empanelled network hospitals.",
            "Covers serious ailments, specialized therapies, and high-end procedures.",
        ],
        "eligibility": [
            "BPL families residing in Telangana holding a valid Food Security Card (Ration Card).",
            "Follows Rajiv Aarogyasri Health Care Trust / PM-JAY verification criteria.",
        ],
        "documents": [
            {"name": "Food Security Card (Ration Card)", "desc": "Primary proof of BPL family eligibility in Telangana.", "mandatory": True},
            {"name": "Aadhaar Card", "desc": "Identity verification for family members.", "mandatory": True},
            {"name": "Medical Reports / Referral (if hospitalized)", "desc": "Reviewed by hospital Aarogyamitra.", "mandatory": False},
        ],
        "application_steps": [
            "Visit rajivaarogyasri.telangana.gov.in to check empanelled hospitals and covered procedures.",
            "Carry your valid Food Security Card and Aadhaar card to an empanelled hospital.",
            "Approach the Aarogyamitra helpdesk for pre-authorization and verification.",
            "Receive approved cashless treatment as per scheme guidelines.",
        ],
        "official_url": "https://www.rajivaarogyasri.telangana.gov.in",
        "portal_label": "rajivaarogyasri.telangana.gov.in",
        "helpline": "104 / See official portal",
        "tags": ["telangana", "aarogyasri", "10 lakh", "bpl", "food security card", "state", "surgery", "cashless"],
        "is_popular": 1,
    },
    {
        "code": "rj_maa",
        "name": "Mukhyamantri Ayushman Arogya (MAA) Yojana — Rajasthan",
        "short_name": "Rajasthan MAA Yojana",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Rajasthan",
        "coverage_amount": "Up to ₹25,00,000 / family / year",
        "max_coverage_num": 2500000,
        "status_badge": "Active",
        "summary": "Up to ₹25 lakh cashless hospitalization + ₹10 lakh accident cover; free for eligible groups or ₹850/year for others.",
        "description": (
            "Formerly known as the Chief Minister Chiranjeevi Health Insurance Scheme, Rajasthan's MAA Yojana "
            "provides extensive cashless secondary and tertiary hospitalization coverage across 1,700+ medical "
            "and surgical packages along with accidental insurance cover."
        ),
        "benefits": [
            "Cashless health coverage up to ₹25,00,000 per family per year.",
            "Additional ₹10,00,000 accidental insurance cover for accidental death or permanent disability.",
            "Covers 1,700+ packages including diagnostics, medicines, doctor fees, 5 days pre-hospitalization, and 15 days post-hospitalization.",
            "Free enrollment for NFSA, SECC 2011, small/marginal farmers, contractual workers, and COVID-19 ex-gratia families; other non-govt-employee residents can join at ₹850/year.",
        ],
        "eligibility": [
            "Residents of Rajasthan holding a Jan Aadhaar Card.",
            "Free Category: NFSA families, SECC 2011 families, small & marginal farmers, state contractual workers (Samvida Karmis), and destitute families who received COVID-19 ex-gratia.",
            "Paid Category (₹850/year): Other Rajasthan residents not covered as government employees/pensioners.",
        ],
        "documents": [
            {"name": "Jan Aadhaar Card / Registration Number", "desc": "Mandatory family identity document in Rajasthan.", "mandatory": True},
            {"name": "Aadhaar Card of Family Members", "desc": "Identity verification linked with Jan Aadhaar.", "mandatory": True},
            {"name": "Registered Mobile Number", "desc": "Linked with Aadhaar/Jan Aadhaar for SSO OTP.", "mandatory": True},
            {"name": "Category Proof (if Free Category)", "desc": "NFSA / farmer / contractual worker details where applicable.", "mandatory": False},
        ],
        "application_steps": [
            "Ensure all family members are updated on your Jan Aadhaar Card.",
            "Log in to the Rajasthan SSO Portal (sso.rajasthan.gov.in) or visit a local e-Mitra center.",
            "Select Mukhyamantri Ayushman Arogya Yojana registration and verify your category.",
            "If applying under the Paid Category, pay the nominal ₹850 annual family premium online/at e-Mitra.",
            "Download your active policy bond for cashless hospital treatment.",
        ],
        "official_url": "https://sso.rajasthan.gov.in",
        "portal_label": "sso.rajasthan.gov.in",
        "helpline": "See Rajasthan health portal / e-Mitra",
        "tags": ["rajasthan", "maa", "chiranjeevi", "25 lakh", "accident", "jan aadhaar", "state", "cashless", "850"],
        "is_popular": 1,
    },
    {
        "code": "gj_pmjay_ma",
        "name": "PMJAY-MA (Ayushman Bharat – Mukhyamantri Amrutum) — Gujarat",
        "short_name": "Gujarat PMJAY-MA",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Gujarat",
        "coverage_amount": "Up to ₹10,00,000 / family / year",
        "max_coverage_num": 1000000,
        "status_badge": "Active",
        "summary": "Converged Gujarat MA/MAV and PM-JAY scheme offering doubled ₹10 lakh cashless coverage per family.",
        "description": (
            "Gujarat integrated its Mukhyamantri Amrutum (MA) and MA Vatsalya schemes with Ayushman Bharat PM-JAY "
            "and doubled the annual family coverage limit from ₹5 lakh to ₹10 lakh for cashless secondary and "
            "tertiary hospitalization."
        ),
        "benefits": [
            "Up to ₹10 lakh per family per year for secondary and tertiary hospitalization.",
            "Cashless treatment across a wide network of empanelled public and private hospitals.",
            "Single converged Ayushman / PMJAY-MA card system.",
        ],
        "eligibility": [
            "Gujarat residents covered under BPL lists, SECC 2011, MA/MA Vatsalya low- and middle-income groups, specified state employees, or senior citizens per state notifications.",
            "Verify exact family eligibility on beneficiary.nha.gov.in.",
        ],
        "documents": [
            {"name": "Aadhaar Card", "desc": "Identity proof for e-KYC.", "mandatory": True},
            {"name": "Ration Card", "desc": "Verifies family listing and state residency.", "mandatory": True},
            {"name": "Income Certificate (for MA/MAV category)", "desc": "Required where income-based state eligibility applies.", "mandatory": False},
            {"name": "Active Mobile Number", "desc": "For OTP verification.", "mandatory": True},
        ],
        "application_steps": [
            "Visit beneficiary.nha.gov.in and select Gujarat to check family eligibility.",
            "Complete e-KYC online using Aadhaar OTP or visit a local CSC / empanelled hospital kiosk.",
            "Attach income certificate if applying under state-specific MA/MA Vatsalya category.",
            "Download your converged PMJAY-MA card.",
        ],
        "official_url": "https://beneficiary.nha.gov.in",
        "portal_label": "beneficiary.nha.gov.in",
        "helpline": "14555 (PM-JAY National Helpline)",
        "tags": ["gujarat", "pmjay-ma", "mukhyamantri amrutum", "10 lakh", "state", "cashless", "bpl"],
        "is_popular": 0,
    },
    {
        "code": "ka_abark",
        "name": "Ayushman Bharat – Arogya Karnataka (AB-ArK) — Karnataka",
        "short_name": "Karnataka AB-ArK",
        "category": "State Health Scheme",
        "level": "State",
        "state_scope": "Karnataka",
        "coverage_amount": "Up to ₹5,00,000 / family / year (Eligible BPL)",
        "max_coverage_num": 500000,
        "status_badge": "Active",
        "summary": "Unified Karnataka health scheme integrating Arogya Karnataka with Ayushman Bharat PM-JAY.",
        "description": (
            "Administered by the Suvarna Arogya Suraksha Trust (SAST), AB-ArK integrates Karnataka's state "
            "health program with PM-JAY to provide cashless secondary and tertiary treatment for eligible "
            "BPL families and subsidized tiered packages for other residents."
        ),
        "benefits": [
            "Up to ₹5 lakh per family per year for eligible BPL / AB-PM-JAY beneficiaries on a cashless basis.",
            "Tiered subsidized package treatments for eligible general (APL) residents as per SAST guidelines.",
            "Access across empanelled public and private hospitals in Karnataka.",
        ],
        "eligibility": [
            "Residents of Karnataka holding valid Aadhaar and Ration Card.",
            "Eligible BPL / PM-JAY families get full cashless secondary/tertiary cover up to ₹5 lakh; other resident categories follow co-payment/tiered rules.",
        ],
        "documents": [
            {"name": "Aadhaar Card", "desc": "Mandatory identity proof for card issuance.", "mandatory": True},
            {"name": "Karnataka Ration Card (BPL / APL)", "desc": "Determines your beneficiary tier.", "mandatory": True},
            {"name": "Active Mobile Number", "desc": "For OTP verification and card updates.", "mandatory": True},
        ],
        "application_steps": [
            "Visit sast.karnataka.gov.in or beneficiary.nha.gov.in to check scheme guidelines.",
            "Visit a government hospital, Karnataka One, or Bangalore One / Grama One center with Aadhaar and Ration Card.",
            "Complete e-KYC to generate your AB-ArK card.",
            "Show the card at empanelled hospitals for referral and cashless/subsidized care.",
        ],
        "official_url": "https://sast.karnataka.gov.in",
        "portal_label": "sast.karnataka.gov.in",
        "helpline": "14555 / See sast.karnataka.gov.in",
        "tags": ["karnataka", "ab-ark", "arogya karnataka", "sast", "state", "cashless", "bpl", "apl"],
        "is_popular": 0,
    },
]


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create tables and seed verified schemes and clearly labeled sample demo records."""
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                state TEXT NOT NULL,
                annual_income REAL NOT NULL,
                family_size INTEGER NOT NULL,
                occupation TEXT NOT NULL,
                ration_card_type TEXT NOT NULL,
                existing_insurance TEXT NOT NULL,
                health_requirements_json TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                short_name TEXT NOT NULL,
                category TEXT NOT NULL,
                level TEXT NOT NULL,
                state_scope TEXT NOT NULL,
                coverage_amount TEXT NOT NULL,
                max_coverage_num INTEGER NOT NULL DEFAULT 0,
                status_badge TEXT NOT NULL,
                summary TEXT NOT NULL,
                description TEXT NOT NULL,
                benefits_json TEXT NOT NULL,
                eligibility_json TEXT NOT NULL,
                documents_json TEXT NOT NULL,
                application_steps_json TEXT NOT NULL,
                official_url TEXT NOT NULL,
                portal_label TEXT NOT NULL,
                helpline TEXT NOT NULL,
                tags_json TEXT NOT NULL,
                is_popular INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scheme_code TEXT UNIQUE NOT NULL,
                scheme_name TEXT NOT NULL,
                status TEXT NOT NULL,
                progress_pct INTEGER NOT NULL DEFAULT 15,
                reference_id TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Medium',
                is_demo INTEGER NOT NULL DEFAULT 1,
                pending_task TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                applied_on TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS application_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS document_checklist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scheme_code TEXT NOT NULL,
                document_name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                is_mandatory INTEGER NOT NULL DEFAULT 1,
                is_checked INTEGER NOT NULL DEFAULT 0,
                is_custom INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL,
                UNIQUE(scheme_code, document_name)
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                suggested_schemes_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                topic TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Upsert verified schemes so facts stay fresh without duplicating rows
        for s in VERIFIED_SCHEMES:
            conn.execute(
                """
                INSERT INTO schemes (
                    code, name, short_name, category, level, state_scope,
                    coverage_amount, max_coverage_num, status_badge, summary,
                    description, benefits_json, eligibility_json, documents_json,
                    application_steps_json, official_url, portal_label, helpline,
                    tags_json, is_popular, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    name=excluded.name,
                    short_name=excluded.short_name,
                    category=excluded.category,
                    level=excluded.level,
                    state_scope=excluded.state_scope,
                    coverage_amount=excluded.coverage_amount,
                    max_coverage_num=excluded.max_coverage_num,
                    status_badge=excluded.status_badge,
                    summary=excluded.summary,
                    description=excluded.description,
                    benefits_json=excluded.benefits_json,
                    eligibility_json=excluded.eligibility_json,
                    documents_json=excluded.documents_json,
                    application_steps_json=excluded.application_steps_json,
                    official_url=excluded.official_url,
                    portal_label=excluded.portal_label,
                    helpline=excluded.helpline,
                    tags_json=excluded.tags_json,
                    is_popular=excluded.is_popular,
                    updated_at=excluded.updated_at
                """,
                (
                    s["code"],
                    s["name"],
                    s["short_name"],
                    s["category"],
                    s["level"],
                    s["state_scope"],
                    s["coverage_amount"],
                    s["max_coverage_num"],
                    s["status_badge"],
                    s["summary"],
                    s["description"],
                    json.dumps(s["benefits"]),
                    json.dumps(s["eligibility"]),
                    json.dumps(s["documents"]),
                    json.dumps(s["application_steps"]),
                    s["official_url"],
                    s["portal_label"],
                    s["helpline"],
                    json.dumps(s["tags"]),
                    s["is_popular"],
                    now,
                ),
            )

            # Seed default checklist rows only if not already present (preserves user checks)
            for doc in s["documents"]:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO document_checklist (
                        scheme_code, document_name, description, is_mandatory,
                        is_checked, is_custom, updated_at
                    ) VALUES (?, ?, ?, ?, 0, 0, ?)
                    """,
                    (s["code"], doc["name"], doc["desc"], 1 if doc["mandatory"] else 0, now),
                )

        # Seed realistic clearly labeled SAMPLE / DEMO applications only when table is empty
        app_count = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        if app_count == 0:
            demo_apps = [
                {
                    "code": "pmjay",
                    "name": "Ayushman Bharat PM-JAY",
                    "status": "Under Verification",
                    "progress": 80,
                    "ref": "DEMO-PMJAY-2026-1042",
                    "priority": "High",
                    "pending": "Complete Aadhaar e-KYC confirmation on beneficiary.nha.gov.in (Sample Task).",
                    "notes": "Sample demo entry showing a typical PM-JAY verification step.",
                    "applied_on": "2026-12-18",
                    "history": [
                        ("Draft", "Scheme shortlisted via AI Eligibility Checker (Sample Data).", "2026-12-15 10:15"),
                        ("Documents Ready", "Aadhaar, Ration Card, and Mobile Number marked ready (Sample Data).", "2026-12-17 14:20"),
                        ("Submitted", "Verification initiated on demo tracker (Sample Data).", "2026-12-18 11:05"),
                        ("Under Verification", "Awaiting official government e-KYC approval (Sample Data).", "2026-12-22 16:40"),
                    ],
                },
                {
                    "code": "abha",
                    "name": "ABHA Health ID",
                    "status": "Approved",
                    "progress": 100,
                    "ref": "DEMO-ABHA-2026-8831",
                    "priority": "Medium",
                    "pending": "No pending task — link lab reports and prescriptions anytime (Sample).",
                    "notes": "Sample demo entry illustrating a completed voluntary digital health ID.",
                    "applied_on": "2026-12-08",
                    "history": [
                        ("Draft", "Selected ABHA Health ID for digital medical records (Sample Data).", "2026-12-07 09:30"),
                        ("Submitted", "Completed Aadhaar OTP flow demo (Sample Data).", "2026-12-08 09:42"),
                        ("Approved", "ABHA Health Account active in demo tracker (Sample Data).", "2026-12-08 09:45"),
                    ],
                },
                {
                    "code": "mh_mjpjay",
                    "name": "Maharashtra MJPJAY",
                    "status": "Documents Ready",
                    "progress": 40,
                    "ref": "DEMO-MJPJAY-2026-3190",
                    "priority": "Medium",
                    "pending": "Visit Arogya Mitra desk at empanelled hospital with Ration Card & Photo ID (Sample).",
                    "notes": "Sample demo entry for a state health scheme tracker.",
                    "applied_on": "2026-12-26",
                    "history": [
                        ("Draft", "Added Maharashtra MJPJAY from state schemes list (Sample Data).", "2026-12-24 12:10"),
                        ("Documents Ready", "Ration Card and Photo ID prepared (Sample Data).", "2026-12-26 17:00"),
                    ],
                },
            ]
            for d in demo_apps:
                cur = conn.execute(
                    """
                    INSERT INTO applications (
                        scheme_code, scheme_name, status, progress_pct, reference_id,
                        priority, is_demo, pending_task, notes, applied_on, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?)
                    """,
                    (
                        d["code"],
                        d["name"],
                        d["status"],
                        d["progress"],
                        d["ref"],
                        d["priority"],
                        d["pending"],
                        d["notes"],
                        d["applied_on"],
                        now,
                    ),
                )
                app_id = cur.lastrowid
                for st_label, note, ts in d["history"]:
                    conn.execute(
                        "INSERT INTO application_history (application_id, status, note, created_at) VALUES (?, ?, ?, ?)",
                        (app_id, st_label, note, ts),
                    )
            # Mark ABHA docs as checked to match the sample Approved record
            conn.execute(
                "UPDATE document_checklist SET is_checked = 1 WHERE scheme_code = 'abha' AND is_mandatory = 1"
            )
            conn.execute(
                "UPDATE document_checklist SET is_checked = 1 WHERE scheme_code = 'pmjay' AND document_name IN ('Aadhaar Card', 'Ration Card / Family ID', 'Active Mobile Number')"
            )

        # Seed welcome chat message if empty
        chat_count = conn.execute("SELECT COUNT(*) FROM chat_history").fetchone()[0]
        if chat_count == 0:
            welcome = (
                "Hello! I am your **AI Health Scheme Assistant**. I can help you:\n\n"
                "- Understand **Ayushman Bharat PM-JAY** (including the 70+ senior citizen rule), **ABHA Health ID**, **RSBY migration**, **JSY**, **Janaushadhi**, and **State Health Schemes**.\n"
                "- Estimate which schemes match your **saved profile**.\n"
                "- List **required documents** and walk through **step-by-step official application procedures**.\n"
                "- Share official portals and emergency helplines.\n\n"
                "Ask me a question below or click one of the quick prompts above! *(Note: Guidance is informational and final eligibility depends on official government verification.)*"
            )
            conn.execute(
                "INSERT INTO chat_history (role, content, suggested_schemes_json, created_at) VALUES (?, ?, ?, ?)",
                ("assistant", welcome, json.dumps(["pmjay", "abha"]), now),
            )

        conn.commit()


def _decode_scheme_row(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "code": row["code"],
        "name": row["name"],
        "short_name": row["short_name"],
        "category": row["category"],
        "level": row["level"],
        "state_scope": row["state_scope"],
        "coverage_amount": row["coverage_amount"],
        "max_coverage_num": row["max_coverage_num"],
        "status_badge": row["status_badge"],
        "summary": row["summary"],
        "description": row["description"],
        "benefits": json.loads(row["benefits_json"]),
        "eligibility": json.loads(row["eligibility_json"]),
        "documents": json.loads(row["documents_json"]),
        "application_steps": json.loads(row["application_steps_json"]),
        "official_url": row["official_url"],
        "portal_label": row["portal_label"],
        "helpline": row["helpline"],
        "tags": json.loads(row["tags_json"]),
        "is_popular": bool(row["is_popular"]),
        "updated_at": row["updated_at"],
    }


def get_all_schemes() -> List[Dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM schemes ORDER BY is_popular DESC, level ASC, short_name ASC").fetchall()
    return [_decode_scheme_row(r) for r in rows]


def get_scheme_by_code(code: str) -> Optional[Dict[str, Any]]:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM schemes WHERE code = ?", (code,)).fetchone()
    return _decode_scheme_row(row) if row else None


def get_user_profile() -> Optional[Dict[str, Any]]:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
    if not row:
        return None
    return {
        "name": row["name"],
        "age": row["age"],
        "gender": row["gender"],
        "state": row["state"],
        "annual_income": row["annual_income"],
        "family_size": row["family_size"],
        "occupation": row["occupation"],
        "ration_card_type": row["ration_card_type"],
        "existing_insurance": row["existing_insurance"],
        "health_requirements": json.loads(row["health_requirements_json"]),
        "updated_at": row["updated_at"],
    }


def save_user_profile(profile: Dict[str, Any]) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO user_profile (
                id, name, age, gender, state, annual_income, family_size,
                occupation, ration_card_type, existing_insurance,
                health_requirements_json, updated_at
            ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                age=excluded.age,
                gender=excluded.gender,
                state=excluded.state,
                annual_income=excluded.annual_income,
                family_size=excluded.family_size,
                occupation=excluded.occupation,
                ration_card_type=excluded.ration_card_type,
                existing_insurance=excluded.existing_insurance,
                health_requirements_json=excluded.health_requirements_json,
                updated_at=excluded.updated_at
            """,
            (
                profile["name"].strip(),
                int(profile["age"]),
                profile["gender"],
                profile["state"],
                float(profile["annual_income"]),
                int(profile["family_size"]),
                profile["occupation"],
                profile["ration_card_type"],
                profile["existing_insurance"],
                json.dumps(profile.get("health_requirements", [])),
                now,
            ),
        )
        conn.commit()


def delete_user_profile() -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM user_profile WHERE id = 1")
        conn.commit()


def get_checklist(scheme_code: str) -> List[Dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM document_checklist WHERE scheme_code = ? ORDER BY is_mandatory DESC, is_custom ASC, id ASC",
            (scheme_code,),
        ).fetchall()
    return [dict(r) for r in rows]


def update_checklist_item(item_id: int, is_checked: bool) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute(
            "UPDATE document_checklist SET is_checked = ?, updated_at = ? WHERE id = ?",
            (1 if is_checked else 0, now, int(item_id)),
        )
        conn.commit()


def add_custom_document(scheme_code: str, doc_name: str, description: str = "") -> bool:
    doc_name = doc_name.strip()
    if not doc_name:
        return False
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO document_checklist (
                scheme_code, document_name, description, is_mandatory,
                is_checked, is_custom, updated_at
            ) VALUES (?, ?, ?, 0, 0, 1, ?)
            """,
            (scheme_code, doc_name, description.strip() or "Personal document added by user.", now),
        )
        conn.commit()
        return cur.rowcount > 0


def delete_custom_document(item_id: int) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM document_checklist WHERE id = ? AND is_custom = 1", (int(item_id),))
        conn.commit()


def get_applications() -> List[Dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM applications ORDER BY updated_at DESC, id DESC").fetchall()
    return [dict(r) for r in rows]


def get_application_history(application_id: int) -> List[Dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM application_history WHERE application_id = ? ORDER BY id DESC",
            (int(application_id),),
        ).fetchall()
    return [dict(r) for r in rows]


def add_application(
    scheme_code: str,
    scheme_name: str,
    status: str = "Draft",
    progress_pct: int = 15,
    priority: str = "Medium",
    pending_task: str = "",
    notes: str = "",
    is_demo: bool = True,
) -> tuple[bool, str]:
    now_dt = datetime.now()
    today = now_dt.strftime("%Y-%m-%d")
    now = now_dt.strftime("%Y-%m-%d %H:%M")
    ref_suffix = now_dt.strftime("%m%d%H%M")
    prefix = "DEMO" if is_demo else "TRACK"
    ref_id = f"{prefix}-{scheme_code.upper().replace('_', '')[:6]}-{now_dt.year}-{ref_suffix}"
    if not pending_task:
        pending_task = "Review required documents in the Document Assistant and verify official portal eligibility."

    with _connect() as conn:
        existing = conn.execute("SELECT id FROM applications WHERE scheme_code = ?", (scheme_code,)).fetchone()
        if existing:
            return False, f"{scheme_name} is already in your Application Tracker."
        cur = conn.execute(
            """
            INSERT INTO applications (
                scheme_code, scheme_name, status, progress_pct, reference_id,
                priority, is_demo, pending_task, notes, applied_on, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                scheme_code,
                scheme_name,
                status,
                int(progress_pct),
                ref_id,
                priority,
                1 if is_demo else 0,
                pending_task,
                notes,
                today,
                now,
            ),
        )
        app_id = cur.lastrowid
        conn.execute(
            "INSERT INTO application_history (application_id, status, note, created_at) VALUES (?, ?, ?, ?)",
            (app_id, status, f"Added to Application Tracker (Reference: {ref_id}).", now),
        )
        conn.commit()
    return True, f"Added {scheme_name} to your Application Tracker!"


def update_application(
    application_id: int,
    status: str,
    progress_pct: int,
    priority: str,
    pending_task: str,
    notes: str,
    history_note: str = "",
) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute(
            """
            UPDATE applications
            SET status = ?, progress_pct = ?, priority = ?, pending_task = ?, notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (status, int(progress_pct), priority, pending_task.strip(), notes.strip(), now, int(application_id)),
        )
        log_msg = history_note.strip() or f"Status updated to '{status}' ({int(progress_pct)}% progress)."
        conn.execute(
            "INSERT INTO application_history (application_id, status, note, created_at) VALUES (?, ?, ?, ?)",
            (int(application_id), status, log_msg, now),
        )
        conn.commit()


def delete_application(application_id: int) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM applications WHERE id = ?", (int(application_id),))
        conn.commit()


def get_chat_messages() -> List[Dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM chat_history ORDER BY id ASC").fetchall()
    return [
        {
            "id": r["id"],
            "role": r["role"],
            "content": r["content"],
            "suggested_schemes": json.loads(r["suggested_schemes_json"]),
            "created_at": r["created_at"],
        }
        for r in rows
    ]


def add_chat_message(role: str, content: str, suggested_schemes: Optional[List[str]] = None) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute(
            "INSERT INTO chat_history (role, content, suggested_schemes_json, created_at) VALUES (?, ?, ?, ?)",
            (role, content, json.dumps(suggested_schemes or []), now),
        )
        conn.commit()


def clear_chat_messages() -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute("DELETE FROM chat_history")
        welcome = (
            "Chat cleared! Ask me anything about **Indian government health schemes**, "
            "**eligibility rules**, **required documents**, **how to apply**, or **emergency helplines**."
        )
        conn.execute(
            "INSERT INTO chat_history (role, content, suggested_schemes_json, created_at) VALUES (?, ?, ?, ?)",
            ("assistant", welcome, json.dumps(["pmjay", "abha"]), now),
        )
        conn.commit()


def save_contact_message(name: str, email: str, topic: str, message: str) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        conn.execute(
            "INSERT INTO contact_messages (name, email, topic, message, created_at) VALUES (?, ?, ?, ?, ?)",
            (name.strip(), email.strip(), topic.strip(), message.strip(), now),
        )
        conn.commit()


def get_contact_messages_count() -> int:
    with _connect() as conn:
        return int(conn.execute("SELECT COUNT(*) FROM contact_messages").fetchone()[0])
