import streamlit as st
import re
import time
from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# ── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="NeuroResearch AI • Multi-Agent Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom Glassmorphic Dark CSS ──────────────────────────────
st.markdown("""
<style>
    /* Global Background */
    .stApp {
        background: radial-gradient(circle at 12% 10%, #151c3d 0%, #070a14 48%, #030408 100%);
        color: #e6ecff;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}

    /* Hero Banner with Split Visual */
    .hero-wrapper {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 2rem;
        padding: 2rem 2.4rem;
        border-radius: 22px;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.16), rgba(6, 182, 212, 0.08));
        border: 1px solid rgba(139, 92, 246, 0.35);
        backdrop-filter: blur(16px);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.5);
        margin-bottom: 1.6rem;
    }
    .hero-left { flex: 1.4; }
    .hero-right { flex: 0.75; display: flex; justify-content: center; }

    .hero-badge {
        display: inline-block;
        padding: 0.3rem 0.9rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #67e8f9;
        background: rgba(6, 182, 212, 0.14);
        border: 1px solid rgba(6, 182, 212, 0.4);
        margin-bottom: 0.85rem;
    }
    .hero-title {
        font-size: clamp(1.85rem, 3.2vw, 2.7rem);
        font-weight: 800;
        letter-spacing: -0.025em;
        line-height: 1.1;
        margin: 0;
        background: linear-gradient(90deg, #ffffff, #a5b4fc, #67e8f9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.03rem;
        line-height: 1.55;
        margin-top: 0.75rem;
        margin-bottom: 0;
    }

    /* Live Agent Status Cards */
    .agent-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 16px;
        padding: 1.1rem 1rem;
        text-align: center;
        transition: all 0.25s ease;
        min-height: 138px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .agent-card.active {
        border-color: #38bdf8;
        background: linear-gradient(180deg, rgba(14, 165, 233, 0.18), rgba(15, 23, 42, 0.85));
        box-shadow: 0 0 28px rgba(56, 189, 248, 0.3);
        transform: translateY(-3px);
    }
    .agent-card.done {
        border-color: rgba(52, 211, 153, 0.55);
        background: linear-gradient(180deg, rgba(16, 185, 129, 0.14), rgba(15, 23, 42, 0.82));
    }
    .agent-name {
        font-weight: 700;
        font-size: 0.94rem;
        color: #f8fafc;
        margin-top: 0.45rem;
    }
    .agent-role {
        font-size: 0.76rem;
        color: #94a3b8;
        margin-top: 0.15rem;
    }
    .agent-state {
        margin-top: 0.55rem;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
    }
    .state-idle { background: rgba(148, 163, 184, 0.15); color: #94a3b8; }
    .state-active { background: rgba(56, 189, 248, 0.2); color: #7dd3fc; }
    .state-done { background: rgba(52, 211, 153, 0.2); color: #6ee7b7; }

    /* Glass Content Card */
    .glass-card {
        background: rgba(15, 23, 42, 0.68);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 18px;
        padding: 1.6rem 1.8rem;
        backdrop-filter: blur(12px);
        box-shadow: 0 10px 36px rgba(0, 0, 0, 0.35);
        margin-bottom: 1.2rem;
    }

    /* Circular Score Gauge */
    .gauge-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 1.5rem;
        border-radius: 18px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(52, 211, 153, 0.35);
    }
    .gauge-label {
        margin-top: 0.75rem;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #94a3b8;
    }

    /* Primary Button */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #6366f1, #06b6d4);
        color: #ffffff;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.6rem;
        font-weight: 700;
        font-size: 0.98rem;
        box-shadow: 0 6px 24px rgba(99, 102, 241, 0.42);
        transition: all 0.2s ease;
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 30px rgba(6, 182, 212, 0.55);
    }

    /* Text Input */
    div[data-baseweb="input"] {
        background-color: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
        border-radius: 12px !important;
        color: #f8fafc !important;
        min-height: 48px;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #67e8f9 !important;
        box-shadow: 0 0 0 2px rgba(103, 232, 249, 0.2) !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(6, 9, 18, 0.94);
        border-right: 1px solid rgba(148, 163, 184, 0.14);
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding-top: 1.2rem;
    }
    section[data-testid="stSidebar"] hr {
        margin: 0.7rem 0;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(15, 23, 42, 0.55);
        padding: 6px;
        border-radius: 14px;
        border: 1px solid rgba(148, 163, 184, 0.16);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        color: #94a3b8;
        font-weight: 600;
        padding: 8px 18px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.4), rgba(6, 182, 212, 0.28)) !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Embedded SVG Graphics (Zero broken links) ─────────────────
HERO_SVG = """
<svg width="210" height="150" viewBox="0 0 210 150" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="g1" x1="0" y1="0" x2="210" y2="150" gradientUnits="userSpaceOnUse">
      <stop stop-color="#818cf8"/>
      <stop offset="1" stop-color="#22d3ee"/>
    </linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <line x1="40" y1="75" x2="105" y2="30" stroke="url(#g1)" stroke-width="2" opacity="0.7"/>
  <line x1="40" y1="75" x2="105" y2="120" stroke="url(#g1)" stroke-width="2" opacity="0.7"/>
  <line x1="105" y1="30" x2="170" y2="75" stroke="url(#g1)" stroke-width="2" opacity="0.7"/>
  <line x1="105" y1="120" x2="170" y2="75" stroke="url(#g1)" stroke-width="2" opacity="0.7"/>
  <line x1="40" y1="75" x2="170" y2="75" stroke="#67e8f9" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.6"/>
  <circle cx="40" cy="75" r="16" fill="#0f172a" stroke="#6366f1" stroke-width="3" filter="url(#glow)"/>
  <circle cx="105" cy="30" r="16" fill="#0f172a" stroke="#22d3ee" stroke-width="3" filter="url(#glow)"/>
  <circle cx="105" cy="120" r="16" fill="#0f172a" stroke="#a78bfa" stroke-width="3" filter="url(#glow)"/>
  <circle cx="170" cy="75" r="18" fill="#0f172a" stroke="#34d399" stroke-width="3" filter="url(#glow)"/>
  <text x="40" y="80" text-anchor="middle" fill="#fff" font-size="13">🔍</text>
  <text x="105" y="35" text-anchor="middle" fill="#fff" font-size="13">📄</text>
  <text x="105" y="125" text-anchor="middle" fill="#fff" font-size="13">✍️</text>
  <text x="170" y="80" text-anchor="middle" fill="#fff" font-size="14">⚖️</text>
</svg>
"""

AGENT_META = [
    ("search", "1. Search Agent", "Tavily Live Web Search", "🔍"),
    ("reader", "2. Reader Agent", "Deep Page Extraction", "📄"),
    ("writer", "3. Writer Chain", "Structured Synthesis", "✍️"),
    ("critic", "4. Critic Chain", "Quality & Accuracy Review", "⚖️"),
]


def render_agent_cards(placeholders, statuses):
    """Updates all 4 live agent status cards."""
    for (key, name, role, icon), ph in zip(AGENT_META, placeholders):
        st_code = statuses.get(key, "idle")
        if st_code == "active":
            cls, badge_cls, badge_txt = "active", "state-active", "● Running..."
        elif st_code == "done":
            cls, badge_cls, badge_txt = "done", "state-done", "✓ Complete"
        else:
            cls, badge_cls, badge_txt = "", "state-idle", "Standby"

        ph.markdown(
            f'<div class="agent-card {cls}">'
            f'<div style="font-size:1.7rem;">{icon}</div>'
            f'<div class="agent-name">{name}</div>'
            f'<div class="agent-role">{role}</div>'
            f'<div class="agent-state {badge_cls}">{badge_txt}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


def extract_score_value(feedback: str):
    match = re.search(r"Score:\s*([0-9]+(?:\.[0-9]+)?)\s*/\s*10", feedback, re.IGNORECASE)
    if match:
        val = float(match.group(1))
        return val, f"{match.group(1)}/10"
    return 0.0, "N/A"


def render_score_gauge(score_val: float, score_label: str) -> str:
    pct = max(0, min(100, (score_val / 10.0) * 100))
    color = "#34d399" if score_val >= 7.5 else ("#fbbf24" if score_val >= 5 else "#f87171")
    r = 46
    circ = 2 * 3.14159 * r
    offset = circ * (1 - pct / 100)
    return (
        f'<div class="gauge-box">'
        f'<svg width="120" height="120" viewBox="0 0 120 120">'
        f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="rgba(148,163,184,0.2)" stroke-width="10"/>'
        f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="{color}" stroke-width="10" '
        f'stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{offset:.1f}" '
        f'transform="rotate(-90 60 60)"/>'
        f'<text x="60" y="66" text-anchor="middle" fill="#ffffff" font-size="22" font-weight="800">{score_label}</text>'
        f'</svg>'
        f'<div class="gauge-label">Critic Quality Score</div>'
        f'</div>'
    )


# ── Session State ─────────────────────────────────────────────
if "result" not in st.session_state:
    st.session_state.result = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""
if "topic_input" not in st.session_state:
    st.session_state.topic_input = "The impact of artificial intelligence on healthcare"
if "statuses" not in st.session_state:
    st.session_state.statuses = {k: "idle" for k, _, _, _ in AGENT_META}

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚡ Quick Topics")
    st.caption("Click any topic to load it instantly:")
    sample_topics = [
        "Impact of AI agents on software engineering in 2026",
        "Future of quantum computing in cybersecurity",
        "Electric vehicles adoption trends in India",
        "How generative AI is transforming healthcare",
    ]
    for sample in sample_topics:
        if st.button(f"→ {sample}", key=sample, use_container_width=True):
            st.session_state.topic_input = sample

    st.markdown("---")
    st.markdown("### 🧩 Pipeline Flow")
    st.markdown(
        "1. **Search Agent** → Finds top web sources\n"
        "2. **Reader Agent** → Scrapes clean article text\n"
        "3. **Writer Chain** → Synthesizes structured report\n"
        "4. **Critic Chain** → Reviews & scores output"
    )

    st.markdown("---")
    st.caption("LangChain • OpenAI GPT-4o-mini • Tavily")
    st.caption("Built by **Jayant Sharma** • [GitHub Repo](https://github.com/jayantsharma18/Langchain-Multi-agent-research-system)")

# ── Hero Banner ───────────────────────────────────────────────
hero_svg_inline = " ".join(HERO_SVG.split())

st.markdown(
    f'<div class="hero-wrapper">'
    f'<div class="hero-left">'
    f'<div class="hero-badge">⚡ Autonomous Multi-Agent System</div>'
    f'<h1 class="hero-title">NeuroResearch AI</h1>'
    f'<p class="hero-subtitle">Enter any topic and watch four specialized AI agents collaborate live — searching the web, scraping deep articles, drafting a polished report, and critiquing their own work.</p>'
    f'</div>'
    f'<div class="hero-right">{hero_svg_inline}</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ── Live Agent Pipeline Row ───────────────────────────────────
cols = st.columns(4)
card_placeholders = [c.empty() for c in cols]
render_agent_cards(card_placeholders, st.session_state.statuses)

st.markdown("<br>", unsafe_allow_html=True)

# ── Search Input Bar ──────────────────────────────────────────
col_in, col_btn = st.columns([4, 1.25])
with col_in:
    topic = st.text_input(
        "Research Topic",
        value=st.session_state.topic_input,
        placeholder="e.g. Latest breakthroughs in solid-state batteries...",
        label_visibility="collapsed",
    )
with col_btn:
    run_clicked = st.button("🚀 Launch Research", use_container_width=True)

# ── Live Step-by-Step Execution ───────────────────────────────
if run_clicked:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.topic_input = topic.strip()
        clean_topic = topic.strip()
        state = {}
        start_time = time.time()

        try:
            # Step 1: Search Agent
            st.session_state.statuses = {"search": "active", "reader": "idle", "writer": "idle", "critic": "idle"}
            render_agent_cards(card_placeholders, st.session_state.statuses)
            search_agent = build_search_agent()
            search_result = search_agent.invoke({
                "messages": [("user", f"Find recent, reliable and detailed information about: {clean_topic}")]
            })
            state["search_results"] = search_result["messages"][-1].content

            # Step 2: Reader Agent
            st.session_state.statuses = {"search": "done", "reader": "active", "writer": "idle", "critic": "idle"}
            render_agent_cards(card_placeholders, st.session_state.statuses)
            reader_agent = build_reader_agent()
            scraper_result = reader_agent.invoke({
                "messages": [(
                    "user",
                    f"Based on the following search results about '{clean_topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_results'][:800]}"
                )]
            })
            state["scraped_content"] = scraper_result["messages"][-1].content

            # Step 3: Writer Chain
            st.session_state.statuses = {"search": "done", "reader": "done", "writer": "active", "critic": "idle"}
            render_agent_cards(card_placeholders, st.session_state.statuses)
            research_combined = (
                f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
            )
            state["report"] = writer_chain.invoke({
                "topic": clean_topic,
                "research": research_combined,
            })

            # Step 4: Critic Chain
            st.session_state.statuses = {"search": "done", "reader": "done", "writer": "done", "critic": "active"}
            render_agent_cards(card_placeholders, st.session_state.statuses)
            state["feedback"] = critic_chain.invoke({
                "report": state["report"],
            })

            # All Complete
            st.session_state.statuses = {"search": "done", "reader": "done", "writer": "done", "critic": "done"}
            render_agent_cards(card_placeholders, st.session_state.statuses)

            st.session_state.result = state
            st.session_state.last_topic = clean_topic
            st.session_state.elapsed = round(time.time() - start_time, 1)
            st.toast(f"Research complete in {st.session_state.elapsed}s!", icon="✅")

        except Exception as e:
            st.error(f"Pipeline error: {str(e)}")

# ── Results Dashboard ─────────────────────────────────────────
if st.session_state.result:
    res = st.session_state.result
    score_val, score_label = extract_score_value(res.get("feedback", ""))
    word_count = len(res.get("report", "").split())

    st.markdown("<br>", unsafe_allow_html=True)

    # Top Metrics Row
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("⏱️ Total Runtime", f"{st.session_state.get('elapsed', 0)}s")
    with m2:
        st.metric("📝 Report Length", f"{word_count} words")
    with m3:
        st.metric("⚖️ Critic Score", score_label)

    st.markdown("<br>", unsafe_allow_html=True)

    # Tabs
    tab_report, tab_critic, tab_scraped, tab_search = st.tabs([
        "📑 Final Report",
        "⚖️ Critic Review",
        "📄 Scraped Content",
        "🔍 Raw Search Results",
    ])

    with tab_report:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(res.get("report", "No report generated."))
        st.markdown('</div>', unsafe_allow_html=True)

        safe_name = re.sub(r"[^a-zA-Z0-9]+", "_", st.session_state.last_topic.lower())[:30]
        st.download_button(
            label="⬇️ Download Report as Markdown (.md)",
            data=res.get("report", ""),
            file_name=f"research_report_{safe_name}.md",
            mime="text/markdown",
        )

    with tab_critic:
        g_col, r_col = st.columns([1, 2.5])
        with g_col:
            st.markdown(render_score_gauge(score_val, score_label), unsafe_allow_html=True)
        with r_col:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown(res.get("feedback", "No feedback generated."))
            st.markdown('</div>', unsafe_allow_html=True)

    with tab_scraped:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(res.get("scraped_content", "No scraped content available."))
        st.markdown('</div>', unsafe_allow_html=True)

    with tab_search:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.text(res.get("search_results", "No search results available."))
        st.markdown('</div>', unsafe_allow_html=True)
