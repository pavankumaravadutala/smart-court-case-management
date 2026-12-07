import streamlit as st
from datetime import datetime
from pathlib import Path
import uuid

from services.storage import (
    USERS, visible_cases, save_case,
    load_messages, add_message,
    can_delete_case, delete_case
)
from services.document import (
    extract_pdf_bytes, clean_text, split_sentences
)
from services.classification import classify_case
from services.summary import textrank_summary, structured_summary
from services.analysis import (
    extract_dates,
    estimate_hearing_duration,
    assess_priority,
    assess_impact,
    readiness_check,
    adjournment_risk,
    extract_case_metadata
)
from services.report import make_report


# ==========================================================
# APPLICATION CONFIGURATION
# ==========================================================

ROOT = Path(__file__).resolve().parent
UPLOADS = ROOT / "data" / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="AI Smart Court",
    page_icon="⚖️",
    layout="wide"
)


# ==========================================================
# PROFESSIONAL LIGHT BEIGE + LIGHT BROWN THEME
# ==========================================================

st.markdown("""
<style>

/* ---------- Theme tokens ---------- */
:root {
    --bg: #FBF8F3;          /* page background (warm off-white) */
    --beige: #F1E7DA;       /* sidebar / soft panels */
    --beige-deep: #E8D9C5;  /* hover / header band */
    --light-brown: #DCC7B0; /* accents */
    --border: #D2BEA5;      /* borders */
    --brown: #8B5E3C;       /* buttons (white text = 5.6:1 contrast) */
    --brown-dark: #6B4529;  /* hover / selected */
    --text: #2B1D12;        /* main text: very dark brown (13:1 on bg) */
    --text-soft: #5A4430;   /* captions / labels (8:1 on bg) */
    --white: #FFFFFF;

    --font-body: "Segoe UI", "Helvetica Neue", Roboto, Arial, sans-serif;
    --font-head: Georgia, "Times New Roman", Times, serif;
}

/* ---------- Base ---------- */
html { font-size: 17px; }

.stApp {
    background-color: var(--bg);
    color: var(--text);
    font-family: var(--font-body);
}

.stApp p, .stApp li, .stApp label, .stApp td, .stApp th,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stWidgetLabel"] p {
    color: var(--text) !important;
    font-family: var(--font-body);
    line-height: 1.55;
}

h1, h2, h3, h4, h5, h6,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
    color: var(--text) !important;
    font-family: var(--font-head) !important;
    font-weight: 700 !important;
    letter-spacing: 0.1px;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
.stCaption {
    color: var(--text-soft) !important;
    opacity: 1 !important;
    font-size: 0.9rem !important;
}

[data-testid="stWidgetLabel"] p {
    font-weight: 600 !important;
    font-size: 0.98rem !important;
}

.block-container {
    max-width: 1400px;
    padding-top: 1.7rem;
    padding-bottom: 2rem;
}

/* Top bar */
[data-testid="stHeader"] {
    background-color: var(--bg) !important;
}
[data-testid="stHeader"] * { color: var(--text) !important; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background-color: var(--beige) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] div[role="radiogroup"] p {
    color: var(--text) !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 6px 8px;
    border-radius: 8px;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: var(--beige-deep);
}
section[data-testid="stSidebar"] hr { border-color: var(--border) !important; }

/* ---------- Hero header ---------- */
.hero {
    background: linear-gradient(110deg, #EBDCC8, #DCC7B0);
    padding: 26px 32px;
    border: 1px solid var(--border);
    border-left: 6px solid var(--brown);
    border-radius: 12px;
    margin-bottom: 18px;
}
.hero h1 {
    color: var(--text) !important;
    font-family: var(--font-head) !important;
    font-size: 2rem;
    margin: 0;
    padding: 0;
}
.hero p {
    color: var(--text) !important;
    font-size: 1.05rem;
    margin: 8px 0 0 0;
}

/* ---------- Metric cards ---------- */
div[data-testid="stMetric"] {
    background-color: var(--white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 2px 8px rgba(90, 60, 30, 0.07);
}
div[data-testid="stMetric"] [data-testid="stMetricLabel"],
div[data-testid="stMetric"] [data-testid="stMetricLabel"] p {
    color: var(--text-soft) !important;
    font-weight: 600 !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricValue"] div {
    color: var(--text) !important;
    font-family: var(--font-head) !important;
    font-weight: 700 !important;
}

/* ---------- Buttons ---------- */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button,
[data-testid="stFileUploader"] button {
    background-color: var(--brown) !important;
    color: var(--white) !important;
    border: 1px solid var(--brown-dark) !important;
    border-radius: 8px !important;
    font-family: var(--font-body) !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    padding: 8px 18px;
    transition: background-color 0.15s ease;
}
.stButton > button p,
.stFormSubmitButton > button p,
.stDownloadButton > button p,
[data-testid="stFileUploader"] button span {
    color: var(--white) !important;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFileUploader"] button:hover {
    background-color: var(--brown-dark) !important;
    border-color: var(--brown-dark) !important;
    color: var(--white) !important;
}

/* ---------- Inputs ---------- */
.stTextInput div[data-baseweb="input"],
.stTextArea div[data-baseweb="textarea"],
.stDateInput div[data-baseweb="input"],
.stNumberInput div[data-baseweb="input"],
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background-color: var(--white) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}
.stTextInput input,
.stTextArea textarea,
.stDateInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] div,
.stMultiSelect div[data-baseweb="select"] div {
    background-color: var(--white) !important;
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    font-family: var(--font-body) !important;
    font-size: 1rem !important;
}
.stTextInput input::placeholder,
.stTextArea textarea::placeholder,
.stDateInput input::placeholder {
    color: #8A7560 !important;
    -webkit-text-fill-color: #8A7560 !important;
    opacity: 1 !important;
}
.stTextInput div[data-baseweb="input"]:focus-within,
.stTextArea div[data-baseweb="textarea"]:focus-within,
.stDateInput div[data-baseweb="input"]:focus-within {
    border-color: var(--brown) !important;
    box-shadow: 0 0 0 2px rgba(139, 94, 60, 0.25) !important;
}
/* password eye icon stays visible */
.stTextInput button { background: transparent !important; border: none !important; }
.stTextInput button svg { fill: var(--text-soft) !important; color: var(--text-soft) !important; }

/* Select / date dropdown popups (rendered outside .stApp) */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
div[data-baseweb="menu"],
div[data-baseweb="calendar"] {
    background-color: var(--white) !important;
    color: var(--text) !important;
}
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] li div,
div[data-baseweb="popover"] [role="option"],
div[data-baseweb="calendar"] * {
    color: var(--text) !important;
    font-family: var(--font-body) !important;
}
div[data-baseweb="popover"] li:hover,
div[data-baseweb="popover"] [role="option"]:hover,
div[data-baseweb="popover"] [aria-selected="true"] {
    background-color: var(--beige) !important;
}

/* Forms */
div[data-testid="stForm"] {
    background-color: var(--white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px;
}

/* Checkbox / radio text */
.stCheckbox label, .stRadio label,
.stCheckbox label p, .stRadio label p {
    color: var(--text) !important;
    font-size: 1rem !important;
}

/* ---------- Tabs ---------- */
button[data-baseweb="tab"],
button[data-baseweb="tab"] p {
    color: var(--text-soft) !important;
    font-family: var(--font-body) !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
}
button[data-baseweb="tab"][aria-selected="true"],
button[data-baseweb="tab"][aria-selected="true"] p {
    color: var(--text) !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: var(--brown) !important;
    height: 3px !important;
}
div[data-baseweb="tab-border"] { background-color: var(--border) !important; }

/* ---------- Data tables ---------- */
div[data-testid="stDataFrame"] {
    background-color: var(--white);
    border: 1px solid var(--border);
    border-radius: 10px;
}

/* ---------- Expanders ---------- */
div[data-testid="stExpander"] {
    background-color: var(--white);
    border: 1px solid var(--border);
    border-radius: 10px;
}
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {
    color: var(--text) !important;
    font-weight: 600 !important;
}

/* Extracted text / code blocks */
.stText, pre, code,
[data-testid="stText"] {
    background-color: var(--white) !important;
    color: var(--text) !important;
}

/* ---------- Alerts (info / success / warning / error) ---------- */
div[data-testid="stAlert"],
div[data-testid="stAlert"] > div {
    background-color: #F6ECDD !important;
    border: 1px solid var(--border) !important;
    border-left: 5px solid var(--brown) !important;
    border-radius: 9px;
}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] li {
    color: var(--text) !important;
    font-size: 1rem;
}

/* ---------- File uploader ---------- */
div[data-testid="stFileUploader"] section,
div[data-testid="stFileUploaderDropzone"] {
    background-color: var(--white) !important;
    border: 2px dashed var(--brown) !important;
    border-radius: 10px;
}
div[data-testid="stFileUploader"] small,
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] p,
div[data-testid="stFileUploader"] div {
    color: var(--text) !important;
}
div[data-testid="stFileUploader"] button span { color: var(--white) !important; }

/* ---------- Dividers & scrollbars ---------- */
hr { border-color: var(--border) !important; }

/* Do not hide or restyle the password visibility button;
   Streamlit's native eye icon remains available. */

</style>
""", unsafe_allow_html=True)


# ==========================================================
# SESSION STATE
# ==========================================================

if "user" not in st.session_state:
    st.session_state.user = None


# ==========================================================
# LOGIN PAGE
# ==========================================================

def login():

    st.markdown("""
    <div class="hero">
        <h1>⚖️ AI-Powered Smart Court</h1>
        <p>Integrated Case Management and Judicial Assistance System</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([1.15, 0.85], gap="large")

    with left:

        st.markdown("## Welcome Back")
        st.write("Sign in to access your designated workspace.")

        with st.form("login_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            # Native password visibility eye icon is preserved.
            password = st.text_input(
                "Password",
                placeholder="Enter your password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Sign In",
                type="primary",
                use_container_width=True
            )

        if submitted:

            record = USERS.get(username.strip().lower())

            if record and record["password"] == password:

                st.session_state.user = {
                    "username": username.strip().lower(),
                    "role": record["role"],
                    "name": record["name"]
                }

                st.rerun()

            else:
                st.error("Invalid username or password.")

    with right:

        st.markdown("## Court Workspace")

        st.write(
            "A unified workspace for authorised court stakeholders."
        )

        st.markdown("""
        - Judicial case review
        - Advocate case preparation
        - Police investigation support
        - Victim case-status access
        - Court administration
        """)

        st.info(
            "Demo access only. Credentials are listed in README.md."
        )

        st.caption(
            "This is an academic prototype, not a production court system."
        )


# ==========================================================
# AUTHENTICATION CHECK
# ==========================================================

if not st.session_state.user:
    login()
    st.stop()


user = st.session_state.user
role = user["role"]
cases = visible_cases(user)


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.title("⚖️ Smart Court")

    st.caption(f"{user['name']} · {role}")

    st.divider()

    pages_by_role = {

        "Judge": [
            "Dashboard",
            "Upload & Analyse",
            "My Cases",
            "Hearings",
            "CourtConnect",
            "About & Limitations"
        ],

        "Advocate": [
            "Dashboard",
            "Upload & Analyse",
            "My Cases",
            "Hearings",
            "CourtConnect",
            "About & Limitations"
        ],

        "Police": [
            "Dashboard",
            "Upload & Analyse",
            "My Cases",
            "Hearings",
            "CourtConnect",
            "About & Limitations"
        ],

        "Victim": [
            "Dashboard",
            "My Cases",
            "Hearings",
            "CourtConnect",
            "About & Limitations"
        ],

        "Court Staff": [
            "Dashboard",
            "Upload & Analyse",
            "My Cases",
            "Hearings",
            "CourtConnect",
            "About & Limitations"
        ]
    }

    page = st.radio(
        "Workspace",
        pages_by_role.get(
            role,
            ["Dashboard", "My Cases", "About & Limitations"]
        )
    )

    st.divider()

    if st.button("Sign Out", use_container_width=True):

        st.session_state.user = None
        st.rerun()


# ==========================================================
# MAIN HEADER
# ==========================================================

st.markdown(
    f"""
    <div class="hero">
        <h1>{role} Workspace</h1>
        <p>AI-assisted case review · Human verification required</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# CASE ANALYSIS
# ==========================================================

def analyse(text, pages, case):

    cls = classify_case(text)
    sentences = split_sentences(text)
    summary = textrank_summary(sentences)

    return {

        "classification": cls,
        "sentences": sentences,
        "summary": summary,
        "structured_summary": structured_summary(sentences),
        "priority": assess_priority(text),
        "impact": assess_impact(text),
        "hearing": estimate_hearing_duration(text),
        "readiness": readiness_check(text, cls["primary"]),
        "adjournment": adjournment_risk(text),
        "dates": extract_dates(text),
        "metadata": extract_case_metadata(text)

    }


# ==========================================================
# CASE DETAILS
# ==========================================================

def show_case(case, allow_report=False):

    st.markdown(
        f"### {case.get('case_title', 'Untitled case')}"
    )

    st.caption(
        f"{case['case_id']} · "
        f"{case.get('case_number') or 'Case number not entered'} · "
        f"{case.get('court') or 'Court not entered'}"
    )

    if role == "Victim":

        st.info(
            f"Approved case status: {case.get('status', 'Status unavailable')} "
            f"| Next hearing: {case.get('next_hearing') or 'Not available'}"
        )

        return

    an = case.get("analysis", {})

    x1, x2, x3, x4 = st.columns(4)

    x1.metric(
        "Suggested category",
        an.get("classification", {}).get("primary", "—")
    )

    x2.metric(
        "Preparation attention",
        an.get("priority", {}).get("level", "—")
    )

    x3.metric(
        "Readiness indicator",
        f"{an.get('readiness', {}).get('score', 0)}%"
    )

    x4.metric(
        "Adjournment indicator",
        an.get("adjournment", {}).get("level", "—")
    )

    tabs = st.tabs([
        "Overview",
        "Summary",
        "Impact & Preparation",
        "Timeline & Evidence",
        "Original Text"
    ])

    with tabs[0]:

        st.markdown("#### Case Overview")

        st.write(
            "**Classification status:**",
            an.get("classification", {}).get("status")
        )

        st.write(
            "**Secondary categories:**",
            ", ".join(
                an.get("classification", {}).get("secondary", [])
            ) or "None identified"
        )

        st.write(
            "**Hearing duration:**",
            an.get("hearing", {}).get("estimated_duration")
        )

        st.caption(
            an.get("hearing", {}).get("note", "")
        )

        st.markdown("#### Preparation Reasons")

        for reason in an.get("priority", {}).get("reasons", []):
            st.write("•", reason)

    with tabs[1]:

        for heading, items in an.get(
            "structured_summary", {}
        ).items():

            st.markdown(f"#### {heading}")

            for item in items:
                st.write("•", item)

        st.caption(
            "Extractive/heuristic summary. "
            "Verify every sentence against the original PDF."
        )

    with tabs[2]:

        st.markdown("#### Impact Dimensions")

        for key, value in an.get("impact", {}).items():

            st.write(
                f"**{key}:** {value['level']} — "
                f"{', '.join(value['indicators']) or 'No indicator found'}"
            )

        st.markdown("#### Readiness Checklist")

        for item in an.get("readiness", {}).get("checks", []):

            symbol = (
                "✓ "
                if item["status"].startswith("Mentioned")
                else "○ "
            )

            st.write(
                symbol + item["item"] + " — " + item["status"]
            )

        st.caption(
            an.get("readiness", {}).get("note", "")
        )

        st.markdown("#### Adjournment Factors")

        for factor in an.get("adjournment", {}).get("factors", []):
            st.write("•", factor)

        st.caption(
            an.get("adjournment", {}).get("note", "")
        )

    with tabs[3]:

        dates = an.get("dates", [])

        if dates:

            st.dataframe(
                dates,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No supported numeric dates found.")

        st.info(
            "Evidence inconsistencies require cross-document comparison. "
            "This prototype displays extracted event context only."
        )

        st.warning(
            "Related-case and verified legal-precedent search "
            "are not configured."
        )

    with tabs[4]:

        with st.expander("View extracted text"):
            st.text(case.get("text", ""))

    if allow_report and an:

        pdf = make_report(case, an)

        st.download_button(
            "Download Case Intelligence PDF",
            data=pdf,
            file_name=f"{case['case_id']}_intelligence_report.pdf",
            mime="application/pdf"
        )


# ==========================================================
# DASHBOARD
# ==========================================================

if page == "Dashboard":

    st.subheader(f"Welcome, {user['name']}")

    total = len(cases)

    high = sum(
        1 for case in cases
        if case.get("analysis", {})
        .get("priority", {})
        .get("level") == "High attention"
    )

    listed = sum(
        1 for case in cases
        if case.get("next_hearing")
    )

    a, b, c, d = st.columns(4)

    a.metric("Accessible Cases", total)
    b.metric("High Attention", high)
    c.metric("Listed Hearings", listed)
    d.metric("Role", role)

    st.subheader("Recent Accessible Cases")

    if cases:

        st.dataframe(
            [
                {
                    "Case ID": case["case_id"],
                    "Title": case.get("case_title", ""),
                    "Category": case.get("category", ""),
                    "Next Hearing": case.get("next_hearing", ""),
                    "Status": case.get("status", "")
                }
                for case in cases
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No cases are currently assigned or shared "
            "with this demo account."
        )

    if role == "Judge":

        st.markdown("#### Judicial Review")

        st.write(
            "Review AI-assisted summaries, preparation indicators, "
            "impact dimensions, event timelines and hearing estimates. "
            "Final decisions remain with the judge."
        )

    elif role == "Advocate":

        st.markdown("#### Case Preparation")

        st.write(
            "Upload client PDFs, inspect summaries, important dates, "
            "evidence references and preparation checklists."
        )

    elif role == "Police":

        st.markdown("#### Investigation Workspace")

        st.write(
            "Review cases explicitly shared with the demo Police account."
        )

    elif role == "Victim":

        st.markdown("#### Case Status")

        st.write(
            "View approved case-status information and hearing updates."
        )

    elif role == "Court Staff":

        st.markdown("#### Court Administration")

        st.write(
            "Review accessible case records, hearing dates, "
            "document status and case-linked messages."
        )


# ==========================================================
# UPLOAD AND ANALYSE
# ==========================================================

elif page == "Upload & Analyse":

    if role not in [
        "Advocate",
        "Judge",
        "Police",
        "Court Staff"
    ]:

        st.warning(
            "This role has read-only access to approved case information."
        )

        st.stop()

    st.subheader("Upload a Case Document")

    uploaded = st.file_uploader(
        "Select a text-based PDF",
        type=["pdf"]
    )

    with st.form("case_form"):

        title = st.text_input(
            "Case Title / Short Description"
        )

        case_number = st.text_input(
            "Case Number (Optional)"
        )

        court = st.text_input(
            "Court Name (Optional)"
        )

        next_hearing = st.date_input(
            "Next Hearing Date (Optional)",
            value=None
        )

        victim_access = st.checkbox(
            "Allow demo Victim role to view approved case status"
        )

        police_access = st.checkbox(
            "Allow demo Police role to view investigation case"
        )

        submitted = st.form_submit_button(
            "Analyse and Save Case",
            type="primary"
        )

    if submitted:

        if not uploaded:

            st.error("Upload a PDF first.")

        elif not title.strip():

            st.error("Enter a case title.")

        else:

            try:

                raw, pages = extract_pdf_bytes(
                    uploaded.getvalue()
                )

                text = clean_text(raw)

                if not text.strip():
                    st.error(
                        "No readable text was extracted. "
                        "This prototype requires a text-based PDF."
                    )
                    st.stop()

                case_id = (
                    "SC-" + uuid.uuid4().hex[:8].upper()
                )

                case = {

                    "case_id": case_id,
                    "case_title": title.strip(),
                    "case_number": case_number,
                    "court": court,
                    "owner": user["username"],
                    "owner_role": role,

                    "created_at": datetime.now().isoformat(
                        timespec="seconds"
                    ),

                    "next_hearing": (
                        next_hearing.isoformat()
                        if next_hearing else ""
                    ),

                    "status": "Under review",
                    "victim_access": victim_access,
                    "police_access": police_access,
                    "filename": uploaded.name,
                    "text": text

                }

                result = analyse(text, pages, case)

                case["analysis"] = result
                case["category"] = result["classification"]["primary"]

                save_case(case)

                st.success(
                    f"Analysis completed. Case ID: {case_id}"
                )

                st.session_state["last_case_id"] = case_id

            except Exception as error:

                st.error(
                    f"Could not analyse this PDF: {error}"
                )

    last_id = st.session_state.get("last_case_id")

    if last_id:

        current = next(
            (
                case for case in visible_cases(user)
                if case["case_id"] == last_id
            ),
            None
        )

        if current:
            show_case(current, allow_report=True)


# ==========================================================
# MY CASES
# ==========================================================

elif page == "My Cases":

    st.subheader("Accessible Case Records")

    if not cases:

        st.info("No accessible cases found.")

    else:

        selected = st.selectbox(
            "Choose a Case",
            [
                case["case_id"] + " — " +
                case.get("case_title", "")
                for case in cases
            ]
        )

        case_id = selected.split(" — ")[0]

        case = next(
            case for case in cases
            if case["case_id"] == case_id
        )

        show_case(
            case,
            allow_report=role in [
                "Judge",
                "Advocate",
                "Police",
                "Court Staff"
            ]
        )

        # Case deletion is displayed only to roles authorised by storage.py.
        st.divider()
        st.subheader("Case Management")

        if can_delete_case(user, case):

            st.warning(
                "Deleting this case permanently removes its saved case record "
                "and its related CourtConnect messages. The original uploaded "
                "PDF file in data/uploads is not deleted."
            )

            confirm_delete = st.checkbox(
                "I understand and confirm that I want to permanently delete this case.",
                key=f"confirm_delete_{case_id}"
            )

            if st.button(
                "Delete Case",
                type="primary",
                disabled=not confirm_delete,
                key=f"delete_case_{case_id}"
            ):

                success, message = delete_case(case_id, user)

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        else:

            st.caption(
                "You do not have permission to delete this case."
            )


# ==========================================================
# HEARINGS
# ==========================================================

elif page == "Hearings":

    st.subheader("Hearing Schedule")

    rows = []

    for case in cases:

        if case.get("next_hearing"):

            rows.append({

                "Date": case["next_hearing"],
                "Case ID": case["case_id"],
                "Case": case.get("case_title", ""),

                "Estimated Duration": (
                    case.get("analysis", {})
                    .get("hearing", {})
                    .get("estimated_duration", "Not estimated")
                )

            })

    if rows:

        st.dataframe(
            sorted(rows, key=lambda item: item["Date"]),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No hearing dates have been entered "
            "for accessible cases."
        )

    st.caption(
        "Local schedule display only. It does not synchronize "
        "with an official court calendar."
    )


# ==========================================================
# COURT CONNECT
# ==========================================================

elif page == "CourtConnect":

    st.subheader("CourtConnect · Case Communication")

    if not cases:

        st.info("You need access to a case before messaging.")

    else:

        selected = st.selectbox(
            "Case Conversation",
            [case["case_id"] for case in cases]
        )

        messages = [
            message
            for message in load_messages()
            if message["case_id"] == selected
        ]

        for message in messages:

            st.markdown(
                f"**{message['sender']} ({message['role']})** "
                f"· {message['timestamp']}"
            )

            st.write(message["body"])
            st.divider()

        body = st.text_area("Message")

        if st.button("Send Message", type="primary"):

            if body.strip():

                add_message(
                    selected,
                    user["name"],
                    role,
                    body.strip()
                )

                st.rerun()

    st.caption(
        "Demo messaging uses local JSON. It is not encrypted "
        "or suitable for confidential legal communications."
    )


# ==========================================================
# ABOUT AND LIMITATIONS
# ==========================================================

elif page == "About & Limitations":

    st.subheader("Prototype Scope and Responsible Use")

    st.markdown("""
    - Local JSON persistence; no production database.
    - Five demo role sign-ins: Judge, Advocate, Police,
      Victim and Court Staff.
    - Digital text-based PDF extraction; scanned PDF OCR is not included.
    - Classification, priority, impact, readiness and adjournment
      indicators use explainable heuristics.
    - Hearing-duration bands are illustrative and not calibrated
      to court data.
    - No verified precedent corpus or live case-law search is configured.
    - No real court schedule, police, victim, email or SMS integration.
    - Do not upload confidential real case documents.
    """)

    st.warning(
        "Never use prototype outputs as legal advice or as a substitute "
        "for judicial or professional legal judgment."
    )