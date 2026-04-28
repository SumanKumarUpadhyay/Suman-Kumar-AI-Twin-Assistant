"""
frontend.py  —  Suman Kumar AI Twin
Run: streamlit run frontend.py
"""

import re, html as hl
import requests
from datetime import datetime
import streamlit as st

API = "http://localhost:8000"

st.set_page_config(
    page_title="Suman Kumar — AI Twin",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&display=swap');

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 1rem 0 !important; max-width: 800px !important; }
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
  font-family: 'DM Sans', sans-serif;
  background: #191018 !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: #231723 !important;
  border-right: 1px solid #432d39 !important;
}
[data-testid="stSidebar"] * { font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] h3 { color: #ddd !important; font-size: 13px !important; }
[data-testid="stSidebar"] div[data-testid="stSelectbox"] > div > div {
  background: #252a30 !important; border: 1px solid #3a4149 !important;
  border-radius: 10px !important; color: #fff !important; font-size: 13px !important;
}
[data-testid="stSidebar"] div[data-testid="stToggle"] label span {
  color: #e0e0e0 !important; font-size: 13px !important;
}
[data-testid="stSidebar"] div[data-testid="stButton"] > button {
  background: #2b3138 !important; color: #f3f3f3 !important;
  border: 1px solid #3d454d !important; border-radius: 10px !important;
  font-size: 13px !important; font-weight: 500 !important;
  padding: 8px 14px !important; width: 100% !important;
}
[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
  background: #2a2a2a !important; color: #fff !important; border-color: #444 !important;
}
[data-testid="stSidebar"] hr { border-color: #222 !important; margin: 16px 0 !important; }

/* ── Chat card ── */
.chat-card {
  background: #271a25; border-radius: 20px;
  border: 1px solid #4b2f44;
  box-shadow: 0 10px 35px rgba(0,0,0,0.22);
  overflow: hidden; margin-bottom: 1rem;
}
.chat-header {
  display:flex; align-items:center; gap:14px;
  padding:18px 24px; border-bottom:1px solid #3b2436;
}
.avatar-wrap { position:relative; flex-shrink:0; }
.avatar {
  width:46px; height:46px; border-radius:50%;
  background:linear-gradient(135deg,#4b2f42,#6e4a5d);
  display:flex; align-items:center; justify-content:center;
  font-size:15px; font-weight:600; color:#fff; border:2px solid #5a384d;
}
.online-dot {
  position:absolute; bottom:1px; right:1px;
  width:11px; height:11px; background:#f59e9f;
  border-radius:50%; border:2px solid #1a0f14;
}
.header-name { font-size:15px; font-weight:700; color:#f5e9f0; }
.header-sub  { font-size:13px; color:#d7c5d0; margin-top:4px; font-weight:400; letter-spacing:0.2px; }
.mode-badge  {
  font-size:11.5px; font-weight:600; color:#f7eef2;
  background:#3f2738; border:1px solid #5b3a4f;
  border-radius:10px; padding:6px 12px; margin-left:auto;
}

/* ── Messages ── */
.messages-area { padding:22px 24px 10px; display:flex; flex-direction:column; gap:18px; }
.intro-card { background:#1f1f1f; border:1px solid #393939; border-radius:16px; padding:20px 22px; box-shadow: 0 0 0 1px rgba(255,255,255,0.03); }
.intro-hello { font-size:20px; font-weight:700; color:#ffffff; margin-bottom:8px; }
.intro-sub   { font-size:14px; color:#e1e1e1; line-height:1.7; }
.msg-row { display:flex; align-items:flex-end; gap:10px; animation:fadeUp 0.2s ease; }
.msg-row.ur { flex-direction:row-reverse; }
@keyframes fadeUp {
  from { opacity:0; transform:translateY(6px); }
  to   { opacity:1; transform:translateY(0); }
}
.mavatar {
  width:32px; height:32px; border-radius:50%;
  background:linear-gradient(135deg,#3a3a3a,#666);
  display:flex; align-items:center; justify-content:center;
  font-size:10px; font-weight:600; color:#fff;
  flex-shrink:0; border:1.5px solid #333;
}
.mavatar.you { background:#252525; color:#777; font-size:9px; }
.bcol { display:flex; flex-direction:column; max-width:80%; gap:4px; }
.ur .bcol { align-items:flex-end; }
.bubble { padding:12px 16px; font-size:14px; line-height:1.7; border-radius:18px; }
.bubble.ai   { background:#32212f; border:1px solid #5b3f53; border-bottom-left-radius:6px; color:#efe5e9; }
.bubble.user { background:#d9c0c8; color:#2b121d; border-bottom-right-radius:6px; }
.bubble ul { padding-left:18px; margin:6px 0 2px; }
.bubble li { margin-bottom:4px; }
.bubble p  { margin-bottom:4px; }
.bubble strong { font-weight:600; }
.mtime { font-size:11px; color:#8b6b77; padding:0 4px; }
.divider { height:1px; background:#4a2f3f; }
.input-section { padding:14px 24px 20px; background:#1d1018; border-radius:0 0 20px 20px; }

/* ── Input ── */
div[data-testid="stTextArea"] textarea,
div[data-testid="stTextInput"] input {
  font-family:'DM Sans',sans-serif !important; font-size:14px !important;
  border-radius:14px !important; border:1px solid #374151 !important;
  background:#1e242b !important; color:#f1f1f1 !important;
  padding:12px 16px !important;
  box-shadow:none !important; caret-color:#fff !important;
}
div[data-testid="stTextArea"] textarea::placeholder,
div[data-testid="stTextInput"] input::placeholder { color:#3a3a3a !important; }
div[data-testid="stTextArea"] textarea:focus,
div[data-testid="stTextInput"] input:focus { border-color:#444 !important; box-shadow:none !important; }
div[data-testid="stTextArea"] label,
div[data-testid="stTextInput"] label { display:none !important; }

/* ── Send button ── */
div[data-testid="stButton"] > button {
  font-family:'DM Sans',sans-serif !important; font-size:14px !important;
  font-weight:500 !important; background:#fff !important; color:#0f0f0f !important;
  border:none !important; border-radius:12px !important;
  padding:10px 20px !important; width:100% !important; transition:opacity 0.15s !important;
}
div[data-testid="stButton"] > button:hover { opacity:0.85 !important; }

::-webkit-scrollbar { width:4px; }
::-webkit-scrollbar-thumb { background:#2e2e2e; border-radius:4px; }
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────
PROJECT_TAG = "suman_ai_twin_v1"
if "project_tag" not in st.session_state or st.session_state.project_tag != PROJECT_TAG:
    st.session_state.project_tag = PROJECT_TAG
    st.session_state.msgs      = []
    st.session_state.intro     = True
    st.session_state.input_key = 0
if "msgs"      not in st.session_state: st.session_state.msgs      = []
if "mode"      not in st.session_state: st.session_state.mode      = "interview"
if "intro"     not in st.session_state: st.session_state.intro     = True
if "evaluate"  not in st.session_state: st.session_state.evaluate  = False
if "input_key" not in st.session_state: st.session_state.input_key = 0

# ── Sidebar ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")

    st.markdown("**Mode**")
    mode_choice = st.selectbox(
        "mode",
        ["interview", "professional", "casual"],
        index=["interview", "professional", "casual"].index(st.session_state.mode),
        format_func=lambda x: {
            "interview":    "🎯 Interview",
            "professional": "💼 Professional",
            "casual":       "💬 Casual",
        }[x],
        label_visibility="collapsed",
        key="mode_sel",
    )
    if mode_choice != st.session_state.mode:
        st.session_state.mode = mode_choice
        st.rerun()

    st.markdown("---")

    st.markdown("**Options**")
    ev = st.toggle("Self-evaluate answers", value=st.session_state.evaluate, key="eval_tog")
    if ev != st.session_state.evaluate:
        st.session_state.evaluate = ev

    st.markdown("---")

    if st.button("🗑️  Clear Chat", use_container_width=True):
        st.session_state.msgs      = []
        st.session_state.intro     = True
        st.session_state.input_key += 1
        try: requests.post(f"{API}/clear", timeout=5)
        except: pass
        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style='font-size:12px; color:#ddd; line-height:1.8;'>
      <span style='color:#eee; font-weight:600;'>Backend</span><br>
      <code style='color:#d5d5d5; font-size:11px; background:#111; padding:3px 6px; border-radius:6px;'>uvicorn backend:app --port 8000</code><br><br>
      <span style='color:#eee; font-weight:600;'>Frontend</span><br>
      <code style='color:#d5d5d5; font-size:11px; background:#111; padding:3px 6px; border-radius:6px;'>streamlit run frontend.py</code>
    </div>
    """, unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────
def now(): return datetime.now().strftime("%H:%M")

def ask_api(query, mode, evaluate=False):
    try:
        r = requests.post(f"{API}/ask",
            json={"query": query, "mode": mode, "evaluate": evaluate}, timeout=60)
        r.raise_for_status()
        return r.json().get("answer", "No response.")
    except requests.exceptions.ConnectionError:
        return "⚠️ Backend not running.\n\nStart it:  uvicorn backend:app --port 8000"
    except Exception as e:
        return f"⚠️ Error: {e}"

def fmt(text):
    lines = text.split("\n")
    out, in_ul = "", False
    for line in lines:
        s = hl.escape(line)
        s = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", s)
        if re.match(r"^[\*\-]\s+", s):
            if not in_ul: out += "<ul>"; in_ul = True
            out += "<li>" + re.sub(r"^[*-]\s+", "", s) + "</li>"
        else:
            if in_ul: out += "</ul>"; in_ul = False
            if s.strip(): out += f"<p>{s}</p>"
    if in_ul: out += "</ul>"
    return out

def send(query):
    if not query.strip(): return
    st.session_state.intro = False
    st.session_state.msgs.append({"role":"user","content":query.strip(),"time":now()})
    with st.spinner(""):
        answer = ask_api(query.strip(), st.session_state.mode, st.session_state.evaluate)
    st.session_state.msgs.append({"role":"ai","content":answer,"time":now()})
    st.session_state.input_key += 1  # forces textarea to re-render blank
    st.rerun()


# ── RENDER ─────────────────────────────────────────────────────────
MODE_LABEL = {"interview":"Interview mode","professional":"Professional","casual":"Casual"}

st.markdown(f"""
<div class="chat-card">
  <div class="chat-header">
    <div class="avatar-wrap">
      <div class="avatar">SK</div>
      <div class="online-dot"></div>
    </div>
    <div>
      <div class="header-name">Suman Kumar</div>
      <div class="header-sub">AI/ML Developer &nbsp;&middot;&nbsp; B.Tech CSE (AI) &nbsp;&middot;&nbsp; CSVTU</div>
    </div>
    <div class="mode-badge">{MODE_LABEL.get(st.session_state.mode,'Interview mode')}</div>
  </div>
  <div class="messages-area">
""", unsafe_allow_html=True)

if st.session_state.intro:
    st.markdown("""
    <div class="intro-card">
      <div class="intro-hello">Hello! Here is Suman (AI) 👋</div>
      <div class="intro-sub">Ready to answer your professional questions — projects, skills, experience, or anything from my resume.</div>
    </div>""", unsafe_allow_html=True)

for msg in st.session_state.msgs:
    if msg["role"] == "user":
        st.markdown(f"""
        <div class="msg-row ur">
          <div class="mavatar you">You</div>
          <div class="bcol">
            <div class="bubble user">{fmt(msg['content'])}</div>
            <div class="mtime">{msg['time']}</div>
          </div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="msg-row">
          <div class="mavatar">SK</div>
          <div class="bcol">
            <div class="bubble ai">{fmt(msg['content'])}</div>
            <div class="mtime">{msg['time']}</div>
          </div>
        </div>""", unsafe_allow_html=True)

st.markdown("</div><div class='divider'></div><div class='input-section'>",
            unsafe_allow_html=True)

with st.form(key=f"chat_form_{st.session_state.input_key}", clear_on_submit=True):
    col_input, col_send = st.columns([5, 1])
    with col_input:
        query = st.text_input(
            "q",
            placeholder="Ask me anything…",
            key=f"qbox_{st.session_state.input_key}",
            label_visibility="collapsed",
        )
    with col_send:
        st.markdown("<div style='margin-top:14px'></div>", unsafe_allow_html=True)
        clicked = st.form_submit_button("Send ↗", use_container_width=True)

st.markdown("</div></div>", unsafe_allow_html=True)

if clicked and query and query.strip():
    send(query)