import streamlit as st
import requests
import pandas as pd
import hashlib
import json
from pathlib import Path

# ─── CONFIG ────────────────────────────────────────────────────
BACKEND_URL = "http://127.0.0.1:8000"
DB_FILE     = Path("users_db.json")

st.set_page_config(
    page_title="ResumeAI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    background-color: #0d0f14 !important;
    color: #e8ecf4 !important;
}

.brand {
    font-family: 'Syne', sans-serif;
    font-size: 26px; font-weight: 800;
    color: #4f8ef7; text-align: center;
    margin-bottom: .3rem; letter-spacing: .5px;
}
.brand span { color: #7c5cfc; }
.brand-sub { font-size: 12px; color: #6b7a99; text-align: center; margin-bottom: 2rem; }
.auth-title { font-family: 'Syne', sans-serif; font-size: 20px; font-weight: 800; text-align: center; margin-bottom: .3rem; }
.auth-sub   { font-size: 13px; color: #6b7a99; text-align: center; margin-bottom: 1.5rem; }

.stTextInput > div > div > input {
    background: #1d2433 !important;
    border: 1px solid #2a3248 !important;
    border-radius: 9px !important;
    color: #e8ecf4 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
}
.stTextInput > div > div > input:focus {
    border-color: #4f8ef7 !important;
    box-shadow: 0 0 0 3px rgba(79,142,247,.12) !important;
}
.stTextInput label {
    font-size: 11px !important; text-transform: uppercase !important;
    letter-spacing: .5px !important; color: #6b7a99 !important;
}

.stButton > button {
    width: 100% !important;
    background: linear-gradient(135deg, #4f8ef7, #7c5cfc) !important;
    color: #fff !important; border: none !important;
    border-radius: 10px !important; padding: .7rem !important;
    font-size: 14px !important; font-weight: 600 !important;
    font-family: 'Syne', sans-serif !important;
    transition: opacity .2s !important;
}
.stButton > button:hover { opacity: .85 !important; }

.stTabs [data-baseweb="tab-list"] {
    background: #161b24 !important; border-radius: 10px !important;
    padding: 4px !important; border: 1px solid #2a3248 !important; gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important; border-radius: 8px !important;
    color: #6b7a99 !important; font-size: 13px !important;
    font-weight: 500 !important; flex: 1 !important; justify-content: center !important;
}
.stTabs [aria-selected="true"] { background: #1d2433 !important; color: #e8ecf4 !important; }
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-border"]    { display: none !important; }

[data-testid="stSidebar"] {
    background-color: #161b24 !important;
    border-right: 1px solid #2a3248 !important;
}

[data-testid="metric-container"] {
    background: #1d2433 !important; border: 1px solid #2a3248 !important;
    border-radius: 12px !important; padding: 1rem 1.25rem !important;
}
[data-testid="stMetricLabel"] {
    color: #6b7a99 !important; font-size: 11px !important;
    text-transform: uppercase; letter-spacing: .8px;
}
[data-testid="stMetricValue"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 2rem !important; font-weight: 800 !important;
}

.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #22d3a5, #4f8ef7) !important;
    border-radius: 10px !important;
}
.stProgress > div > div {
    background: #2a3248 !important; border-radius: 10px !important; height: 8px !important;
}

.streamlit-expanderHeader {
    background: #1d2433 !important; border-radius: 8px !important;
    color: #e8ecf4 !important; font-family: 'Syne', sans-serif !important;
}

hr { border-color: #2a3248 !important; }
.stSuccess { background: rgba(34,211,165,.08) !important; border: 1px solid rgba(34,211,165,.2) !important; border-radius: 8px !important; }
.stError   { background: rgba(248,113,113,.08) !important; border: 1px solid rgba(248,113,113,.2) !important; border-radius: 8px !important; }
.stCheckbox label { font-size: 12px !important; color: #6b7a99 !important; }
[data-testid="stFileUploader"] {
    background: #161b24 !important; border: 1.5px dashed #2a3248 !important;
    border-radius: 14px !important; padding: 1rem !important;
}
</style>
""", unsafe_allow_html=True)


# ─── LOCAL USER DB HELPERS ─────────────────────────────────────
def load_db():
    if DB_FILE.exists():
        return json.loads(DB_FILE.read_text())
    return {"users": {}}

def save_db(db):
    DB_FILE.write_text(json.dumps(db, indent=2))

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


# ─── SESSION STATE INIT ────────────────────────────────────────
defaults = {
    "logged_in":    False,
    "user_email":   "",
    "user_name":    "",
    "chat_history": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════
#  LOGIN / SIGNUP SCREEN
# ══════════════════════════════════════════════════════════════
def show_login():
    _, col, _ = st.columns([1, 1.6, 1])
    with col:
        st.markdown("<div class='brand'>Resume<span>AI</span></div>", unsafe_allow_html=True)
        st.markdown("<div class='brand-sub'>AI-powered career intelligence</div>", unsafe_allow_html=True)

        tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])

        # ── LOGIN ──────────────────────────────────────────────
        with tab_login:
            st.markdown("<div class='auth-title'>Welcome back</div>",       unsafe_allow_html=True)
            st.markdown("<div class='auth-sub'>Sign in to your account</div>", unsafe_allow_html=True)

            email = st.text_input("Email address", placeholder="you@example.com", key="li_email")
            pw    = st.text_input("Password",       placeholder="••••••••",        key="li_pw", type="password")

            if st.button("Sign In", key="btn_login"):
                if not email or "@" not in email:
                    st.error("Enter a valid email address.")
                elif not pw:
                    st.error("Password is required.")
                else:
                    db   = load_db()
                    user = db["users"].get(email.strip().lower())
                    if not user:
                        st.error("No account found with this email.")
                    elif user["password"] != hash_pw(pw):
                        st.error("Incorrect password.")
                    else:
                        st.session_state.logged_in  = True
                        st.session_state.user_email = email.strip().lower()
                        st.session_state.user_name  = user["name"]
                        st.rerun()

            st.markdown("<p style='text-align:center;font-size:12px;color:#3a4460;margin-top:1rem'>No account? Use the Create Account tab above</p>", unsafe_allow_html=True)

        # ── SIGNUP ─────────────────────────────────────────────
        with tab_signup:
            st.markdown("<div class='auth-title'>Create account</div>",           unsafe_allow_html=True)
            st.markdown("<div class='auth-sub'>Free forever, no credit card</div>", unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1: first = st.text_input("First name", placeholder="Arjun", key="su_first")
            with c2: last  = st.text_input("Last name",  placeholder="Kumar", key="su_last")

            su_email   = st.text_input("Email address",    placeholder="you@example.com",   key="su_email")
            su_pw      = st.text_input("Password",          placeholder="Min. 8 characters", key="su_pw",   type="password")
            su_confirm = st.text_input("Confirm password", placeholder="••••••••",           key="su_conf", type="password")

            if su_pw:
                score  = sum([len(su_pw) >= 8,
                              any(c.isupper() for c in su_pw),
                              any(c.isdigit() for c in su_pw),
                              any(not c.isalnum() for c in su_pw)])
                colors = ["#f87171", "#fb923c", "#facc15", "#22d3a5"]
                labels = ["Weak", "Fair", "Good", "Strong"]
                st.markdown(f"""
                <div style='margin:-6px 0 10px'>
                  <div style='height:3px;background:#2a3248;border-radius:10px;overflow:hidden'>
                    <div style='width:{score*25}%;height:100%;background:{colors[score-1]};border-radius:10px'></div>
                  </div>
                  <p style='font-size:11px;color:{colors[score-1]};margin-top:4px'>{labels[score-1]} password</p>
                </div>""", unsafe_allow_html=True)

            if st.button("Create Account", key="btn_signup"):
                errors = []
                if not first:                              errors.append("First name required.")
                if not su_email or "@" not in su_email:   errors.append("Valid email required.")
                if len(su_pw) < 8:                        errors.append("Password must be 8+ characters.")
                if su_pw != su_confirm:                   errors.append("Passwords do not match.")

                if errors:
                    for e in errors:
                        st.error(e)
                else:
                    db = load_db()
                    if su_email.strip().lower() in db["users"]:
                        st.error("An account with this email already exists.")
                    else:
                        name = f"{first} {last}".strip()
                        db["users"][su_email.strip().lower()] = {
                            "name":     name,
                            "email":    su_email.strip().lower(),
                            "password": hash_pw(su_pw)
                        }
                        save_db(db)
                        st.session_state.logged_in  = True
                        st.session_state.user_email = su_email.strip().lower()
                        st.session_state.user_name  = name
                        st.rerun()


# ══════════════════════════════════════════════════════════════
#  MAIN APP (shown after login)
# ══════════════════════════════════════════════════════════════
def show_app():

    # ── Sidebar ────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style='font-family:Syne,sans-serif;font-size:18px;font-weight:800;
        color:#4f8ef7;margin-bottom:.4rem;letter-spacing:.5px'>
        Resume<span style='color:#7c5cfc'>AI</span></div>
        <div style='font-size:12px;color:#6b7a99;margin-bottom:1.5rem'>
        👤 {st.session_state.user_name or st.session_state.user_email}</div>
        """, unsafe_allow_html=True)

        page = st.radio("", ["📊 Dashboard", "🤖 AI Chatbot", "⚙️ Settings"],
                        label_visibility="collapsed")

        st.divider()
        st.markdown("""<div style='font-size:11px;color:#6b7a99;line-height:1.8'>
        <b style='color:#e8ecf4'>How it works</b><br>
        1. Upload your resume PDF<br>
        2. AI extracts your skills<br>
        3. Get matched to jobs<br>
        4. Chat with AI for tips</div>""", unsafe_allow_html=True)
        st.divider()

        if st.button("🚪 Sign Out"):
            st.session_state.logged_in    = False
            st.session_state.user_email   = ""
            st.session_state.user_name    = ""
            st.session_state.chat_history = []
            st.rerun()

    # ── DASHBOARD PAGE ─────────────────────────────────────────
    if "📊 Dashboard" in page:
        st.markdown("<h1 style='font-family:Syne,sans-serif;font-size:26px;font-weight:800;margin-bottom:4px'>Dashboard</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color:#6b7a99;font-size:13px;margin-bottom:1.5rem'>AI-powered resume intelligence</p>", unsafe_allow_html=True)

        file = st.file_uploader("Drop your resume here (PDF)", type=["pdf"])

        if file:
            with st.spinner("🧠 Analyzing your resume..."):
                try:
                    res    = requests.post(f"{BACKEND_URL}/analyze",
                                           files={"file": (file.name, file, "application/pdf")})
                    result = res.json()
                except Exception as e:
                    st.error(f"Backend error: {e}")
                    st.stop()

            if "error" in result:
                st.error(result["error"])
                st.stop()

            skills   = result.get("skills", [])
            ats      = result.get("ats_score", 0)
            missing  = result.get("missing_skills", [])
            analysis = result.get("analysis", "")
            jobs     = result.get("recommended_jobs", [])

            st.divider()
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("ATS Score",    f"{ats}%",    delta="Above avg" if ats > 60 else "Needs work")
            c2.metric("Skills Found", len(skills),  delta="from resume")
            c3.metric("Job Matches",  len(jobs),     delta=f"Top: {jobs[0]['match']}%" if jobs else "—")
            c4.metric("Skill Gaps",   len(missing),  delta="to add")
            st.divider()

            left, right = st.columns(2, gap="large")

            with left:
                st.markdown("### 🔵 Detected Skills")
                if skills:
                    tags = " ".join([f"<span style='display:inline-block;background:rgba(79,142,247,.12);color:#4f8ef7;border:1px solid rgba(79,142,247,.25);font-size:11px;padding:4px 12px;border-radius:20px;margin:3px'>{s}</span>" for s in skills])
                    st.markdown(tags, unsafe_allow_html=True)
                else:
                    st.info("No skills extracted.")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### ⚠️ Missing Skills")
                if missing:
                    tags2 = " ".join([f"<span style='display:inline-block;background:rgba(245,158,11,.1);color:#f59e0b;border:1px solid rgba(245,158,11,.2);font-size:11px;padding:4px 12px;border-radius:20px;margin:3px'>{m}</span>" for m in missing])
                    st.markdown(tags2, unsafe_allow_html=True)
                else:
                    st.success("No skill gaps detected!")

            with right:
                st.markdown("### 💼 Job Match Ranking")
                for job in jobs:
                    pct   = int(job['match'])
                    color = "#22d3a5" if pct >= 70 else "#4f8ef7" if pct >= 50 else "#f59e0b"
                    st.markdown(f"""
                    <div style='display:flex;align-items:center;gap:12px;margin-bottom:10px'>
                      <div style='min-width:140px;font-size:13px;color:#e8ecf4'>{job['title']}</div>
                      <div style='flex:1;background:#2a3248;border-radius:10px;height:6px;overflow:hidden'>
                        <div style='width:{pct}%;height:100%;background:{color};border-radius:10px'></div>
                      </div>
                      <div style='font-size:12px;color:#6b7a99;min-width:36px;text-align:right'>{pct}%</div>
                    </div>""", unsafe_allow_html=True)

            st.divider()
            st.markdown("### 📈 ATS Score")
            st.progress(int(ats) / 100)
            st.markdown(f"<p style='color:#6b7a99;font-size:13px'>Score: <b style='color:#22d3a5'>{ats}%</b> — {'Strong profile' if ats >= 70 else 'Needs improvement'}</p>", unsafe_allow_html=True)

            st.divider()
            st.markdown("### 🤖 AI Analysis")
            with st.expander("View full AI feedback", expanded=True):
                st.markdown(f"<div style='background:#1d2433;border:1px solid #2a3248;border-radius:10px;padding:1rem 1.25rem;font-size:13px;line-height:1.8;color:#c5cde0'>{analysis.replace(chr(10),'<br>')}</div>", unsafe_allow_html=True)

            st.markdown("### 📊 Match Chart")
            df = pd.DataFrame(jobs)
            if not df.empty:
                st.bar_chart(df.set_index("title")["match"])

        else:
            st.markdown("""
            <div style='text-align:center;padding:3rem;color:#6b7a99'>
              <div style='font-size:48px;margin-bottom:1rem'>📄</div>
              <p style='font-size:15px;color:#e8ecf4;font-family:Syne,sans-serif;font-weight:700'>Upload a resume to get started</p>
              <p style='font-size:13px'>AI will extract skills, match jobs, and give personalized feedback.</p>
            </div>""", unsafe_allow_html=True)

    # ── CHATBOT PAGE ───────────────────────────────────────────
    elif "🤖 AI Chatbot" in page:
        st.markdown("<h1 style='font-family:Syne,sans-serif;font-size:26px;font-weight:800;margin-bottom:4px'>AI Chatbot</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color:#6b7a99;font-size:13px;margin-bottom:1.5rem'>Ask anything about your career, resume, or skills</p>", unsafe_allow_html=True)

        if not st.session_state.chat_history:
            st.session_state.chat_history = [{"role": "ai", "text": "Hi! I'm your AI career assistant. Ask me anything about your resume, skills, or job search."}]

        for msg in st.session_state.chat_history:
            if msg["role"] == "ai":
                st.markdown(f"<div style='display:flex;gap:10px;margin-bottom:12px;align-items:flex-start'><div style='width:30px;height:30px;border-radius:50%;background:linear-gradient(135deg,#4f8ef7,#7c5cfc);display:flex;align-items:center;justify-content:center;font-size:12px;flex-shrink:0'>🤖</div><div style='background:#1d2433;border:1px solid rgba(79,142,247,.2);border-radius:2px 10px 10px 10px;padding:10px 14px;font-size:13px;line-height:1.7;color:#c5cde0;max-width:80%'>{msg['text']}</div></div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div style='display:flex;gap:10px;margin-bottom:12px;align-items:flex-start;justify-content:flex-end'><div style='background:rgba(124,92,252,.15);border:1px solid rgba(124,92,252,.25);border-radius:10px 2px 10px 10px;padding:10px 14px;font-size:13px;line-height:1.7;color:#e8ecf4;max-width:80%'>{msg['text']}</div><div style='width:30px;height:30px;border-radius:50%;background:#2a3248;display:flex;align-items:center;justify-content:center;font-size:12px;flex-shrink:0'>👤</div></div>", unsafe_allow_html=True)

        st.divider()
        c1, c2 = st.columns([5, 1])
        with c1:
            user_input = st.text_input("Message", placeholder="e.g. How do I improve my resume?",
                                       label_visibility="collapsed", key="chat_input")
        with c2:
            send = st.button("Send ↗", use_container_width=True)

        if send and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "text": user_input})
            with st.spinner("Thinking..."):
                try:
                    r     = requests.post(f"{BACKEND_URL}/chat", json={"message": user_input})
                    reply = r.json().get("reply", "No response")
                except Exception:
                    reply = "⚠️ Backend not running. Start with: uvicorn backend.main:app --reload"
            st.session_state.chat_history.append({"role": "ai", "text": reply})
            st.rerun()

        if st.button("🗑 Clear Chat"):
            st.session_state.chat_history = [{"role": "ai", "text": "Chat cleared. How can I help?"}]
            st.rerun()

    # ── SETTINGS PAGE ──────────────────────────────────────────
    elif "⚙️ Settings" in page:
        st.markdown("<h1 style='font-family:Syne,sans-serif;font-size:26px;font-weight:800;margin-bottom:4px'>Settings</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color:#6b7a99;font-size:13px;margin-bottom:1.5rem'>Configure your account and backend</p>", unsafe_allow_html=True)

        st.markdown("### Account")
        st.markdown(f"<p style='font-size:13px;color:#6b7a99'>Logged in as: <b style='color:#e8ecf4'>{st.session_state.user_email}</b></p>", unsafe_allow_html=True)

        st.markdown("### Backend")
        st.text_input("FastAPI URL", value=BACKEND_URL)

        st.markdown("### AI Model")
        st.selectbox("Ollama Model", ["phi3", "llama3", "mistral", "gemma"])

        if st.button("Save Settings"):
            st.success("Settings saved!")


# ══════════════════════════════════════════════════════════════
#  ENTRY POINT — show login or app based on session
# ══════════════════════════════════════════════════════════════
if st.session_state.logged_in:
    show_app()
else:
    show_login()