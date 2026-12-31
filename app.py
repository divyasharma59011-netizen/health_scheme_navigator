"""AI-Based Government Health Scheme & Benefits Navigation System (Streamlit App)."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

import database as db
from agents import (
    ESTIMATION_DISCLAIMER,
    DocumentAssistantAgent,
    EligibilityAgent,
    SchemeChatbotAgent,
)
from utils import (
    APP_NAME,
    APP_SHORT_NAME,
    APP_TAGLINE,
    APPLICATION_STATUSES,
    BRAND_LOGO_SVG,
    EMERGENCY_HELPLINES,
    EXISTING_INSURANCE_OPTIONS,
    GENDER_OPTIONS,
    HEALTHCARE_NEEDS_OPTIONS,
    INDIAN_STATES,
    NAV_PAGES,
    OCCUPATION_OPTIONS,
    OFFICIAL_PORTALS,
    RATION_CARD_OPTIONS,
    STATUS_COLOR_MAP,
    STATUS_PROGRESS_MAP,
    format_inr,
    generate_checklist_csv,
    generate_checklist_text,
    get_custom_css,
    safe_html,
    validate_contact_form,
    validate_profile,
)

# ---------------------------------------------------------------------------
# App Initialization
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db()
st.markdown(get_custom_css(), unsafe_allow_html=True)

# Initialize session navigation state safely
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Home"
if "pending_nav" in st.session_state and st.session_state["pending_nav"]:
    st.session_state["nav_page"] = st.session_state.pop("pending_nav")
if "scheme_search_query" not in st.session_state:
    st.session_state["scheme_search_query"] = ""
if "scheme_level_filter" not in st.session_state:
    st.session_state["scheme_level_filter"] = "All"
if "selected_scheme_code" not in st.session_state:
    st.session_state["selected_scheme_code"] = "pmjay"
if "checklist_scheme_code" not in st.session_state:
    st.session_state["checklist_scheme_code"] = "pmjay"
if "pending_chat_prompt" not in st.session_state:
    st.session_state["pending_chat_prompt"] = None


def navigate_to(page: str, **kwargs: str) -> None:
    """Safely navigate to another page on the next rerun."""
    for key, val in kwargs.items():
        st.session_state[key] = val
    st.session_state["pending_nav"] = page
    st.rerun()


def render_section_head(title: str, subtitle: str = "") -> None:
    sub_html = f"<p>{safe_html(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f'<div class="hs-section-head"><h2>{safe_html(title)}</h2>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def render_top_ribbon(profile: dict | None) -> None:
    user_label = (
        f"Profile saved: <strong>{safe_html(profile['name'])}</strong> ({safe_html(profile['state'])})"
        if profile
        else "No profile saved yet — check your eligibility in 2 minutes"
    )
    st.markdown(
        f"""
        <div class="hs-gov-ribbon">
            <div>🇮🇳 <strong>{safe_html(APP_SHORT_NAME)}</strong> · Public Healthcare Information &amp; Navigation Prototype</div>
            <div style="display:flex;align-items:center;gap:0.65rem;flex-wrap:wrap;">
                <span>{user_label}</span>
                <span class="hs-ribbon-pill">Emergency: 112 / 108 · PM-JAY: 14555</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    st.markdown(
        f"""
        <div class="hs-footer">
            <strong>{safe_html(APP_NAME)}</strong><br>
            Information is compiled from verified official Indian government portals for citizen awareness and guidance.
            Eligibility results are <strong>estimated</strong> and final approval depends on official government verification.
            Application tracking includes clearly labeled <strong>sample demo data</strong>.<br>
            <span style="font-size:0.78rem;">Privacy Note: All profile, checklist, and tracking entries are stored locally in SQLite on your device. No data is shared with third parties.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tier_badge_class(tier: str) -> str:
    return {
        "High Match": "hs-badge-green",
        "Likely Eligible": "hs-badge-blue",
        "Verify Manually": "hs-badge-amber",
        "Legacy / Merged": "hs-badge-amber",
        "Low Match": "hs-badge-slate",
        "Other State": "hs-badge-slate",
    }.get(tier, "hs-badge-blue")


# ---------------------------------------------------------------------------
# Load Shared Data
# ---------------------------------------------------------------------------
ALL_SCHEMES = db.get_all_schemes()
SCHEMES_BY_CODE = {s["code"]: s for s in ALL_SCHEMES}
USER_PROFILE = db.get_user_profile()
APPLICATIONS = db.get_applications()
ELIGIBILITY_AGENT = EligibilityAgent(ALL_SCHEMES)
CHATBOT_AGENT = SchemeChatbotAgent(ALL_SCHEMES)

# ---------------------------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f'<div class="hs-sb-brand">{BRAND_LOGO_SVG}<div><div class="hs-sb-brand-title">{safe_html(APP_SHORT_NAME)}</div><div class="hs-sb-brand-sub">AI Health Benefits Guide</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    nav_labels = {
        "Home": "🏠  Home",
        "My Profile & Eligibility": "👤  My Profile & Eligibility",
        "Explore Schemes": "📋  Explore Schemes",
        "AI Chatbot Assistant": "🤖  AI Chatbot Assistant",
        "Document Assistant": "📄  Document Assistant",
        "Application Tracker": "📊  Application Tracker",
        "Emergency & Official Links": "🚨  Emergency & Official Links",
    }
    selected_page = st.radio(
        "Navigate",
        options=NAV_PAGES,
        format_func=lambda p: nav_labels[p],
        key="nav_page",
        label_visibility="collapsed",
    )

    st.markdown("---")
    if USER_PROFILE:
        st.markdown(
            f"""
            <div style="background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.18);border-radius:10px;padding:0.65rem 0.8rem;font-size:0.82rem;">
                <div style="font-weight:700;">Active Citizen Profile</div>
                <div style="margin-top:0.2rem;opacity:0.92;">{safe_html(USER_PROFILE['name'])} · Age {USER_PROFILE['age']}</div>
                <div style="opacity:0.85;">{safe_html(USER_PROFILE['state'])}</div>
                <div style="opacity:0.85;">Income: {format_inr(USER_PROFILE['annual_income'])}/yr</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="background:rgba(255,255,255,0.08);border:1px dashed rgba(255,255,255,0.32);border-radius:10px;padding:0.65rem 0.8rem;font-size:0.8rem;">
                <div style="font-weight:700;">Personalized Match</div>
                <div style="margin-top:0.2rem;opacity:0.88;">Save your profile to see estimated scheme eligibility &amp; document tips.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    if st.button("🩺 Quick Eligibility Check", width="stretch", key="sb_elig_btn"):
        navigate_to("My Profile & Eligibility")

    st.markdown(
        """
        <div style="margin-top:1.1rem;font-size:0.75rem;opacity:0.82;line-height:1.45;">
            <strong>24×7 Helplines</strong><br>
            Emergency / Ambulance: <strong>112 / 108</strong><br>
            Health Advice: <strong>104</strong><br>
            PM-JAY Support: <strong>14555</strong><br>
            ABHA / ABDM: <strong>1800-11-4477</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

render_top_ribbon(USER_PROFILE)

# ---------------------------------------------------------------------------
# PAGE 1: HOME
# ---------------------------------------------------------------------------
if selected_page == "Home":
    st.markdown(
        f'<div class="hs-brand-bar">{BRAND_LOGO_SVG}<div><p class="hs-brand-title">{safe_html(APP_NAME)}</p><p class="hs-brand-sub">{safe_html(APP_TAGLINE)}</p></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="hs-hero">
            <span class="hs-hero-badge">AI-Guided Citizen Healthcare Platform · Verified Official Scheme Info</span>
            <h1>Find the Right Government Health Scheme for You</h1>
            <p>
                Discover central and state government healthcare schemes in India, estimate your eligibility
                with AI guidance, prepare required documents, and track every step of your application—all in
                simple English.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Search bar + Check Eligibility CTA
    col_s, col_sb, col_cta = st.columns([3.2, 1.0, 1.4], vertical_alignment="bottom")
    with col_s:
        home_query = st.text_input(
            "Search healthcare schemes",
            placeholder="Try: Ayushman, ABHA, Senior citizen 70+, Maternity, Maharashtra, Medicines...",
            key="home_search_input",
        )
    with col_sb:
        if st.button("Search Schemes", type="secondary", width="stretch", key="home_search_btn"):
            navigate_to("Explore Schemes", scheme_search_query=home_query.strip(), scheme_level_filter="All")
    with col_cta:
        if st.button("Check Eligibility →", type="primary", width="stretch", key="home_elig_cta"):
            navigate_to("My Profile & Eligibility")

    st.write("")
    # Dashboard KPI Row
    central_count = sum(1 for s in ALL_SCHEMES if s["level"] == "Central")
    state_count = sum(1 for s in ALL_SCHEMES if s["level"] == "State")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="hs-kpi"><div class="hs-kpi-label">Verified Schemes</div><div class="hs-kpi-value">{len(ALL_SCHEMES)}</div><div class="hs-kpi-sub">{central_count} Central · {state_count} State schemes</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            '<div class="hs-kpi green"><div class="hs-kpi-label">Top State Coverage</div><div class="hs-kpi-value">₹25 Lakh</div><div class="hs-kpi-sub">Up to ₹5L national (PM-JAY)</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="hs-kpi"><div class="hs-kpi-label">Tracked Applications</div><div class="hs-kpi-value">{len(APPLICATIONS)}</div><div class="hs-kpi-sub">Includes sample demo records</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f'<div class="hs-kpi green"><div class="hs-kpi-label">Helplines Listed</div><div class="hs-kpi-value">{len(EMERGENCY_HELPLINES)}</div><div class="hs-kpi-sub">Emergency 112 / 108 · PM-JAY 14555</div></div>',
            unsafe_allow_html=True,
        )

    # Explore Government Schemes Categories
    render_section_head(
        "Explore Government Schemes",
        "Browse trusted healthcare benefits organized by what you and your family need.",
    )
    cat_cards = [
        ("🏥", "Central Health Schemes", "PM-JAY (₹5L + 70+ cover), ABHA Health ID, JSY, Janaushadhi, and RSBY migration.", "Central"),
        ("🗺️", "State Health Schemes", "Major state programs across MH, TN, RJ, TS, GJ, KA, KL, and WB.", "State"),
        ("📄", "Document Assistant", "Personalized, downloadable checklists before visiting a hospital or CSC.", "DOC"),
        ("🤖", "AI Chatbot Assistant", "Simple-English answers on eligibility, documents, and how to apply.", "CHAT"),
    ]
    c_cols = st.columns(4)
    for idx, (icon, title, desc, target) in enumerate(cat_cards):
        with c_cols[idx]:
            tint = "hs-card-green" if idx % 2 == 1 else "hs-card-blue"
            st.markdown(
                f'<div class="hs-card {tint}" style="min-height:225px;height:auto;overflow:hidden;"><div style="font-size:1.65rem;">{icon}</div><div class="hs-card-title">{safe_html(title)}</div><p class="hs-card-text">{safe_html(desc)}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Open {title.split()[0]}", key=f"home_cat_{idx}", width="stretch"):
                if target in ("Central", "State"):
                    navigate_to("Explore Schemes", scheme_level_filter=target, scheme_search_query="")
                elif target == "DOC":
                    navigate_to("Document Assistant")
                else:
                    navigate_to("AI Chatbot Assistant")

    # Popular Schemes & Benefits
    render_section_head(
        "Popular Schemes & Key Benefits",
        "Verified highlights from official Government of India and State Health Agency portals.",
    )
    popular_schemes = [s for s in ALL_SCHEMES if s["is_popular"]][:6]
    for row_start in range(0, len(popular_schemes), 3):
        cols = st.columns(3)
        for col_idx, scheme in enumerate(popular_schemes[row_start : row_start + 3]):
            with cols[col_idx]:
                lvl_cls = "hs-badge-blue" if scheme["level"] == "Central" else "hs-badge-green"
                st.markdown(
                    f"""
                    <div class="hs-card" style="min-height:225px;">
                        <span class="hs-badge {lvl_cls}">{safe_html(scheme['level'])} · {safe_html(scheme['state_scope'])}</span>
                        <span class="hs-badge hs-badge-green">{safe_html(scheme['status_badge'])}</span>
                        <div class="hs-card-title">{safe_html(scheme['short_name'])}</div>
                        <div style="font-size:0.86rem;font-weight:700;color:#168055;margin-bottom:0.4rem;">{safe_html(scheme['coverage_amount'])}</div>
                        <p class="hs-card-text">{safe_html(scheme['summary'])}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("View Details", key=f"pop_view_{scheme['code']}", width="stretch"):
                        navigate_to(
                            "Explore Schemes",
                            selected_scheme_code=scheme["code"],
                            scheme_search_query="",
                            scheme_level_filter="All",
                        )
                with b2:
                    if st.button("Docs Checklist", key=f"pop_doc_{scheme['code']}", width="stretch"):
                        navigate_to("Document Assistant", checklist_scheme_code=scheme["code"])

    # How It Works
    render_section_head("How It Works", "Three simple steps to navigate your healthcare benefits.")
    hw1, hw2, hw3 = st.columns(3)
    steps_info = [
        ("Step 1", "Enter Your Profile", "Share basic details like age, state, income range, ration card, and healthcare needs. Stored privately on your device."),
        ("Step 2", "Get AI Eligibility Estimate", "Our intelligent matcher explains which central and state schemes fit your profile—and why."),
        ("Step 3", "Prepare Docs & Apply", "Use the Document Checklist, ask the AI Chatbot for guidance, and apply directly on official government portals."),
    ]
    for col, (tag, head, text) in zip((hw1, hw2, hw3), steps_info):
        with col:
            st.markdown(
                f"""
                <div class="hs-card hs-card-blue" style="min-height:145px;">
                    <span class="hs-badge hs-badge-blue">{safe_html(tag)}</span>
                    <div class="hs-card-title">{safe_html(head)}</div>
                    <p class="hs-card-text">{safe_html(text)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # About Us & Contact Us
    render_section_head("About Us & Contact Us", "Learn about this citizen-focused platform or send us feedback.")
    ab_col, ct_col = st.columns([1.05, 1.0])
    with ab_col:
        st.markdown(
            """
            <div class="hs-card hs-card-green" style="height:100%;">
                <div class="hs-card-title">About Our Platform</div>
                <p class="hs-card-text" style="margin-bottom:0.7rem;">
                    The <strong>AI-Based Government Health Scheme &amp; Benefits Navigation System</strong> is designed
                    to make public healthcare information easy to understand for every Indian citizen. Many families
                    miss out on cashless hospitalization, affordable medicines, or maternity support simply because
                    scheme rules and websites are hard to navigate.
                </p>
                <p class="hs-card-text" style="margin-bottom:0.7rem;">
                    <strong>What we focus on:</strong>
                </p>
                <ul style="font-size:0.9rem;color:#334E68;padding-left:1.2rem;margin:0 0 0.7rem 0;">
                    <li>Verified facts linked directly to official government portals.</li>
                    <li>Simple, clear English suitable for first-time digital users.</li>
                    <li>Privacy-friendly local SQLite storage with full user control.</li>
                    <li>Honest disclaimers—never claiming guaranteed government approval.</li>
                </ul>
                <div class="hs-notice hs-notice-blue" style="margin:0;">
                    <strong>Important Note:</strong> This is an informational navigation prototype, not an official
                    government portal. Always complete final enrollment and e-KYC on official <code>.gov.in</code> portals
                    or authorized hospital desks (Ayushman Mitra / Arogya Mitra).
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ct_col:
        with st.container(border=True):
            st.markdown("#### Contact Us / Feedback")
            st.caption("Have a suggestion, question, or want to report outdated scheme info? Send a message.")
            with st.form("contact_form", clear_on_submit=True):
                c_name = st.text_input("Your Name", placeholder="e.g., Priya Sharma")
                c_email = st.text_input("Email Address", placeholder="e.g., priya@example.com")
                c_topic = st.selectbox(
                    "Topic",
                    [
                        "General Inquiry",
                        "Scheme Eligibility Question",
                        "Update Scheme Information",
                        "Technical Feedback",
                    ],
                )
                c_msg = st.text_area("Message", placeholder="Write your message here...", height=100)
                submitted_contact = st.form_submit_button("Send Message", type="primary", width="stretch")
                if submitted_contact:
                    ok, errs = validate_contact_form(c_name, c_email, c_topic, c_msg)
                    if not ok:
                        for err in errs:
                            st.error(err)
                    else:
                        db.save_contact_message(c_name, c_email, c_topic, c_msg)
                        st.success(
                            "Thank you! Your message has been saved locally. For urgent scheme support, please call **14555** (PM-JAY) or **104** (Health Helpline)."
                        )
            msg_count = db.get_contact_messages_count()
            if msg_count > 0:
                st.caption(f"Local inbox entries saved: {msg_count}")

# ---------------------------------------------------------------------------
# PAGE 2: MY PROFILE & ELIGIBILITY
# ---------------------------------------------------------------------------
elif selected_page == "My Profile & Eligibility":
    render_section_head(
        "User Profile & AI-Based Eligibility Assessment",
        "Enter your details below to estimate which Indian government health schemes may match your household.",
    )
    st.markdown(
        f'<div class="hs-notice"><strong>⚠️ Disclaimer:</strong> {safe_html(ESTIMATION_DISCLAIMER)}</div>',
        unsafe_allow_html=True,
    )

    defaults = USER_PROFILE or {
        "name": "",
        "age": 35,
        "gender": "Female",
        "state": "Maharashtra",
        "annual_income": 150000,
        "family_size": 4,
        "occupation": "Self-Employed / Small Business",
        "ration_card_type": "Yellow / Orange Ration Card (State-specific)",
        "existing_insurance": "None",
        "health_requirements": ["General Hospitalization & Surgery", "Digital Health Records (ABHA ID)"],
    }

    with st.container(border=True):
        st.markdown("#### 1. Citizen & Family Information")
        st.caption("Privacy-friendly: Your details are stored only in your local SQLite database and can be cleared anytime.")
        with st.form("profile_form"):
            p1, p2, p3 = st.columns(3)
            with p1:
                f_name = st.text_input("Full Name *", value=defaults["name"], placeholder="e.g., Rajesh Kumar")
            with p2:
                f_age = st.number_input("Age (years) *", min_value=0, max_value=120, value=int(defaults["age"]), step=1)
            with p3:
                gender_idx = GENDER_OPTIONS.index(defaults["gender"]) if defaults["gender"] in GENDER_OPTIONS else 0
                f_gender = st.selectbox("Gender *", GENDER_OPTIONS, index=gender_idx)

            p4, p5, p6 = st.columns(3)
            with p4:
                state_idx = INDIAN_STATES.index(defaults["state"]) if defaults["state"] in INDIAN_STATES else 0
                f_state = st.selectbox("State / Union Territory *", INDIAN_STATES, index=state_idx)
            with p5:
                f_income = st.number_input(
                    "Annual Family Income (₹) *",
                    min_value=0,
                    max_value=100_000_000,
                    value=int(defaults["annual_income"]),
                    step=10000,
                    help="Approximate combined yearly income of your household in INR.",
                )
            with p6:
                f_family = st.number_input("Family Size *", min_value=1, max_value=25, value=int(defaults["family_size"]), step=1)

            p7, p8, p9 = st.columns(3)
            with p7:
                occ_idx = OCCUPATION_OPTIONS.index(defaults["occupation"]) if defaults["occupation"] in OCCUPATION_OPTIONS else 0
                f_occ = st.selectbox("Primary Occupation", OCCUPATION_OPTIONS, index=occ_idx)
            with p8:
                rat_idx = RATION_CARD_OPTIONS.index(defaults["ration_card_type"]) if defaults["ration_card_type"] in RATION_CARD_OPTIONS else 0
                f_ration = st.selectbox("Ration Card Availability", RATION_CARD_OPTIONS, index=rat_idx)
            with p9:
                ins_idx = EXISTING_INSURANCE_OPTIONS.index(defaults["existing_insurance"]) if defaults["existing_insurance"] in EXISTING_INSURANCE_OPTIONS else 0
                f_insurance = st.selectbox("Existing Health Insurance", EXISTING_INSURANCE_OPTIONS, index=ins_idx)

            valid_default_needs = [n for n in defaults.get("health_requirements", []) if n in HEALTHCARE_NEEDS_OPTIONS]
            f_needs = st.multiselect(
                "Healthcare Requirements (select all that apply)",
                options=HEALTHCARE_NEEDS_OPTIONS,
                default=valid_default_needs,
            )

            btn_save, _ = st.columns([1.8, 2.7])
            with btn_save:
                save_clicked = st.form_submit_button("Save & Check Eligibility", type="primary", width="stretch")

        if save_clicked:
            candidate = {
                "name": f_name,
                "age": f_age,
                "gender": f_gender,
                "state": f_state,
                "annual_income": f_income,
                "family_size": f_family,
                "occupation": f_occ,
                "ration_card_type": f_ration,
                "existing_insurance": f_insurance,
                "health_requirements": f_needs,
            }
            is_valid, errors = validate_profile(candidate)
            if not is_valid:
                for err in errors:
                    st.error(err)
            else:
                db.save_user_profile(candidate)
                st.success(f"Profile saved for **{f_name.strip()}**! Scroll down to view your AI eligibility assessment.")
                st.rerun()

    # Privacy reset control outside form
    if USER_PROFILE:
        pr1, pr2 = st.columns([3.5, 1.2])
        with pr1:
            st.caption(
                f"Last saved: {USER_PROFILE['updated_at']} · {USER_PROFILE['name']}, Age {USER_PROFILE['age']}, "
                f"{USER_PROFILE['state']}, Annual Income {format_inr(USER_PROFILE['annual_income'])}"
            )
        with pr2:
            if st.button("Clear My Profile Data", type="secondary", width="stretch", key="clear_profile_btn"):
                db.delete_user_profile()
                st.info("Your profile has been deleted from the local database.")
                st.rerun()

    # Eligibility Assessment Results
    if USER_PROFILE:
        render_section_head(
            f"2. AI Eligibility Results for {USER_PROFILE['name']}",
            "Matched against verified central and state schemes based on your saved profile.",
        )
        results = ELIGIBILITY_AGENT.assess(USER_PROFILE)
        high_matches = [r for r in results if r["tier"] == "High Match"]
        likely_matches = [r for r in results if r["tier"] == "Likely Eligible"]
        verify_matches = [r for r in results if r["tier"] == "Verify Manually"]

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(f'<div class="hs-kpi green"><div class="hs-kpi-label">High Match</div><div class="hs-kpi-value">{len(high_matches)}</div><div class="hs-kpi-sub">Strongest estimated fit</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Likely Eligible</div><div class="hs-kpi-value">{len(likely_matches)}</div><div class="hs-kpi-sub">Recommended to verify</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Check Manually</div><div class="hs-kpi-value">{len(verify_matches)}</div><div class="hs-kpi-sub">Verify SECC / state records</div></div>', unsafe_allow_html=True)
        with m4:
            st.markdown(f'<div class="hs-kpi green"><div class="hs-kpi-label">Your State</div><div class="hs-kpi-value" style="font-size:1.2rem;padding-top:0.25rem;">{safe_html(USER_PROFILE["state"])}</div><div class="hs-kpi-sub">Family size: {USER_PROFILE["family_size"]}</div></div>', unsafe_allow_html=True)

        st.write("")
        # Visual Altair chart for relevant schemes (exclude unrelated other-state schemes)
        chart_rows = [
            {
                "Scheme": r["scheme"]["short_name"],
                "Match Score": r["score"],
                "Tier": r["tier"],
            }
            for r in results
            if r["tier"] != "Other State"
        ]
        if chart_rows:
            chart_df = pd.DataFrame(chart_rows)
            color_scale = alt.Scale(
                domain=["High Match", "Likely Eligible", "Verify Manually", "Legacy / Merged", "Low Match"],
                range=["#168055", "#0D63A5", "#D97706", "#94A3B8", "#CBD5E1"],
            )
            bar_chart = (
                alt.Chart(chart_df)
                .mark_bar(cornerRadiusEnd=6, size=24)
                .encode(
                    x=alt.X("Match Score:Q", scale=alt.Scale(domain=[0, 100]), title="Estimated Match Score (%)"),
                    y=alt.Y("Scheme:N", sort="-x", title=""),
                    color=alt.Color("Tier:N", scale=color_scale, legend=alt.Legend(orient="top", title="Match Level")),
                    tooltip=["Scheme", "Match Score", "Tier"],
                )
                .properties(height=max(220, len(chart_rows) * 34))
            )
            st.altair_chart(bar_chart, width="stretch")

        show_other_states = st.checkbox("Also show schemes exclusive to other states", value=False)
        displayed = [r for r in results if show_other_states or r["tier"] != "Other State"]

        for r in displayed:
            s = r["scheme"]
            t_cls = tier_badge_class(r["tier"])
            with st.container(border=True):
                h_col, s_col = st.columns([3.5, 1.0])
                with h_col:
                    st.markdown(
                        f"""
                        <span class="hs-badge {t_cls}">{safe_html(r['tier'])} · {r['score']}%</span>
                        <span class="hs-badge hs-badge-blue">{safe_html(s['level'])} · {safe_html(s['state_scope'])}</span>
                        <div class="hs-card-title" style="font-size:1.12rem;">{safe_html(s['name'])}</div>
                        <div style="font-size:0.88rem;font-weight:700;color:#168055;">{safe_html(s['coverage_amount'])}</div>
                        """,
                        unsafe_allow_html=True,
                    )
                with s_col:
                    st.progress(r["score"] / 100.0, text=f"{r['score']}% match")

                st.markdown("**Why you may qualify:**")
                for reason in r["reasons"]:
                    st.markdown(f"- {reason}")
                if r["caveats"]:
                    st.caption("Important notes: " + " | ".join(r["caveats"]))

                a1, a2, a3 = st.columns([1.2, 1.2, 1.4])
                with a1:
                    if st.button("Add to Tracker", key=f"elig_track_{s['code']}", type="primary", width="stretch"):
                        ok, msg = db.add_application(
                            scheme_code=s["code"],
                            scheme_name=s["short_name"],
                            status="Draft",
                            progress_pct=15,
                            priority="High" if r["tier"] == "High Match" else "Medium",
                            pending_task=r["next_step"],
                            notes=f"Added from Eligibility Assessment ({r['tier']}, {r['score']}%).",
                            is_demo=False,
                        )
                        if ok:
                            st.success(msg)
                        else:
                            st.info(msg)
                with a2:
                    if st.button("Document Checklist", key=f"elig_doc_{s['code']}", width="stretch"):
                        navigate_to("Document Assistant", checklist_scheme_code=s["code"])
                with a3:
                    st.link_button("Official Portal ↗", s["official_url"], width="stretch")
    else:
        st.info("Fill out the form above and click **Save Profile & Assess Eligibility** to view your personalized scheme matches.")

# ---------------------------------------------------------------------------
# PAGE 3: EXPLORE SCHEMES
# ---------------------------------------------------------------------------
elif selected_page == "Explore Schemes":
    render_section_head(
        "Government Health Schemes Directory",
        "Search and filter verified Indian central and state health schemes with complete benefits, documents, and official links.",
    )

    f1, f2, f3, f4 = st.columns([2.2, 1.0, 1.2, 1.1])
    with f1:
        query = st.text_input(
            "Search by name, disease, benefit, or keyword",
            value=st.session_state["scheme_search_query"],
            placeholder="e.g., PM-JAY, ABHA, 70+, maternity, generic medicine...",
        )
        st.session_state["scheme_search_query"] = query
    with f2:
        lvl_opts = ["All", "Central", "State"]
        lvl_idx = lvl_opts.index(st.session_state["scheme_level_filter"]) if st.session_state["scheme_level_filter"] in lvl_opts else 0
        level_filter = st.selectbox("Level", lvl_opts, index=lvl_idx)
        st.session_state["scheme_level_filter"] = level_filter
    with f3:
        categories = ["All"] + sorted({s["category"] for s in ALL_SCHEMES})
        cat_filter = st.selectbox("Category", categories)
    with f4:
        states_avail = ["All States"] + sorted({s["state_scope"] for s in ALL_SCHEMES if s["state_scope"] != "All India"})
        state_filter = st.selectbox("State Focus", states_avail)

    # Filter logic
    q_low = query.strip().lower()
    filtered = []
    for s in ALL_SCHEMES:
        if level_filter != "All" and s["level"] != level_filter:
            continue
        if cat_filter != "All" and s["category"] != cat_filter:
            continue
        if state_filter != "All States" and s["state_scope"] not in (state_filter, "All India"):
            continue
        if q_low:
            hay = " ".join(
                [
                    s["name"],
                    s["short_name"],
                    s["category"],
                    s["state_scope"],
                    s["summary"],
                    s["description"],
                    " ".join(s["tags"]),
                    " ".join(s["benefits"]),
                ]
            ).lower()
            if q_low not in hay:
                continue
        filtered.append(s)

    st.caption(f"Showing **{len(filtered)}** of {len(ALL_SCHEMES)} verified schemes.")

    if not filtered:
        st.warning("No schemes matched your search filters. Try clearing the search box or choosing 'All'.")
        if st.button("Reset Filters"):
            navigate_to("Explore Schemes", scheme_search_query="", scheme_level_filter="All")
    else:
        for s in filtered:
            is_expanded = s["code"] == st.session_state.get("selected_scheme_code")
            lvl_cls = "hs-badge-blue" if s["level"] == "Central" else "hs-badge-green"
            st_cls = "hs-badge-green" if s["status_badge"] == "Active" else "hs-badge-amber"
            with st.container(border=True):
                c_head, c_amt = st.columns([3.2, 1.3])
                with c_head:
                    st.markdown(
                        f"""
                        <span class="hs-badge {lvl_cls}">{safe_html(s['level'])} · {safe_html(s['state_scope'])}</span>
                        <span class="hs-badge hs-badge-blue">{safe_html(s['category'])}</span>
                        <span class="hs-badge {st_cls}">{safe_html(s['status_badge'])}</span>
                        <div class="hs-card-title" style="font-size:1.15rem;">{safe_html(s['name'])}</div>
                        <p class="hs-card-text">{safe_html(s['summary'])}</p>
                        """,
                        unsafe_allow_html=True,
                    )
                with c_amt:
                    st.markdown(
                        f"""
                        <div style="background:#E7F7EF;border:1px solid #B7E4CC;border-radius:10px;padding:0.65rem 0.75rem;text-align:center;">
                            <div style="font-size:0.72rem;font-weight:700;color:#115E3F;text-transform:uppercase;">Benefit / Coverage</div>
                            <div style="font-size:0.9rem;font-weight:800;color:#0B3A67;margin-top:0.15rem;">{safe_html(s['coverage_amount'])}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with st.expander("View Full Details, Eligibility, Documents & Application Steps", expanded=is_expanded):
                    st.markdown(f"**Overview:** {s['description']}")
                    t1, t2, t3, t4 = st.tabs(["Benefits", "Eligibility Criteria", "Required Documents", "How to Apply"])
                    with t1:
                        for b in s["benefits"]:
                            st.markdown(f"- {b}")
                    with t2:
                        for e in s["eligibility"]:
                            st.markdown(f"- {e}")
                    with t3:
                        for d in s["documents"]:
                            tag = "Required" if d["mandatory"] else "Optional / Conditional"
                            st.markdown(f"- **{d['name']}** (*{tag}*) — {d['desc']}")
                    with t4:
                        for idx, step in enumerate(s["application_steps"], start=1):
                            st.markdown(f"{idx}. {step}")

                    st.caption(f"Official Helpline: **{s['helpline']}** | Last refreshed in app: {s['updated_at']}")

                btn1, btn2, btn3 = st.columns([1.2, 1.2, 1.4])
                with btn1:
                    if st.button("Add to Tracker", key=f"exp_track_{s['code']}", type="primary", width="stretch"):
                        ok, msg = db.add_application(
                            scheme_code=s["code"],
                            scheme_name=s["short_name"],
                            status="Draft",
                            progress_pct=15,
                            pending_task=s["application_steps"][0],
                            notes="Added from Explore Schemes directory.",
                            is_demo=False,
                        )
                        st.success(msg) if ok else st.info(msg)
                with btn2:
                    if st.button("Open Document Checklist", key=f"exp_doc_{s['code']}", width="stretch"):
                        navigate_to("Document Assistant", checklist_scheme_code=s["code"])
                with btn3:
                    st.link_button("Official Website ↗", s["official_url"], width="stretch")

# ---------------------------------------------------------------------------
# PAGE 4: AI CHATBOT ASSISTANT
# ---------------------------------------------------------------------------
elif selected_page == "AI Chatbot Assistant":
    render_section_head(
        "AI Healthcare Scheme Chatbot Assistant",
        "Ask simple questions about eligibility, benefits, required documents, application steps, or emergency help.",
    )

    info_col, clr_col = st.columns([3.8, 1.0])
    with info_col:
        if USER_PROFILE:
            st.markdown(
                f'<div class="hs-notice hs-notice-green" style="margin:0;">✅ <strong>Profile Connected:</strong> Answers are personalized for <strong>{safe_html(USER_PROFILE["name"])}</strong> ({safe_html(USER_PROFILE["state"])}, Age {USER_PROFILE["age"]}).</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="hs-notice hs-notice-blue" style="margin:0;">💡 Tip: Save your details in <strong>My Profile &amp; Eligibility</strong> so the chatbot can give personalized scheme matches.</div>',
                unsafe_allow_html=True,
            )
    with clr_col:
        if st.button("Clear Chat", type="secondary", width="stretch", key="clear_chat_btn"):
            db.clear_chat_messages()
            st.rerun()

    st.markdown("**Quick Prompts:**")
    quick_prompts = [
        "Am I eligible for schemes?",
        "Docs for PM-JAY",
        "Create ABHA Health ID",
        "What happened to RSBY?",
        "70+ Senior Citizen Rule",
        "Emergency helplines",
    ]
    qp_cols = st.columns(3)
    for idx, qp in enumerate(quick_prompts):
        with qp_cols[idx % 3]:
            if st.button(qp, key=f"qp_{idx}", width="stretch"):
                st.session_state["pending_chat_prompt"] = qp
                st.rerun()

    st.markdown("---")
    chat_messages = db.get_chat_messages()
    for m_idx, msg in enumerate(chat_messages):
        avatar = "🤖" if msg["role"] == "assistant" else "🧑"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            st.caption(msg["created_at"])
            suggested = [c for c in msg.get("suggested_schemes", []) if c in SCHEMES_BY_CODE]
            if msg["role"] == "assistant" and suggested:
                s_cols = st.columns(min(3, len(suggested)))
                for s_i, code in enumerate(suggested[:3]):
                    sc = SCHEMES_BY_CODE[code]
                    with s_cols[s_i]:
                        if st.button(f"View {sc['short_name']}", key=f"chat_sc_{m_idx}_{code}", width="stretch"):
                            navigate_to(
                                "Explore Schemes",
                                selected_scheme_code=code,
                                scheme_search_query="",
                                scheme_level_filter="All",
                            )

    typed_prompt = st.chat_input("Ask about PM-JAY, ABHA, RSBY, state schemes, documents, or eligibility...")
    active_prompt = st.session_state.pop("pending_chat_prompt", None) or typed_prompt
    if active_prompt:
        db.add_chat_message("user", active_prompt)
        reply, suggested_codes = CHATBOT_AGENT.respond(active_prompt, USER_PROFILE, APPLICATIONS)
        db.add_chat_message("assistant", reply, suggested_codes)
        st.rerun()

# ---------------------------------------------------------------------------
# PAGE 5: DOCUMENT ASSISTANT
# ---------------------------------------------------------------------------
elif selected_page == "Document Assistant":
    render_section_head(
        "Personalized Document Assistant",
        "Check off required documents, add personal reminders, and download your scheme preparation checklist.",
    )

    scheme_codes = [s["code"] for s in ALL_SCHEMES]
    default_code = st.session_state.get("checklist_scheme_code", "pmjay")
    if default_code not in scheme_codes:
        default_code = scheme_codes[0]

    sel_col, link_col = st.columns([2.8, 1.4], vertical_alignment="bottom")
    with sel_col:
        chosen_code = st.selectbox(
            "Select a Scheme to Prepare Documents",
            options=scheme_codes,
            index=scheme_codes.index(default_code),
            format_func=lambda c: f"{SCHEMES_BY_CODE[c]['short_name']} ({SCHEMES_BY_CODE[c]['level']} · {SCHEMES_BY_CODE[c]['state_scope']})",
        )
        st.session_state["checklist_scheme_code"] = chosen_code
    chosen_scheme = SCHEMES_BY_CODE[chosen_code]
    with link_col:
        st.link_button("Official Portal ↗", chosen_scheme["official_url"], width="stretch")

    # Personalized tips
    tips = DocumentAssistantAgent.get_personalized_tips(chosen_code, USER_PROFILE)
    tips_html = "".join(f"<li>{safe_html(t)}</li>" for t in tips)
    st.markdown(
        f'<div class="hs-notice hs-notice-blue"><strong>Personalized Preparation Tips:</strong><ul style="margin:0.35rem 0 0 0;padding-left:1.2rem;">{tips_html}</ul></div>',
        unsafe_allow_html=True,
    )

    items = db.get_checklist(chosen_code)
    total_items = len(items)
    checked_items = sum(1 for i in items if i["is_checked"])
    mandatory_total = sum(1 for i in items if i["is_mandatory"])
    mandatory_done = sum(1 for i in items if i["is_mandatory"] and i["is_checked"])
    pct = int(round((checked_items / total_items) * 100)) if total_items else 0

    dk1, dk2, dk3 = st.columns(3)
    with dk1:
        st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Overall Ready</div><div class="hs-kpi-value">{checked_items} / {total_items}</div><div class="hs-kpi-sub">{pct}% complete</div></div>', unsafe_allow_html=True)
    with dk2:
        st.markdown(f'<div class="hs-kpi green"><div class="hs-kpi-label">Required Items</div><div class="hs-kpi-value">{mandatory_done} / {mandatory_total}</div><div class="hs-kpi-sub">Core verification documents</div></div>', unsafe_allow_html=True)
    with dk3:
        st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Helpline</div><div class="hs-kpi-value" style="font-size:1.05rem;padding-top:0.25rem;">{safe_html(chosen_scheme["helpline"])}</div><div class="hs-kpi-sub">Ask before visiting center</div></div>', unsafe_allow_html=True)

    st.write("")
    st.progress(pct / 100.0, text=f"Checklist completion: {pct}%")

    # Interactive checkboxes
    with st.container(border=True):
        st.markdown(f"#### Checklist for {chosen_scheme['short_name']}")
        for item in items:
            row_c, row_b = st.columns([4.5, 0.8], vertical_alignment="center")
            with row_c:
                req_label = "Required" if item["is_mandatory"] else ("Custom Note" if item["is_custom"] else "Optional / Conditional")
                label_text = f"**{item['document_name']}** ({req_label})"
                new_val = st.checkbox(
                    label_text,
                    value=bool(item["is_checked"]),
                    key=f"doc_chk_{item['id']}",
                    help=item["description"],
                )
                if new_val != bool(item["is_checked"]):
                    db.update_checklist_item(item["id"], new_val)
                    st.rerun()
                if item["description"]:
                    st.caption(f"↳ {item['description']}")
            with row_b:
                if item["is_custom"]:
                    if st.button("Remove", key=f"doc_del_{item['id']}", width="stretch"):
                        db.delete_custom_document(item["id"])
                        st.rerun()

    # Add custom document
    with st.expander("Add a Custom Document / Personal Reminder"):
        with st.form("custom_doc_form", clear_on_submit=True):
            cd_name = st.text_input("Document Name", placeholder="e.g., Doctor's Referral Letter / Caste Certificate")
            cd_desc = st.text_input("Short Note (Optional)", placeholder="e.g., Collect from PHC before visiting hospital")
            if st.form_submit_button("Add to Checklist", type="primary"):
                if len(cd_name.strip()) < 2:
                    st.error("Please enter a valid document name (at least 2 characters).")
                elif db.add_custom_document(chosen_code, cd_name, cd_desc):
                    st.success(f"Added **{cd_name.strip()}** to the checklist!")
                    st.rerun()
                else:
                    st.info("That document is already on your checklist.")

    # Export / Mark Ready actions
    e1, e2, e3 = st.columns(3)
    user_label = USER_PROFILE["name"] if USER_PROFILE else ""
    with e1:
        st.download_button(
            "Download Checklist (.txt)",
            data=generate_checklist_text(chosen_scheme["name"], items, user_label),
            file_name=f"{chosen_code}_document_checklist.txt",
            mime="text/plain",
            width="stretch",
        )
    with e2:
        st.download_button(
            "Download Checklist (.csv)",
            data=generate_checklist_csv(chosen_scheme["name"], items),
            file_name=f"{chosen_code}_document_checklist.csv",
            mime="text/csv",
            width="stretch",
        )
    with e3:
        if st.button("Mark 'Documents Ready' in Tracker", type="primary", width="stretch", key="mark_docs_ready_btn"):
            existing_app = next((a for a in APPLICATIONS if a["scheme_code"] == chosen_code), None)
            if existing_app:
                db.update_application(
                    application_id=existing_app["id"],
                    status="Documents Ready",
                    progress_pct=max(int(existing_app["progress_pct"]), 40),
                    priority=existing_app["priority"],
                    pending_task=chosen_scheme["application_steps"][0],
                    notes=existing_app["notes"],
                    history_note=f"Document checklist updated ({checked_items}/{total_items} ready).",
                )
                st.success(f"Updated **{chosen_scheme['short_name']}** status to **Documents Ready** in Application Tracker!")
            else:
                db.add_application(
                    scheme_code=chosen_code,
                    scheme_name=chosen_scheme["short_name"],
                    status="Documents Ready",
                    progress_pct=40,
                    pending_task=chosen_scheme["application_steps"][0],
                    notes=f"Added from Document Assistant ({checked_items}/{total_items} ready).",
                    is_demo=False,
                )
                st.success(f"Added **{chosen_scheme['short_name']}** to Application Tracker as **Documents Ready**!")

# ---------------------------------------------------------------------------
# PAGE 6: APPLICATION TRACKER
# ---------------------------------------------------------------------------
elif selected_page == "Application Tracker":
    render_section_head(
        "Application Tracking Dashboard",
        "Monitor selected schemes, pending tasks, status updates, and complete application history.",
    )
    st.markdown(
        """
        <div class="hs-notice">
            <strong>🧪 Sample / Demo Data Notice:</strong> Pre-loaded entries marked <code>DEMO</code> are realistic
            <strong>sample data</strong> for demonstration only. This app is not connected to live government
            application servers—always verify real claim/card statuses on official portals.
        </div>
        """,
        unsafe_allow_html=True,
    )

    apps = db.get_applications()
    total_apps = len(apps)
    approved_cnt = sum(1 for a in apps if a["status"] == "Approved")
    active_cnt = sum(1 for a in apps if a["status"] in ("Submitted", "Under Verification", "Documents Ready"))
    action_cnt = sum(1 for a in apps if a["status"] in ("Draft", "Action Needed"))

    tk1, tk2, tk3, tk4 = st.columns(4)
    with tk1:
        st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Selected Schemes</div><div class="hs-kpi-value">{total_apps}</div><div class="hs-kpi-sub">Tracked in local database</div></div>', unsafe_allow_html=True)
    with tk2:
        st.markdown(f'<div class="hs-kpi green"><div class="hs-kpi-label">Approved (Demo)</div><div class="hs-kpi-value">{approved_cnt}</div><div class="hs-kpi-sub">Completed sample flows</div></div>', unsafe_allow_html=True)
    with tk3:
        st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">In Progress</div><div class="hs-kpi-value">{active_cnt}</div><div class="hs-kpi-sub">Docs Ready / Verification</div></div>', unsafe_allow_html=True)
    with tk4:
        st.markdown(f'<div class="hs-kpi"><div class="hs-kpi-label">Pending / Draft</div><div class="hs-kpi-value">{action_cnt}</div><div class="hs-kpi-sub">Needs your next action</div></div>', unsafe_allow_html=True)

    st.write("")
    if apps:
        ch_col, pt_col = st.columns([1.2, 1.3])
        with ch_col:
            st.markdown("#### Status Overview")
            df_status = pd.DataFrame([{"Status": a["status"]} for a in apps]).value_counts().reset_index(name="Count")
            status_chart = (
                alt.Chart(df_status)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=34)
                .encode(
                    x=alt.X("Status:N", sort=APPLICATION_STATUSES, title=""),
                    y=alt.Y("Count:Q", axis=alt.Axis(tickMinStep=1), title="Applications"),
                    color=alt.Color(
                        "Status:N",
                        scale=alt.Scale(
                            domain=APPLICATION_STATUSES,
                            range=["#64748B", "#0284C7", "#1D4ED8", "#D97706", "#168055", "#DC2626"],
                        ),
                        legend=None,
                    ),
                    tooltip=["Status", "Count"],
                )
                .properties(height=230)
            )
            st.altair_chart(status_chart, width="stretch")

        with pt_col:
            st.markdown("#### Pending Tasks")
            pending_list = [a for a in apps if a["status"] != "Approved"]
            if not pending_list:
                st.success("All tracked applications are marked Approved! No pending tasks.")
            else:
                for p in pending_list:
                    demo_tag = " · Sample Data" if p["is_demo"] else ""
                    st.markdown(
                        f"""
                        <div class="hs-card" style="padding:0.75rem 0.95rem;margin-bottom:0.55rem;">
                            <div style="font-weight:700;color:#0B3A67;font-size:0.95rem;">{safe_html(p['scheme_name'])} <span style="font-weight:500;color:#526B82;font-size:0.78rem;">({safe_html(p['status'])}{demo_tag})</span></div>
                            <div style="font-size:0.86rem;color:#334E68;margin-top:0.15rem;">→ {safe_html(p['pending_task'])}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    # Add new application form
    with st.expander("➕ Add Another Scheme to Your Tracker"):
        available_codes = [s["code"] for s in ALL_SCHEMES]
        with st.form("add_tracker_form"):
            ac1, ac2, ac3 = st.columns([2, 1, 1])
            with ac1:
                new_code = st.selectbox(
                    "Scheme",
                    options=available_codes,
                    format_func=lambda c: SCHEMES_BY_CODE[c]["short_name"],
                )
            with ac2:
                new_status = st.selectbox("Initial Status", APPLICATION_STATUSES, index=0)
            with ac3:
                new_priority = st.selectbox("Priority", ["High", "Medium", "Low"], index=1)
            new_task = st.text_input("Next Pending Task", placeholder="e.g., Gather Aadhaar & Ration Card photocopies")
            new_notes = st.text_input("Notes (Optional)", placeholder="e.g., Verify on official portal before visit")
            if st.form_submit_button("Add to Application Tracker", type="primary"):
                sc = SCHEMES_BY_CODE[new_code]
                ok, msg = db.add_application(
                    scheme_code=new_code,
                    scheme_name=sc["short_name"],
                    status=new_status,
                    progress_pct=STATUS_PROGRESS_MAP.get(new_status, 15),
                    priority=new_priority,
                    pending_task=new_task or sc["application_steps"][0],
                    notes=new_notes,
                    is_demo=False,
                )
                st.success(msg) if ok else st.warning(msg)
                if ok:
                    st.rerun()

    render_section_head("Tracked Applications & History", "Filter, update status, log notes, or remove entries.")
    filt_status = st.selectbox("Filter by Status", ["All"] + APPLICATION_STATUSES)
    shown_apps = [a for a in apps if filt_status == "All" or a["status"] == filt_status]

    if not shown_apps:
        st.info("No applications match this status filter.")
    else:
        for app in shown_apps:
            bg, fg = STATUS_COLOR_MAP.get(app["status"], ("#F1F5F9", "#475569"))
            demo_pill = '<span class="hs-badge hs-badge-amber">Sample Demo Data</span>' if app["is_demo"] else '<span class="hs-badge hs-badge-blue">User Added</span>'
            with st.container(border=True):
                c1, c2 = st.columns([3.2, 1.3])
                with c1:
                    st.markdown(
                        f"""
                        <span class="hs-badge" style="background:{bg};color:{fg};border:1px solid {fg}33;">{safe_html(app['status'])}</span>
                        {demo_pill}
                        <span class="hs-badge hs-badge-slate">Priority: {safe_html(app['priority'])}</span>
                        <div class="hs-card-title" style="font-size:1.12rem;">{safe_html(app['scheme_name'])}</div>
                        <div style="font-size:0.82rem;color:#526B82;">Reference ID: <code>{safe_html(app['reference_id'])}</code> · Started: {safe_html(app['applied_on'])} · Updated: {safe_html(app['updated_at'])}</div>
                        """,
                        unsafe_allow_html=True,
                    )
                with c2:
                    st.progress(app["progress_pct"] / 100.0, text=f"{app['progress_pct']}% progress")

                st.markdown(f"**Pending Task:** {app['pending_task']}")
                if app["notes"]:
                    st.caption(f"Notes: {app['notes']}")

                u_exp, h_exp = st.tabs(["Update Status & Notes", "Application History"])
                with u_exp:
                    with st.form(f"upd_app_{app['id']}"):
                        u1, u2, u3 = st.columns(3)
                        with u1:
                            u_status = st.selectbox(
                                "Status",
                                APPLICATION_STATUSES,
                                index=APPLICATION_STATUSES.index(app["status"]) if app["status"] in APPLICATION_STATUSES else 0,
                                key=f"st_{app['id']}",
                            )
                        with u2:
                            u_priority = st.selectbox(
                                "Priority",
                                ["High", "Medium", "Low"],
                                index=["High", "Medium", "Low"].index(app["priority"]) if app["priority"] in ["High", "Medium", "Low"] else 1,
                                key=f"pr_{app['id']}",
                            )
                        with u3:
                            u_prog = st.slider("Progress (%)", 0, 100, int(app["progress_pct"]), key=f"pg_{app['id']}")
                        u_task = st.text_input("Pending Task", value=app["pending_task"], key=f"tk_{app['id']}")
                        u_notes = st.text_input("Notes", value=app["notes"], key=f"nt_{app['id']}")
                        u_log = st.text_input("History Log Message (Optional)", placeholder="e.g., Completed e-KYC at CSC center", key=f"lg_{app['id']}")
                        ub1, ub2 = st.columns([1.2, 1.0])
                        with ub1:
                            save_upd = st.form_submit_button("Save Update", type="primary", width="stretch")
                        if save_upd:
                            db.update_application(
                                application_id=app["id"],
                                status=u_status,
                                progress_pct=u_prog,
                                priority=u_priority,
                                pending_task=u_task,
                                notes=u_notes,
                                history_note=u_log,
                            )
                            st.success("Application updated!")
                            st.rerun()
                    b_doc, b_del = st.columns([1.4, 1.0])
                    with b_doc:
                        if st.button("Open Document Checklist", key=f"trk_doc_{app['id']}", width="stretch"):
                            navigate_to("Document Assistant", checklist_scheme_code=app["scheme_code"])
                    with b_del:
                        if st.button("Remove Entry", key=f"trk_del_{app['id']}", width="stretch"):
                            db.delete_application(app["id"])
                            st.rerun()

                with h_exp:
                    hist = db.get_application_history(app["id"])
                    if not hist:
                        st.caption("No history recorded yet.")
                    else:
                        for h in hist:
                            st.markdown(
                                f"""
                                <div class="hs-timeline-item">
                                    <div class="hs-timeline-meta">{safe_html(h['created_at'])} · <strong>{safe_html(h['status'])}</strong></div>
                                    <div class="hs-timeline-body">{safe_html(h['note'])}</div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

# ---------------------------------------------------------------------------
# PAGE 7: EMERGENCY & OFFICIAL LINKS
# ---------------------------------------------------------------------------
elif selected_page == "Emergency & Official Links":
    render_section_head(
        "Emergency Help & Official Government Resources",
        "Keep these verified toll-free Indian health helplines and official .gov.in portals handy.",
    )

    st.markdown(
        """
        <div class="hs-notice hs-notice-red">
            <strong>🚨 Medical Emergency?</strong> Do not wait for scheme paperwork in a life-threatening emergency.
            Dial <strong>112</strong> (National Emergency Response) or <strong>108</strong> (Emergency Ambulance) immediately,
            or go to the nearest hospital emergency department.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Helpline Cards
    for start in range(0, len(EMERGENCY_HELPLINES), 3):
        cols = st.columns(3)
        for idx, hp in enumerate(EMERGENCY_HELPLINES[start : start + 3]):
            with cols[idx]:
                cls_extra = hp["accent"] if hp["accent"] in ("danger", "green") else ""
                st.markdown(
                    f"""
                    <div class="hs-helpline {cls_extra}" style="margin-bottom:0.8rem;">
                        <span class="hs-badge hs-badge-slate">{safe_html(hp['availability'])}</span>
                        <div class="hs-helpline-num">{safe_html(hp['number'])}</div>
                        <div class="hs-card-title" style="font-size:0.98rem;">{safe_html(hp['title'])}</div>
                        <p class="hs-card-text">{safe_html(hp['desc'])}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    render_section_head(
        "Verified Official Government Portals",
        "Always check eligibility, download cards, and submit e-KYC only through official websites.",
    )
    portal_cat = st.selectbox(
        "Filter Portals by Category",
        ["All"] + sorted({p["category"] for p in OFFICIAL_PORTALS}),
    )
    shown_portals = [p for p in OFFICIAL_PORTALS if portal_cat == "All" or p["category"] == portal_cat]
    for start in range(0, len(shown_portals), 2):
        cols = st.columns(2)
        for idx, portal in enumerate(shown_portals[start : start + 2]):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(
                        f"""
                        <span class="hs-badge hs-badge-blue">{safe_html(portal['category'])}</span>
                        <div class="hs-card-title">{safe_html(portal['name'])}</div>
                        <p class="hs-card-text" style="margin-bottom:0.65rem;">{safe_html(portal['description'])}</p>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.link_button(f"Visit {portal['url'].replace('https://', '')} ↗", portal["url"], width="stretch")

    render_section_head("Privacy & Safety Tips", "How to protect your personal health and identity information.")
    pv1, pv2 = st.columns(2)
    with pv1:
        st.markdown(
            """
            <div class="hs-card hs-card-green">
                <div class="hs-card-title">How This App Handles Your Data</div>
                <ul style="font-size:0.9rem;color:#334E68;padding-left:1.2rem;margin:0;">
                    <li>Your profile, document checklists, chat messages, and tracking entries are stored locally in <code>health_navigator.db</code> (SQLite).</li>
                    <li>No personal information is transmitted to external AI APIs or third-party trackers.</li>
                    <li>You can clear your saved profile anytime from <strong>My Profile &amp; Eligibility</strong>.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with pv2:
        st.markdown(
            """
            <div class="hs-card hs-card-blue">
                <div class="hs-card-title">Avoiding Fraud When Applying</div>
                <ul style="font-size:0.9rem;color:#334E68;padding-left:1.2rem;margin:0;">
                    <li>Never share Aadhaar OTPs with unknown callers or unofficial WhatsApp messages.</li>
                    <li>Verify URLs end in <code>.gov.in</code> (or officially listed state domains like <code>cmchistn.com</code>).</li>
                    <li>Use authorized hospital <strong>Ayushman Mitra / Arogya Mitra</strong> desks or CSCs for free/official assistance.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

render_footer()
