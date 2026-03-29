import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from research_agent import research_company
from visualizations import create_activity_heatmap

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

# Support Streamlit Cloud secrets as fallback
if not os.getenv("OPENAI_API_KEY"):
    try:
        os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass

st.set_page_config(
    page_title="Marketing Intelligence Platform",
    page_icon="📊",
    layout="wide",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');

  html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
    background-color: #00152D;
    color: #FFFFFF;
  }

  .header {
    display: flex;
    align-items: center;
    gap: 1.2rem;
    padding: 2rem 0 1rem;
    border-bottom: 1px solid #0a2a4a;
    margin-bottom: 2rem;
  }
  .header-text h1 {
    font-size: 1.8rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0;
  }
  .header-text p {
    color: #7a9cc0;
    font-size: 0.9rem;
    margin: 0;
  }

  div[data-testid="stTextInput"] input {
    background-color: #0a2240 !important;
    color: #FFFFFF !important;
    border: 1px solid #0a3a6a !important;
    border-radius: 8px !important;
    font-family: 'Poppins', sans-serif !important;
  }
  div[data-testid="stTextInput"] label {
    color: #7a9cc0 !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
  }
</style>

<div class="header">
  <div class="header-text">
    <h1>Marketing Intelligence Platform</h1>
    <p>AI-powered competitive analysis and market research automation</p>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("#### Enter the companies you want to analyze:")

# Session state to persist company count across reruns
if "num_companies" not in st.session_state:
    st.session_state.num_companies = 4

placeholders = ["e.g. Company A", "e.g. Company B", "e.g. Company C", "e.g. Company D"]

companies = []
for i in range(st.session_state.num_companies):
    hint = placeholders[i] if i < len(placeholders) else "e.g. Company name"
    name = st.text_input(f"Company {i + 1}", placeholder=hint, key=f"company_{i}")
    companies.append(name)

if st.button("＋ Add company"):
    st.session_state.num_companies += 1
    st.rerun()

companies = [c for c in companies if c.strip() != ""]

# Store results in session_state - pre-populate from saved JSON if available
if "results" not in st.session_state:
    import json
    json_path = os.path.join(os.path.dirname(__file__), "..", "data", "research_results.json")
    if os.path.exists(json_path):
        with open(json_path) as f:
            st.session_state.results = json.load(f)
    else:
        st.session_state.results = {}

st.markdown("<br>", unsafe_allow_html=True)
_, center, _ = st.columns([2, 1, 2])
with center:
    analyze_clicked = st.button("🔍 Analyze")

if analyze_clicked:
    if not companies:
        st.warning("Please enter at least one company name.")
    else:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        progress = st.progress(0, text="Starting analysis...")

        for i, company in enumerate(companies):
            progress.progress(
                int((i / len(companies)) * 100),
                text=f"Researching {company}... (this takes about 30 seconds per company)"
            )
            st.session_state.results[company] = research_company(client, company)

        progress.progress(100, text="✅ Done!")
        st.rerun()

# Display results if we have any stored in memory
if st.session_state.results:
    st.markdown("---")
    st.markdown("## Results")

    for company_name, data in st.session_state.results.items():

        st.markdown(f"### {data.get('company', company_name)}")

        tab_overview, tab_strategies, tab_quarters, tab_sources = st.tabs(["Overview", "Strategies", "Quarterly Breakdown", "Sources"])

        with tab_overview:
            st.write(data.get("overview", ""))

        with tab_strategies:
            strategies = data.get("strategies", "")
            if isinstance(strategies, list):
                st.write(" ".join(strategies))
            else:
                st.write(strategies)

        with tab_quarters:
            EFFORT_LABELS = {
                "product_launches":    ("🚀", "Product Launches"),
                "partnerships":        ("🤝", "Partnerships"),
                "events_and_conferences": ("🎤", "Events & Conferences"),
                "reports_and_research":("📄", "Reports & Research"),
                "awards_and_press":    ("🏆", "Awards & Press"),
            }
            for quarter in ["Q1", "Q2", "Q3", "Q4"]:
                qdata = data.get("quarters", {}).get(quarter, {})
                st.markdown(f"#### {quarter} 2025")

                # Brand perception — highlighted box
                perception = qdata.get("brand_perception") or qdata.get("brand_positioning", "")
                if perception:
                    st.markdown(f"""
                    <div style="background:#0a2240; border-left:4px solid #006AFF;
                                padding:0.7rem 1rem; border-radius:6px; margin-bottom:0.8rem;">
                        <span style="color:#7a9cc0; font-size:0.78rem; font-weight:600;
                                     text-transform:uppercase; letter-spacing:0.5px;">
                            Brand Perception this quarter</span><br>
                        <span style="color:#ffffff; font-size:0.95rem;">{perception}</span>
                    </div>
                    """, unsafe_allow_html=True)

                # Standout moment
                standout = qdata.get("standout_moment", "")
                if standout:
                    st.markdown(f"""
                    <div style="background:#0a2240; border-left:4px solid #FFB800;
                                padding:0.7rem 1rem; border-radius:6px; margin-bottom:0.8rem;">
                        <span style="color:#FFB800; font-size:0.78rem; font-weight:600;
                                     text-transform:uppercase; letter-spacing:0.5px;">
                            ⭐ Standout Moment</span><br>
                        <span style="color:#ffffff; font-size:0.95rem;">{standout}</span>
                    </div>
                    """, unsafe_allow_html=True)

                # Marketing efforts by category
                efforts = qdata.get("efforts", {})
                if not efforts and qdata.get("actions"):
                    efforts = {"product_launches": qdata["actions"]}

                has_efforts = any(efforts.get(k) for k in EFFORT_LABELS)
                if has_efforts:
                    st.markdown("<span style='color:#7a9cc0; font-size:0.82rem; font-weight:600;"
                                "text-transform:uppercase; letter-spacing:0.5px;'>Marketing Efforts</span>",
                                unsafe_allow_html=True)
                    for key, (icon, label) in EFFORT_LABELS.items():
                        items = efforts.get(key, [])
                        if items:
                            st.markdown(f"**{icon} {label}**")
                            for item in items:
                                st.markdown(f"<div style='color:#cbd5e1; padding-left:1rem;"
                                            f"margin-bottom:0.2rem;'>• {item}</div>",
                                            unsafe_allow_html=True)

                st.markdown("<hr style='border-color:#0a2a4a; margin:1rem 0;'>",
                            unsafe_allow_html=True)

        with tab_sources:
            sources = data.get("sources", [])
            if sources:
                st.markdown(
                    "<p style='color:#7a9cc0; font-size:0.85rem; margin-bottom:0.8rem;'>"
                    "Data sources used by the AI agent to build this analysis:</p>",
                    unsafe_allow_html=True,
                )
                for url in sources:
                    try:
                        from urllib.parse import urlparse
                        domain = urlparse(url).netloc.replace("www.", "")
                    except Exception:
                        domain = url
                    st.markdown(
                        f"<div style='padding:0.4rem 0; border-bottom:1px solid #0a2a4a;'>"
                        f"<span style='color:#7a9cc0; font-size:0.8rem;'>{domain}</span><br>"
                        f"<a href='{url}' target='_blank' style='color:#006AFF; font-size:0.85rem; "
                        f"word-break:break-all;'>{url}</a></div>",
                        unsafe_allow_html=True,
                    )
            else:
                st.write("No sources recorded for this company.")

        st.markdown("<br>", unsafe_allow_html=True)

    # Marketing Activity Heatmap
    if len(st.session_state.results) >= 2:
        st.markdown("---")
        st.markdown("## Marketing Activity Heatmap")
        st.markdown(
            "<p style='color:#7a9cc0; font-size:0.9rem;'>"
            "Number of marketing activities found per category, per company, across all 4 quarters of 2025. "
            "Hover over any cell to see the actual activities."
            "</p>",
            unsafe_allow_html=True,
        )
        fig_heatmap = create_activity_heatmap(list(st.session_state.results.values()))
        st.plotly_chart(fig_heatmap, use_container_width=True)

if st.session_state.results:
    st.markdown("---")
    if st.button("💾 Save results to JSON (use for PowerPoint)"):
        import json, os
        os.makedirs("data", exist_ok=True)
        with open("data/research_results.json", "w") as f:
            json.dump(st.session_state.results, f, indent=2, ensure_ascii=False)
        st.success("✅ Results saved to data/research_results.json — you can now regenerate the PowerPoint.")

st.markdown("""
<div style="
    position: fixed;
    bottom: 0; left: 0; right: 0;
    background-color: #00152D;
    border-top: 1px solid #0a2a4a;
    padding: 0.6rem 2rem;
    text-align: center;
    font-family: 'Poppins', sans-serif;
    font-size: 0.78rem;
    color: #FFFFFF;
    font-weight: 600;
    letter-spacing: 0.5px;
">
    Marketing Intelligence Platform &mdash; Built by Yael Azoulay
</div>
""", unsafe_allow_html=True)
