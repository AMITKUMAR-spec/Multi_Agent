import streamlit as st
import time
import sys
import io
from contextlib import redirect_stdout

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Pipeline",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Mono:ital,wght@0,300;0,400;0,500;1,300&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,600;1,9..40,300&display=swap');

/* ── Root Variables ── */
:root {
    --bg:        #0a0a0f;
    --surface:   #111118;
    --card:      #16161f;
    --border:    #2a2a3a;
    --accent:    #e8ff47;
    --accent2:   #47b8ff;
    --accent3:   #ff6b6b;
    --text:      #e8e8f0;
    --muted:     #666680;
    --font-head: 'Bebas Neue', cursive;
    --font-mono: 'DM Mono', monospace;
    --font-body: 'DM Sans', sans-serif;
}

/* ── Global Reset ── */
html, body, [class*="css"] {
    font-family: var(--font-body);
    background-color: var(--bg);
    color: var(--text);
}

.stApp {
    background: var(--bg);
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

/* ── Hero Header ── */
.hero {
    display: flex;
    align-items: flex-end;
    gap: 1.5rem;
    padding: 3rem 0 2rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2.5rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -80px;
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(232,255,71,0.08) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: var(--font-head);
    font-size: clamp(3.5rem, 7vw, 6rem);
    letter-spacing: 0.04em;
    line-height: 0.9;
    color: var(--accent);
    text-transform: uppercase;
    margin: 0;
}
.hero-sub {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    color: var(--muted);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    padding-bottom: 0.4rem;
}

/* ── Input area ── */
.stTextInput > div > div > input {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 2px !important;
    color: var(--text) !important;
    font-family: var(--font-mono) !important;
    font-size: 0.9rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(232,255,71,0.12) !important;
}
.stTextInput > div > div > input::placeholder {
    color: var(--muted) !important;
}

/* ── Button ── */
.stButton > button {
    background: var(--accent) !important;
    color: #0a0a0f !important;
    border: none !important;
    border-radius: 2px !important;
    font-family: var(--font-head) !important;
    font-size: 1.1rem !important;
    letter-spacing: 0.12em !important;
    padding: 0.65rem 2.5rem !important;
    cursor: pointer !important;
    transition: background 0.2s, transform 0.1s !important;
    width: 100% !important;
}
.stButton > button:hover {
    background: #f5ff80 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Step Cards ── */
.step-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 3px solid transparent;
    border-radius: 2px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    position: relative;
    transition: border-color 0.3s;
}
.step-card.active   { border-left-color: var(--accent); }
.step-card.done     { border-left-color: #40c97a; }
.step-card.error    { border-left-color: var(--accent3); }

.step-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.4rem;
}
.step-num {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    color: var(--muted);
    letter-spacing: 0.15em;
    background: var(--surface);
    padding: 0.2rem 0.5rem;
    border-radius: 2px;
}
.step-label {
    font-family: var(--font-head);
    font-size: 1.05rem;
    letter-spacing: 0.1em;
    color: var(--text);
}
.step-status {
    margin-left: auto;
    font-family: var(--font-mono);
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    padding: 0.2rem 0.6rem;
    border-radius: 2px;
}
.status-idle    { color: var(--muted); background: transparent; }
.status-running { color: var(--accent); background: rgba(232,255,71,0.1); animation: pulse 1.5s ease-in-out infinite; }
.status-done    { color: #40c97a; background: rgba(64,201,122,0.1); }
.status-error   { color: var(--accent3); background: rgba(255,107,107,0.1); }

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.5; }
}

/* ── Output blocks ── */
.output-block {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 1rem 1.25rem;
    margin-top: 0.75rem;
    font-family: var(--font-mono);
    font-size: 0.78rem;
    line-height: 1.65;
    color: #a8a8c0;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 300px;
    overflow-y: auto;
}
.output-block::-webkit-scrollbar { width: 4px; }
.output-block::-webkit-scrollbar-track { background: transparent; }
.output-block::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

/* ── Report & Feedback panels ── */
.result-panel {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 2rem;
    margin-top: 1rem;
}
.result-label {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 1rem;
    display: block;
}
.result-panel h2, .result-panel h3 {
    font-family: var(--font-head);
    letter-spacing: 0.08em;
    color: var(--accent2);
}
.result-panel p {
    font-size: 0.92rem;
    line-height: 1.75;
    color: var(--text);
}

/* ── Metric row ── */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1.5rem 0;
}
.metric {
    flex: 1;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 1rem 1.25rem;
    text-align: center;
}
.metric-val {
    font-family: var(--font-head);
    font-size: 2rem;
    color: var(--accent);
    line-height: 1;
}
.metric-key {
    font-family: var(--font-mono);
    font-size: 0.62rem;
    color: var(--muted);
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* ── Divider ── */
.divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 2rem 0;
}

/* ── Streamlit overrides ── */
.stExpander { border: 1px solid var(--border) !important; border-radius: 2px !important; background: var(--card) !important; }
.streamlit-expanderHeader { font-family: var(--font-mono) !important; font-size: 0.78rem !important; color: var(--muted) !important; }
label[data-testid="stWidgetLabel"] { font-family: var(--font-mono) !important; font-size: 0.72rem !important; letter-spacing: 0.12em !important; color: var(--muted) !important; }

/* ── Spinner override ── */
.stSpinner > div { border-top-color: var(--accent) !important; }
</style>
""", unsafe_allow_html=True)


# ── Import pipeline (graceful fallback) ────────────────────────────────────────
try:
    from pipeline import run_research_pipeline
    PIPELINE_AVAILABLE = True
except ImportError as e:
    PIPELINE_AVAILABLE = False
    IMPORT_ERROR = str(e)


# ── Helpers ────────────────────────────────────────────────────────────────────
def step_card(num: str, label: str, status: str, content: str = ""):
    card_cls = {"idle": "", "running": "active", "done": "done", "error": "error"}[status]
    status_cls = f"status-{status}"
    status_labels = {"idle": "WAITING", "running": "RUNNING...", "done": "COMPLETE", "error": "FAILED"}

    output_html = f'<div class="output-block">{content}</div>' if content else ""

    st.markdown(f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-label">{label}</span>
            <span class="step-status {status_cls}">{status_labels[status]}</span>
        </div>
        {output_html}
    </div>
    """, unsafe_allow_html=True)


# ── Session state defaults ─────────────────────────────────────────────────────
if "result" not in st.session_state:
    st.session_state.result = None
if "ran" not in st.session_state:
    st.session_state.ran = False
if "elapsed" not in st.session_state:
    st.session_state.elapsed = 0


# ── HERO ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div>
        <div class="hero-sub">Multi-Agent · AI Research System</div>
        <div class="hero-title">ResearchMind</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ── INPUT ROW ──────────────────────────────────────────────────────────────────
col_input, col_btn = st.columns([5, 1], gap="medium")

with col_input:
    topic = st.text_input(
        "RESEARCH TOPIC",
        placeholder="e.g. Quantum computing breakthroughs 2024",
        label_visibility="visible",
    )

with col_btn:
    st.markdown("<div style='height:1.85rem'></div>", unsafe_allow_html=True)
    run_btn = st.button("RUN →")


st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ── PIPELINE EXECUTION ─────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("⚠ Please enter a research topic first.")
    elif not PIPELINE_AVAILABLE:
        st.error(f"❌ Could not import pipeline: `{IMPORT_ERROR}`  \nMake sure `pipeline.py`, `agents.py`, and `tools.py` are in the same directory.")
    else:
        st.session_state.ran = True
        st.session_state.result = None

        left_col, right_col = st.columns([1, 1], gap="large")

        with left_col:
            st.markdown('<span class="result-label">PIPELINE STAGES</span>', unsafe_allow_html=True)

            ph_s1 = st.empty()
            ph_s2 = st.empty()
            ph_s3 = st.empty()
            ph_s4 = st.empty()

            def render_steps(s1="idle", s2="idle", s3="idle", s4="idle",
                             c1="", c2="", c3="", c4=""):
                with ph_s1.container():
                    step_card("01", "WEB SEARCH", s1, c1)
                with ph_s2.container():
                    step_card("02", "URL SCRAPING", s2, c2)
                with ph_s3.container():
                    step_card("03", "WRITER AGENT", s3, c3)
                with ph_s4.container():
                    step_card("04", "CRITIC AGENT", s4, c4)

            render_steps("running")

        with right_col:
            st.markdown('<span class="result-label">LIVE OUTPUT</span>', unsafe_allow_html=True)
            log_ph = st.empty()
            log_lines = []

            def log(msg):
                log_lines.append(msg)
                log_ph.markdown(
                    f'<div class="output-block">{"<br>".join(log_lines[-40:])}</div>',
                    unsafe_allow_html=True,
                )

        # ── Run with timing ──
        t0 = time.time()
        state = {}

        try:
            import re
            from tools import web_search, scrape_url
            from agents import writer_chain, critic_chain

            # ── Step 1: Search ──
            log("▶ Starting web search...")
            render_steps("running", "idle", "idle", "idle")

            try:
                search_result = web_search.invoke(topic)
                state["search_results"] = search_result
                log(f"✓ Search complete · {len(search_result)} chars")
                preview_s1 = (search_result[:400] + "...") if len(search_result) > 400 else search_result
                render_steps("done", "idle", "idle", "idle", c1=preview_s1)
            except Exception as e:
                log(f"✗ Search error: {e}")
                state["search_results"] = ""
                render_steps("error", "idle", "idle", "idle", c1=str(e))

            if not state.get("search_results") or "Error" in state["search_results"]:
                log("⛔ Search failed. Pipeline stopped.")
                render_steps("error", "idle", "idle", "idle")
                st.stop()

            # ── Step 2: Scrape ──
            log("▶ Extracting URLs from results...")
            render_steps("done", "running", "idle", "idle", c1=preview_s1)

            urls = re.findall(r'https?://[^\s]+', state["search_results"])
            if not urls:
                log("✗ No URLs found. Pipeline stopped.")
                render_steps("done", "error", "idle", "idle")
                st.stop()

            log(f"▶ Scraping: {urls[0][:70]}...")

            try:
                scraped = scrape_url.invoke(urls[0])
                state["scraped_content"] = scraped
                log(f"✓ Scraped · {len(scraped)} chars")
                preview_s2 = (scraped[:400] + "...") if len(scraped) > 400 else scraped
                render_steps("done", "done", "idle", "idle", c1=preview_s1, c2=preview_s2)
            except Exception as e:
                log(f"✗ Scrape error: {e}")
                state["scraped_content"] = ""
                render_steps("done", "error", "idle", "idle")

            if not state.get("scraped_content") or "Could not" in state["scraped_content"]:
                log("⛔ Scraping failed. Pipeline stopped.")
                st.stop()

            # ── Step 3: Writer ──
            log("▶ Writer agent drafting report...")
            render_steps("done", "done", "running", "idle", c1=preview_s1, c2=preview_s2)

            research_combined = (
                f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                f"SCRAPED CONTENT:\n{state['scraped_content']}"
            )

            try:
                state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
                log(f"✓ Report generated · {len(state['report'])} chars")
                render_steps("done", "done", "done", "idle",
                             c1=preview_s1, c2=preview_s2,
                             c3=(state["report"][:300] + "..."))
            except Exception as e:
                log(f"✗ Writer error: {e}")
                state["report"] = "Error generating report."
                render_steps("done", "done", "error", "idle")

            # ── Step 4: Critic ──
            log("▶ Critic agent reviewing report...")
            render_steps("done", "done", "done", "running",
                         c1=preview_s1, c2=preview_s2,
                         c3=(state["report"][:300] + "..."))

            try:
                state["feedback"] = critic_chain.invoke({"report": state["report"]})
                log(f"✓ Feedback generated · {len(state['feedback'])} chars")
                render_steps("done", "done", "done", "done",
                             c1=preview_s1, c2=preview_s2,
                             c3=(state["report"][:300] + "..."),
                             c4=(state["feedback"][:300] + "..."))
            except Exception as e:
                log(f"✗ Critic error: {e}")
                state["feedback"] = "Error generating feedback."
                render_steps("done", "done", "done", "error")

            elapsed = round(time.time() - t0, 1)
            log(f"\n✅ Pipeline complete in {elapsed}s")
            st.session_state.result = state
            st.session_state.elapsed = elapsed

        except Exception as e:
            st.error(f"Fatal pipeline error: {e}")


# ── RESULTS ───────────────────────────────────────────────────────────────────
if st.session_state.result:
    result = st.session_state.result
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # Metrics
    st.markdown(f"""
    <div class="metric-row">
        <div class="metric">
            <div class="metric-val">{len(result.get('search_results',''))//100}</div>
            <div class="metric-key">Search Units</div>
        </div>
        <div class="metric">
            <div class="metric-val">{len(result.get('scraped_content',''))//100}</div>
            <div class="metric-key">Scraped Units</div>
        </div>
        <div class="metric">
            <div class="metric-val">{len(result.get('report','').split())}</div>
            <div class="metric-key">Report Words</div>
        </div>
        <div class="metric">
            <div class="metric-val">{st.session_state.elapsed}s</div>
            <div class="metric-key">Total Time</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Report + Feedback side by side
    r_col, f_col = st.columns([1, 1], gap="large")

    with r_col:
        st.markdown('<span class="result-label">GENERATED REPORT</span>', unsafe_allow_html=True)
        st.markdown(f'<div class="result-panel">{result.get("report", "No report generated.")}</div>',
                    unsafe_allow_html=True)

        st.download_button(
            "⬇ Download Report",
            data=result.get("report", ""),
            file_name="research_report.md",
            mime="text/markdown",
        )

    with f_col:
        st.markdown('<span class="result-label">CRITIC FEEDBACK</span>', unsafe_allow_html=True)
        st.markdown(f'<div class="result-panel">{result.get("feedback", "No feedback generated.")}</div>',
                    unsafe_allow_html=True)

        st.download_button(
            "⬇ Download Feedback",
            data=result.get("feedback", ""),
            file_name="critic_feedback.md",
            mime="text/markdown",
        )

    # Raw data expanders
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    with st.expander("🔍 RAW SEARCH RESULTS"):
        st.code(result.get("search_results", ""), language=None)
    with st.expander("🌐 RAW SCRAPED CONTENT"):
        st.code(result.get("scraped_content", "")[:3000], language=None)


# ── IDLE STATE ────────────────────────────────────────────────────────────────
elif not st.session_state.ran:
    st.markdown("""
    <div style="
        text-align: center;
        padding: 4rem 2rem;
        border: 1px dashed #2a2a3a;
        border-radius: 2px;
        margin-top: 1rem;
    ">
        <div style="
            font-family: 'Bebas Neue', cursive;
            font-size: 3.5rem;
            color: #2a2a3a;
            letter-spacing: 0.1em;
            line-height: 1;
            margin-bottom: 0.75rem;
        ">READY TO RESEARCH</div>
        <div style="
            font-family: 'DM Mono', monospace;
            font-size: 0.72rem;
            color: #444460;
            letter-spacing: 0.15em;
        ">
            ENTER A TOPIC ABOVE → CLICK RUN → WATCH THE AGENTS WORK
        </div>
    </div>
    """, unsafe_allow_html=True)