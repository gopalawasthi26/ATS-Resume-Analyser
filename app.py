import streamlit as st
from resume_parser import extract_text_from_pdf
from analyzer import calculate_score
import google.generativeai as genai

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ATS Resume Analyzer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── CONFIGURE GEMINI ───────────────────────────────────────────────────────────
genai.configure(api_key="YOUR_GEMINI_API_KEY")   # <-- apna API key yahan daalo

# ─── CSS ────────────────────────────────────────────────────────────────────────
page_style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Syne:wght@700;800&display=swap');

/* ── Background ── */
[data-testid="stAppViewContainer"] {
    background-image: url("https://images.unsplash.com/photo-1522202176988-66273c2fd55f?auto=format&fit=crop&w=1920&q=80");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    font-family: 'Inter', sans-serif;
}

/* Dark overlay for readability */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background: rgba(4, 8, 20, 0.82);
    pointer-events: none;
    z-index: 0;
}

[data-testid="stHeader"]        { background: transparent; }
[data-testid="stToolbar"]       { background: transparent; }
[data-testid="stDecoration"]    { display: none; }
[data-testid="stMainBlockContainer"] { position: relative; z-index: 1; }

/* ── Title ── */
h1 {
    font-family: 'Syne', sans-serif !important;
    font-size: 2.6rem !important;
    font-weight: 800 !important;
    color: #ffffff !important;
    text-align: center;
    letter-spacing: -1px;
    line-height: 1.2;
}

/* ── All labels ── */
label, .stMarkdown p, p {
    color: rgba(255,255,255,0.85) !important;
    font-size: 13px !important;
    font-weight: 500;
    letter-spacing: 0.4px;
}

/* ── Section headings (h3) ── */
h3 {
    font-family: 'Syne', sans-serif !important;
    color: #ffffff !important;
}

/* ── File uploader – transparent glass ── */
div[data-testid="stFileUploaderDropzone"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1.5px dashed rgba(0,255,179,0.45) !important;
    border-radius: 14px !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    padding: 20px !important;
    transition: border-color 0.25s ease, background 0.25s ease;
}
div[data-testid="stFileUploaderDropzone"]:hover {
    border-color: rgba(0,255,179,0.8) !important;
    background: rgba(0,255,179,0.04) !important;
}
div[data-testid="stFileUploaderDropzone"] * {
    color: rgba(255,255,255,0.7) !important;
}
/* Upload button inside file uploader */
div[data-testid="stFileUploaderDropzone"] button {
    background: rgba(0,255,179,0.15) !important;
    border: 1px solid rgba(0,255,179,0.5) !important;
    color: #00ffb3 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 6px 16px !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stFileUploaderDropzone"] button:hover {
    background: rgba(0,255,179,0.3) !important;
}

/* ── Textarea – dark box with bright text ── */
div[data-testid="stTextArea"] textarea {
    background: rgba(0, 15, 35, 0.92) !important;
    border: 1.5px solid rgba(0,255,179,0.5) !important;
    border-radius: 14px !important;
    color: #00ffb3 !important;
    -webkit-text-fill-color: #00ffb3 !important;
    caret-color: #00ffb3 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    line-height: 1.65 !important;
    padding: 14px 16px !important;
    opacity: 1 !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
}
div[data-testid="stTextArea"] textarea::placeholder {
    color: rgba(0,255,179,0.3) !important;
    -webkit-text-fill-color: rgba(0,255,179,0.3) !important;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(0,255,179,0.9) !important;
    box-shadow: 0 0 0 3px rgba(0,255,179,0.15), 0 0 20px rgba(0,255,179,0.1) !important;
    outline: none !important;
}

/* ── Main Analyze button ── */
.stButton > button {
    background: linear-gradient(135deg, #00ffb3 0%, #00c8ff 100%) !important;
    color: #050d1a !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    padding: 14px 32px !important;
    width: 100% !important;
    letter-spacing: 0.5px;
    box-shadow: 0 4px 24px rgba(0,255,179,0.25) !important;
    transition: all 0.3s ease !important;
    cursor: pointer;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(0,255,179,0.4) !important;
}
.stButton > button:active {
    transform: translateY(0px) !important;
}

/* ── Column containers – glass panels ── */
div[data-testid="column"] > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 18px !important;
    padding: 22px 20px !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #00ffb3 !important; }

/* ── Success / error messages ── */
div[data-testid="stAlert"] {
    background: rgba(0,255,179,0.07) !important;
    border: 1px solid rgba(0,255,179,0.3) !important;
    border-radius: 12px !important;
    color: #00ffb3 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,255,179,0.3); border-radius: 99px; }
</style>
"""

st.markdown(page_style, unsafe_allow_html=True)


# ─── HELPERS ────────────────────────────────────────────────────────────────────

def badge_list(keywords: list, color: str, bg: str, border: str) -> str:
    """Return HTML string of pill badges for a keyword list."""
    pills = "".join(
        f"<span style='"
        f"display:inline-block; margin:3px 4px 3px 0;"
        f"padding:4px 11px; border-radius:999px;"
        f"font-size:12px; font-weight:600; letter-spacing:0.3px;"
        f"background:{bg}; color:{color}; border:1px solid {border};'"
        f">{kw}</span>"
        for kw in keywords
    )
    return pills if pills else f"<span style='color:rgba(255,255,255,0.4); font-size:13px;'>None</span>"


def result_card(title: str, content_html: str, accent: str = "#00ffb3") -> None:
    st.markdown(
        f"""
        <div style="
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-left: 3px solid {accent};
            border-radius: 16px;
            padding: 20px 22px;
            margin-bottom: 14px;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
        ">
            <p style="
                color:{accent} !important;
                font-size:11px !important;
                font-weight:700 !important;
                letter-spacing:1.4px;
                text-transform:uppercase;
                margin-bottom:12px;
            ">{title}</p>
            <div style="color:#e8f5f0; font-size:14px; line-height:1.75;">{content_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def score_meter(score: int) -> str:
    color = "#00ffb3" if score >= 70 else "#ffb347" if score >= 45 else "#ff6b7a"
    pct   = score
    return f"""
    <div style="display:flex; align-items:center; gap:18px; flex-wrap:wrap;">
        <div style="
            font-family:'Syne',sans-serif;
            font-size:64px;
            font-weight:800;
            color:{color};
            text-shadow:0 0 28px {color}80;
            line-height:1;
        ">{score}<span style="font-size:28px; opacity:0.6;">%</span></div>
        <div style="flex:1; min-width:120px;">
            <div style="height:8px; background:rgba(255,255,255,0.1); border-radius:999px; overflow:hidden;">
                <div style="width:{pct}%; height:100%; background:linear-gradient(90deg,{color},{color}80); border-radius:999px; transition:width 1s ease;"></div>
            </div>
            <p style="margin-top:6px; font-size:12px; color:rgba(255,255,255,0.45) !important;">ATS Compatibility Score</p>
        </div>
    </div>
    """


# ─── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
st.markdown(
    "<h1>🚀 AI-Powered <span style='color:#00ffb3;text-shadow:0 0 24px rgba(0,255,179,0.55)'>ATS</span> Resume Analyzer</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color:rgba(255,255,255,0.4) !important; font-size:14px !important; margin-top:6px; margin-bottom:36px;'>"
    "Upload your resume &amp; paste the job description — get instant ATS score &amp; AI suggestions"
    "</p>",
    unsafe_allow_html=True,
)

# ─── INPUT SECTION ──────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 2], gap="large")

with col1:
    st.markdown(
        "<p style='color:#00ffb3 !important; font-weight:700 !important; font-size:12px !important;"
        "letter-spacing:1.2px; text-transform:uppercase; margin-bottom:8px;'>📄 Upload Resume (PDF)</p>",
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        label="Upload Resume",
        type="pdf",
        label_visibility="collapsed",
    )

with col2:
    st.markdown(
        "<p style='color:#00ffb3 !important; font-weight:700 !important; font-size:12px !important;"
        "letter-spacing:1.2px; text-transform:uppercase; margin-bottom:8px;'>📝 Paste Job Description</p>",
        unsafe_allow_html=True,
    )
    job_desc = st.text_area(
        label="Job Description",
        placeholder="Paste the full job description here…\n\nExample: We are looking for a Python developer with experience in machine learning, Docker, and AWS…",
        height=180,
        label_visibility="collapsed",
    )

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

_, btn_col, _ = st.columns([1, 2, 1])
with btn_col:
    analyze_clicked = st.button("⚡  Analyze My Resume", use_container_width=True)

st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

# ─── RESULTS ────────────────────────────────────────────────────────────────────
if analyze_clicked:
    if not uploaded_file:
        st.warning("⚠️  Please upload your resume PDF first.")
    elif not job_desc.strip():
        st.warning("⚠️  Please paste the job description.")
    else:
        with st.spinner("Analyzing your resume…"):
            resume_text = extract_text_from_pdf(uploaded_file)
            score, matched, missing = calculate_score(resume_text, job_desc)

        # ── Score card ──────────────────────────────────────────────────────────
        result_card("📊 ATS Compatibility Score", score_meter(score))

        # ── Keywords side by side ───────────────────────────────────────────────
        kw1, kw2 = st.columns(2, gap="medium")
        with kw1:
            result_card(
                "✅  Matched Keywords",
                badge_list(matched, "#00ffb3", "rgba(0,255,179,0.12)", "rgba(0,255,179,0.3)"),
                accent="#00ffb3",
            )
        with kw2:
            result_card(
                "❌  Missing Keywords",
                badge_list(missing, "#ff6b7a", "rgba(255,107,122,0.12)", "rgba(255,107,122,0.3)"),
                accent="#ff6b7a",
            )

        # ── AI Feedback ─────────────────────────────────────────────────────────
        with st.spinner("Getting AI feedback…"):
            try:
                model = genai.GenerativeModel("gemini-pro")
                prompt = (
                    f"You are an expert ATS resume coach. Analyze the following resume against the job description.\n\n"
                    f"Resume:\n{resume_text}\n\n"
                    f"Job Description:\n{job_desc}\n\n"
                    f"Provide 4-5 specific, actionable improvement suggestions to increase ATS score. "
                    f"Be concise, use bullet points, and highlight missing skills the candidate should add."
                )
                response = model.generate_content(prompt)
                ai_text  = response.text.replace("\n", "<br>")
            except Exception as e:
                ai_text = f"<span style='color:#ff6b7a'>Error: {e}</span>"

        result_card("💡  AI Improvement Suggestions", ai_text, accent="#00c8ff")

        st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
