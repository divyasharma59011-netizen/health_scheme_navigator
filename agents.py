"""AI agents for eligibility assessment, conversational guidance, and document tips."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from utils import format_inr

ESTIMATION_DISCLAIMER = (
    "Estimated Assessment Only: These results are generated based on the information you entered "
    "and verified public scheme guidelines. They do not guarantee enrollment or approval. Final "
    "eligibility is determined exclusively by official government verification."
)


class EligibilityAgent:
    """Rule-based + weighted scoring AI engine to match citizens with health schemes."""

    def __init__(self, schemes: List[Dict[str, Any]]) -> None:
        self.schemes = schemes

    def assess(self, profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze user profile and return ranked scheme matches with clear explanations."""
        age = int(profile.get("age", 30))
        gender = str(profile.get("gender", ""))
        state = str(profile.get("state", ""))
        income = float(profile.get("annual_income", 0))
        occupation = str(profile.get("occupation", ""))
        ration = str(profile.get("ration_card_type", ""))
        insurance = str(profile.get("existing_insurance", ""))
        needs = [n.lower() for n in profile.get("health_requirements", [])]

        has_vulnerable_ration = any(
            k in ration for k in ["AAY", "BPL", "PHH", "Yellow", "Orange", "Food Security"]
        )
        has_any_ration = "None" not in ration and "Applied" not in ration
        is_govt_employee = "Government Employee" in occupation or "CGHS" in insurance
        is_unorganized = any(
            k in occupation for k in ["Farmer", "Daily Wage", "Unorganized", "Domestic"]
        )
        wants_maternity = any("maternity" in n or "newborn" in n for n in needs)
        wants_medicines = any("medicine" in n or "chronic" in n for n in needs)
        wants_abha = any("digital" in n or "abha" in n for n in needs)
        wants_hosp = any(k in n for n in needs for k in ["hospitalization", "surgery", "critical", "accidental"])

        results: List[Dict[str, Any]] = []

        for s in self.schemes:
            code = s["code"]
            score = 0
            reasons: List[str] = []
            caveats: List[str] = []

            if code == "pmjay":
                if age >= 70:
                    score = 96
                    reasons.append(
                        f"You are {age} years old. All Indian senior citizens aged 70+ qualify universally for PM-JAY (Ayushman Vay Vandana Card), regardless of income."
                    )
                    if has_vulnerable_ration or income <= 250000:
                        reasons.append(
                            "If your family is already covered under PM-JAY, 70+ members get an additional top-up cover of up to ₹5 lakh."
                        )
                    caveats.append("Register specifically for the Ayushman Vay Vandana Card using Aadhaar date-of-birth e-KYC.")
                else:
                    score = 35
                    if has_vulnerable_ration:
                        score += 34
                        reasons.append(
                            f"Your ration card status ({ration}) is commonly associated with priority/eligible family verification."
                        )
                    if income <= 180000:
                        score += 18
                        reasons.append(
                            f"Your reported annual family income ({format_inr(income)}) indicates potential economic vulnerability."
                        )
                    elif income <= 300000:
                        score += 8
                        reasons.append(
                            "Lower-to-moderate income families should verify their SECC 2011 or state-extended mapping."
                        )
                    if is_unorganized:
                        score += 8
                        reasons.append(
                            f"Your occupation ({occupation}) often aligns with PM-JAY rural/urban priority categories."
                        )
                    if wants_hosp:
                        score += 5
                        reasons.append("Matches your selected healthcare need for hospitalization or major surgery.")
                    if is_govt_employee:
                        score = min(score, 32)
                        caveats.append(
                            "Government employees/pensioners generally have dedicated schemes (CGHS/state medical schemes). Verify eligibility directly."
                        )
                    if not reasons:
                        reasons.append(
                            "Even without clear BPL indicators here, it is worth checking your family record on beneficiary.nha.gov.in."
                        )
                    caveats.append("Final PM-JAY eligibility depends on SECC 2011 database listing or state convergence rules.")

            elif code == "abha":
                score = 92 if wants_abha else 86
                reasons.append("ABHA Health ID is voluntary and open to all Indian citizens with no income, age, or state restriction.")
                if wants_abha:
                    reasons.append("Directly matches your interest in digital health records and faster hospital registration.")
                reasons.append("Helps link prescriptions, lab reports, and insurance records safely with your consent.")
                caveats.append("Important: ABHA is a digital health identity, NOT an insurance policy that pays hospital bills.")

            elif code == "rsby":
                score = 28 if (has_vulnerable_ration or income <= 200000) else 15
                reasons.append("Included for awareness: RSBY has been officially discontinued and subsumed into Ayushman Bharat PM-JAY.")
                if has_vulnerable_ration:
                    reasons.append("If your family previously held an RSBY smart card, check your migrated ₹5 lakh coverage under PM-JAY.")
                caveats.append("Old RSBY smart cards are no longer active for fresh claims. Apply/verify under PM-JAY instead.")

            elif code == "jsy":
                if gender == "Female" and 18 <= age <= 45:
                    score = 52
                    reasons.append("Applies to pregnant women delivering in government or accredited private health facilities.")
                    if wants_maternity:
                        score += 36
                        reasons.append("Directly matches your selected need for maternity and newborn care.")
                    if has_vulnerable_ration or income <= 250000:
                        score += 10
                        reasons.append("BPL/priority families qualify across both Low Performing States and High Performing States.")
                    caveats.append("Cash assistance amounts vary by state (LPS vs. HPS) and rural/urban area. Register with your local ANM/ASHA worker.")
                elif wants_maternity:
                    score = 68
                    reasons.append("Since you selected maternity & newborn care, JSY may be relevant for an expectant mother in your family.")
                    caveats.append("JSY benefits specifically cover pregnant women delivering at government or accredited private facilities.")
                else:
                    score = 12
                    reasons.append("Specifically designed for pregnant women promoting safe institutional delivery.")
                    caveats.append("Not applicable unless a family member is expecting.")

            elif code == "pmbjp":
                score = 88 if wants_medicines else 74
                reasons.append("Open to every Indian citizen with no income, age, state, or ration card requirement.")
                if wants_medicines:
                    reasons.append("Directly matches your need for affordable medicines / chronic disease management (50%–90% savings on generic medicines).")
                else:
                    reasons.append("Helpful for reducing day-to-day prescription medicine costs at Janaushadhi Kendras.")
                caveats.append("Carry a doctor's prescription when purchasing prescription-only medicines.")

            elif s["level"] == "State":
                is_same_state = s["state_scope"].lower() == state.lower()
                if not is_same_state:
                    score = 8
                    reasons.append(f"This scheme is exclusively for residents of {s['state_scope']} (your profile lists {state}).")
                    caveats.append("Switch your state in My Profile if you hold valid residency/ration credentials in this state.")
                else:
                    # Matching resident state!
                    score = 58
                    reasons.append(f"Matches your selected state of residence ({state}).")

                    if code == "mh_mjpjay":
                        if has_any_ration:
                            score += 28
                            reasons.append(f"Maharashtra MJPJAY has expanded to cover Yellow, Orange, AAY, Annapurna, and White ration card holders ({ration}).")
                        if wants_hosp:
                            score += 10
                            reasons.append("Covers thousands of surgical and hospitalization packages up to ₹5 lakh/year.")
                        caveats.append("Verify your active ration card category with the hospital Arogya Mitra desk.")

                    elif code == "tn_cmchis":
                        if income <= 250000:
                            score += 28
                            reasons.append(f"Your annual income ({format_inr(income)}) is within the ₹2,50,000 revised state ceiling cited for CMCHIS.")
                        elif income <= 300000:
                            score += 10
                            caveats.append("Your income is slightly above the cited ₹2,50,000 ceiling; confirm current rules at the District Kiosk.")
                        else:
                            score -= 18
                            caveats.append(f"Reported income ({format_inr(income)}) exceeds the cited ₹2,50,000 annual income ceiling.")
                        if has_any_ration:
                            score += 8
                            reasons.append("You have a ration card, which is mandatory to prove family composition in Tamil Nadu.")
                        if wants_hosp:
                            score += 5

                    elif code == "rj_maa":
                        if has_vulnerable_ration or "Farmer" in occupation or income <= 200000:
                            score += 30
                            reasons.append("You may qualify under the Free Category (NFSA / SECC / small or marginal farmer—subject to verification).")
                        elif not is_govt_employee:
                            score += 24
                            reasons.append("Even outside free categories, other non-government-employee residents of Rajasthan can enroll at ₹850/year.")
                        if wants_hosp:
                            score += 8
                            reasons.append("Offers up to ₹25 lakh hospitalization + ₹10 lakh accident coverage.")
                        caveats.append("A valid Jan Aadhaar Card is mandatory for Rajasthan MAA registration.")

                    elif code == "ts_aarogyasri":
                        if has_vulnerable_ration or income <= 250000:
                            score += 30
                            reasons.append("BPL families with a valid Telangana Food Security Card may qualify for up to ₹10 lakh/year cover.")
                        else:
                            score -= 10
                            caveats.append("Primarily targets BPL families holding a valid Food Security Card.")

                    elif code == "gj_pmjay_ma":
                        if has_vulnerable_ration or income <= 400000 or age >= 70:
                            score += 26
                            reasons.append("Gujarat residents under BPL, SECC, MA/MAV income groups, or 70+ senior category may qualify for up to ₹10 lakh/year.")
                        caveats.append("Confirm your household listing and income certificate requirements on beneficiary.nha.gov.in.")

                    elif code == "ka_abark":
                        if has_vulnerable_ration:
                            score += 28
                            reasons.append("BPL / AB-PM-JAY eligible residents in Karnataka receive cashless treatment up to ₹5 lakh/year.")
                        else:
                            score += 14
                            reasons.append("General (APL) residents in Karnataka may still access tiered subsidized packages under AB-ArK.")
                        caveats.append("Carry your Aadhaar and Karnataka Ration Card to confirm your beneficiary tier.")

                    elif code in ("wb_ss", "kl_kasp"):
                        if has_vulnerable_ration or code == "wb_ss":
                            score += 22
                            reasons.append(f"Eligible {state} households can receive up to ₹5 lakh/year cashless coverage.")
                        caveats.append(f"Verify your family listing on the official portal ({s['portal_label']}).")

            # Existing insurance note for cashless hospitalization schemes
            if s["max_coverage_num"] >= 500000 and insurance not in ("None", "Not Sure", ""):
                if code != "pmjay" or age < 70:
                    caveats.append(f"You noted existing coverage ({insurance}). Government schemes can still be checked, though coordination rules vary.")

            score = max(0, min(98, int(round(score))))
            if code == "rsby":
                tier = "Legacy / Merged"
            elif s["level"] == "State" and s["state_scope"].lower() != state.lower():
                tier = "Other State"
            elif score >= 80:
                tier = "High Match"
            elif score >= 55:
                tier = "Likely Eligible"
            elif score >= 30:
                tier = "Verify Manually"
            else:
                tier = "Low Match"

            results.append(
                {
                    "scheme": s,
                    "score": score,
                    "tier": tier,
                    "reasons": reasons,
                    "caveats": caveats,
                    "next_step": s["application_steps"][0] if s["application_steps"] else "Visit official portal.",
                }
            )

        # Sort: High Match first, then other-state schemes at the bottom
        tier_rank = {
            "High Match": 0,
            "Likely Eligible": 1,
            "Verify Manually": 2,
            "Legacy / Merged": 3,
            "Low Match": 4,
            "Other State": 5,
        }
        results.sort(key=lambda r: (tier_rank.get(r["tier"], 9), -r["score"]))
        return results


class DocumentAssistantAgent:
    """Generates profile-aware document preparation tips for selected schemes."""

    @staticmethod
    def get_personalized_tips(scheme_code: str, profile: Optional[Dict[str, Any]]) -> List[str]:
        tips: List[str] = [
            "Keep both clear physical photocopies and digital scans (PDF/JPG) on your phone.",
            "Ensure names and dates of birth match across Aadhaar and Ration/Family Cards to avoid verification delays.",
        ]
        if not profile:
            tips.append("Save your profile in 'My Profile & Eligibility' to unlock personalized document tips.")
            return tips

        age = int(profile.get("age", 30))
        state = profile.get("state", "")
        ration = profile.get("ration_card_type", "")

        if scheme_code == "pmjay" and age >= 70:
            tips.insert(
                0,
                f"Senior Citizen Priority (Age {age}): Make sure your Aadhaar clearly shows your date of birth so you can complete Ayushman Vay Vandana Card e-KYC.",
            )
        if scheme_code == "rj_maa" and state == "Rajasthan":
            tips.insert(0, "Rajasthan tip: Keep your Jan Aadhaar Card updated with every family member before applying via SSO or e-Mitra.")
        if scheme_code == "tn_cmchis" and state == "Tamil Nadu":
            tips.insert(0, "Tamil Nadu tip: Obtain an updated Income Certificate from your VAO/revenue authority before visiting the District Kiosk.")
        if scheme_code == "ts_aarogyasri" and state == "Telangana":
            tips.insert(0, "Telangana tip: Carry your active Food Security Card along with Aadhaar when meeting the Aarogyamitra desk.")
        if "None" in ration or "Applied" in ration:
            if scheme_code in ("pmjay", "mh_mjpjay", "tn_cmchis", "ts_aarogyasri", "ka_abark", "gj_pmjay_ma"):
                tips.append(
                    "Note: You indicated you do not currently have a ration card (or it is pending). Consider checking with your local Food & Civil Supplies office or CSC, as many schemes use it for family verification."
                )
        return tips


class SchemeChatbotAgent:
    """Interactive local AI assistant powered by verified scheme knowledge and user profile."""

    def __init__(self, schemes: List[Dict[str, Any]]) -> None:
        self.schemes = schemes
        self.by_code = {s["code"]: s for s in schemes}
        self.eligibility_agent = EligibilityAgent(schemes)

    def _find_mentioned_schemes(self, text: str) -> List[Dict[str, Any]]:
        t = text.lower()
        alias_map = {
            "pmjay": ["pm-jay", "pmjay", "ayushman", "vay vandana", "70+", "70 years", "70 year", "senior"],
            "abha": ["abha", "abdm", "health id", "digital health", "14-digit", "14 digit", "health record"],
            "rsby": ["rsby", "rashtriya swasthya", "bima yojana", "smart card"],
            "jsy": ["jsy", "janani", "maternity", "pregnant", "pregnancy", "delivery", "mother", "newborn"],
            "pmbjp": ["pmbjp", "janaushadhi", "jan aushadhi", "generic medicine", "cheap medicine", "affordable medicine"],
            "mh_mjpjay": ["mjpjay", "jeevandayee", "maharashtra", "mahatma jyotirao"],
            "tn_cmchis": ["cmchis", "tamil nadu", "tamilnadu", "tn health"],
            "wb_ss": ["swasthya sathi", "west bengal", "bengal"],
            "kl_kasp": ["kasp", "karunya", "kerala"],
            "ts_aarogyasri": ["aarogyasri", "telangana", "rajiv aarogyasri"],
            "rj_maa": ["maa yojana", "chiranjeevi", "rajasthan", "jan aadhaar"],
            "gj_pmjay_ma": ["pmjay-ma", "mukhyamantri amrutum", "gujarat", "ma vatsalya"],
            "ka_abark": ["ab-ark", "arogya karnataka", "karnataka", "sast"],
        }
        matched: List[Dict[str, Any]] = []
        for code, aliases in alias_map.items():
            if any(a in t for a in aliases) and code in self.by_code:
                matched.append(self.by_code[code])
        return matched

    def respond(
        self,
        user_message: str,
        profile: Optional[Dict[str, Any]] = None,
        tracked_apps: Optional[List[Dict[str, Any]]] = None,
    ) -> Tuple[str, List[str]]:
        """Return (assistant_markdown_reply, list_of_suggested_scheme_codes)."""
        msg = (user_message or "").strip()
        low = msg.lower()

        if not msg:
            return "Please type a question about any Indian government health scheme, eligibility, documents, or application steps.", []

        # 1. Greetings
        if re.fullmatch(r"(hi|hello|hey|namaste|good morning|good afternoon|good evening)[!. ]*", low):
            name_part = f" {profile['name']}" if profile and profile.get("name") else ""
            return (
                f"Namaste{name_part}! How can I help you today? You can ask me:\n"
                "- *\"Am I eligible for PM-JAY?\"*\n"
                "- *\"What documents do I need for ABHA Health ID?\"*\n"
                "- *\"What happened to RSBY?\"*\n"
                "- *\"Tell me about health schemes in Maharashtra / Tamil Nadu / Rajasthan\"*\n"
                "- *\"How can I save on medicines?\"*\n"
                "- *\"Emergency helpline numbers\"*",
                ["pmjay", "abha"],
            )

        # 2. Emergency / helpline intent
        if any(k in low for k in ["emergency", "ambulance", "helpline", "108", "112", "104", "14555", "phone number", "call"]):
            return (
                "### Emergency & Official Health Helplines (India)\n\n"
                "If this is a **medical emergency**, please call immediately:\n"
                "- **112** — National Emergency Response System (Police / Fire / Ambulance, 24×7 Toll-Free)\n"
                "- **108** — Emergency Medical Ambulance Services (24×7 across most states)\n"
                "- **104** — Non-Emergency Health Advice & Hospital Info Helpline\n\n"
                "**Official Scheme Support Numbers:**\n"
                "- **14555** (or 1800-111-565) — Ayushman Bharat PM-JAY (24×7)\n"
                "- **1800-11-4477** (or 14477) — ABHA / ABDM Digital Health ID\n"
                "- **155388 / 1800-233-2200** — Maharashtra MJPJAY\n"
                "- **1800-425-3993** — Tamil Nadu CMCHIS\n\n"
                "You can also visit the **Emergency & Official Links** page in the sidebar for the full directory.",
                ["pmjay", "abha"],
            )

        # 3. Application tracking status intent
        if any(k in low for k in ["track", "status", "my application", "pending task"]):
            if tracked_apps:
                lines = ["### Your Tracked Applications *(Sample / Demo Data)*\n"]
                codes = []
                for app in tracked_apps[:6]:
                    lines.append(
                        f"- **{app['scheme_name']}** — Status: `{app['status']}` ({app['progress_pct']}%) | Next: {app['pending_task']}"
                    )
                    codes.append(app["scheme_code"])
                lines.append("\nOpen **Application Tracker** in the sidebar to update statuses, notes, or view history.")
                return "\n".join(lines), codes
            return (
                "You don't have any applications in your tracker yet. Go to **Explore Schemes** or "
                "**My Profile & Eligibility** and click **Add to Tracker** on any scheme.",
                ["pmjay"],
            )

        # 4. Mentioned scheme(s)
        mentioned = self._find_mentioned_schemes(low)
        asks_docs = any(k in low for k in ["document", "docs", "paper", "card needed", "proof", "id needed", "kyc"])
        asks_apply = any(k in low for k in ["how to apply", "apply", "register", "procedure", "steps", "portal", "link", "website", "enroll"])
        asks_elig = any(k in low for k in ["eligible", "eligibility", "qualify", "can i get", "am i", "criteria", "income limit", "who can"])

        # Direct eligibility check across profile
        if asks_elig and not mentioned:
            if not profile:
                return (
                    "I'd be happy to check your **estimated eligibility**! Please fill out and save your details "
                    "in the **My Profile & Eligibility** page first (age, state, annual income, ration card, and healthcare needs).\n\n"
                    "Meanwhile, here are two schemes open broadly:\n"
                    "- **ABHA Health ID** — free digital health ID for all Indian citizens.\n"
                    "- **Janaushadhi (PMBJP)** — 50%–90% lower-cost generic medicines for everyone.\n"
                    "- **PM-JAY Vay Vandana** — all senior citizens aged **70+** regardless of income.",
                    ["pmjay", "abha", "pmbjp"],
                )
            results = self.eligibility_agent.assess(profile)
            top = [r for r in results if r["tier"] in ("High Match", "Likely Eligible")][:4]
            if not top:
                top = results[:3]
            lines = [
                f"### Estimated Scheme Matches for {profile['name']} ({profile['state']})\n",
            ]
            codes = []
            for r in top:
                s = r["scheme"]
                why = r["reasons"][0] if r["reasons"] else s["summary"]
                lines.append(f"- **{s['short_name']}** (*{r['tier']}* — {r['score']}%) : {why}")
                codes.append(s["code"])
            lines.append(
                "\n*Reminder: Eligibility shown here is estimated based on your profile. Final approval depends on official government verification.*"
            )
            return "\n".join(lines), codes

        # Detailed answer for specifically mentioned scheme(s)
        if mentioned:
            primary = mentioned[0]
            reply_parts = [f"### {primary['name']}"]
            reply_parts.append(f"**Status:** {primary['status_badge']} | **Coverage:** {primary['coverage_amount']}")

            if primary["code"] == "rsby":
                reply_parts.append(
                    "\n**Important Update:** Rashtriya Swasthya Bima Yojana (RSBY) has been officially "
                    "**discontinued and fully subsumed into Ayushman Bharat PM-JAY**. Old RSBY smart cards "
                    "are no longer active for fresh claims—eligible households were migrated to PM-JAY "
                    "(upgraded from ₹30,000 to **₹5,00,000/family/year** with no family size cap)."
                )
            else:
                reply_parts.append(f"\n{primary['description']}")

            if asks_docs:
                reply_parts.append("\n**Required Documents:**")
                for d in primary["documents"]:
                    tag = "Required" if d["mandatory"] else "Optional / Conditional"
                    reply_parts.append(f"- **{d['name']}** (*{tag}*) — {d['desc']}")
            elif asks_apply:
                reply_parts.append("\n**Step-by-Step Application Procedure:**")
                for idx, step in enumerate(primary["application_steps"], start=1):
                    reply_parts.append(f"{idx}. {step}")
            elif asks_elig:
                reply_parts.append("\n**Eligibility Criteria:**")
                for item in primary["eligibility"]:
                    reply_parts.append(f"- {item}")
                if profile:
                    match = next(
                        (r for r in self.eligibility_agent.assess(profile) if r["scheme"]["code"] == primary["code"]),
                        None,
                    )
                    if match:
                        reply_parts.append(
                            f"\n**Your Profile Estimate:** *{match['tier']}* ({match['score']}%) — {match['reasons'][0]}"
                        )
            else:
                reply_parts.append("\n**Key Benefits:**")
                for b in primary["benefits"][:4]:
                    reply_parts.append(f"- {b}")
                reply_parts.append("\n**Documents Needed:** " + ", ".join(d["name"] for d in primary["documents"][:4]))
                reply_parts.append("\n**First Step:** " + primary["application_steps"][0])

            reply_parts.append(
                f"\n**Official Website:** [{primary['portal_label']}]({primary['official_url']}) | **Helpline:** {primary['helpline']}"
            )
            reply_parts.append(
                "\n*Note: Final eligibility and approval always depend on official government verification.*"
            )
            codes = [m["code"] for m in mentioned[:3]]
            if primary["code"] == "rsby" and "pmjay" not in codes:
                codes.insert(0, "pmjay")
            return "\n".join(reply_parts), codes

        # 5. Requirement-based / fuzzy search fallback
        tokens = [w for w in re.findall(r"[a-z0-9]+", low) if len(w) > 2]
        scored: List[Tuple[int, Dict[str, Any]]] = []
        for s in self.schemes:
            haystack = " ".join(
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
            pts = sum(1 for tok in tokens if tok in haystack)
            if pts > 0:
                scored.append((pts, s))
        scored.sort(key=lambda pair: pair[0], reverse=True)

        if scored:
            top_schemes = [s for _, s in scored[:3]]
            lines = ["Here are the most relevant government health schemes for your question:\n"]
            for s in top_schemes:
                lines.append(f"- **{s['short_name']}** ({s['level']} · {s['coverage_amount']}) — {s['summary']}")
            lines.append(
                "\nAsk me specifically about **eligibility**, **documents**, or **how to apply** for any of these, "
                "or open **My Profile & Eligibility** for a personalized check. *(I cannot diagnose medical conditions—please consult a qualified doctor or call 108/112 in an emergency.)*"
            )
            return "\n".join(lines), [s["code"] for s in top_schemes]

        return (
            "I didn't find an exact match for that question. Try asking about:\n"
            "- **Ayushman Bharat PM-JAY** or the **70+ Vay Vandana Card**\n"
            "- **ABHA Health ID** (digital health records)\n"
            "- **RSBY** (merged into PM-JAY)\n"
            "- **Janani Suraksha Yojana (JSY)** for maternity care\n"
            "- **Janaushadhi (PMBJP)** for affordable generic medicines\n"
            "- **State Schemes** (Maharashtra, Tamil Nadu, West Bengal, Kerala, Telangana, Rajasthan, Gujarat, Karnataka)\n"
            "- **Emergency helplines** (112, 108, 104, 14555)",
            ["pmjay", "abha", "pmbjp"],
        )
