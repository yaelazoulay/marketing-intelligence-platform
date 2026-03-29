# Marketing Intelligence Platform

**AI-Powered Competitive Analysis & Automated Reporting System**

Built by [Yael Azoulay](https://linkedin.com/in/yael-azoulay-data-ai-analyst)

---

## What This Project Does

This is a fully automated **AI-powered marketing intelligence pipeline** that:

1. **Researches companies** using a live web-search AI agent (OpenAI API + web search)
2. **Extracts competitive intelligence** including brand positioning, marketing strategies, and quarterly activities
3. **Generates a complete PowerPoint presentation** with speaker notes, visualizations, and strategic recommendations — entirely from code

The entire pipeline runs with a single command and produces a professional, ready-to-present competitive analysis deck.

---

## Live Demo

🚀 **[Try the Streamlit App](#)** *(coming soon)*

---

## Key Features

### 1. AI Research Agent
- Uses OpenAI's `gpt-4o` with live web search capability
- Extracts structured data: company overview, quarterly marketing activities, brand dimension scores
- Returns validated JSON for downstream processing

### 2. Competitive Intelligence Extraction
- AI agent extracts structured data: company overview, marketing strategies, quarterly activities, brand dimension scores
- Returns validated JSON for downstream processing

### 3. Automated Presentation Generation
- Programmatically builds PowerPoint slides using `python-pptx`
- Custom layouts, data visualizations, and dynamic content injection
- Generates speaker notes automatically from research data

### 4. Interactive Dashboard
- Streamlit web interface for live competitor research
- Real-time AI agent execution with progress tracking
- Exportable JSON outputs for the reporting pipeline

---

## Project Structure

```
.
├── run_pipeline.py             # 🚀 Entry point — runs the full pipeline
│
├── app/
│   ├── research_agent.py       # AI agent: web search + structured JSON output
│   ├── main.py                 # Streamlit app (interactive demo)
│   └── visualizations.py       # Chart generation for the app
│
├── presentation/
│   └── generate_pptx.py        # Full PowerPoint builder (python-pptx)
│
├── data/
│   └── research_results.json   # AI research output (generated)
│
└── requirements.txt
```

---

## How to Run

### 1. Clone and set up

```bash
git clone https://github.com/yourusername/marketing-intelligence-platform.git
cd marketing-intelligence-platform

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add your OpenAI API key

```bash
cp .env.example .env
# Edit .env and add your key: OPENAI_API_KEY=sk-...
```

### 3. Run the full pipeline

```bash
python run_pipeline.py
```

This will:
- Call the AI research agent for each company (~30 seconds per company with live web search)
- Generate brand dimension comparisons and visualizations
- Build the PowerPoint and open it

**Note:** The pipeline uses generic company names (Company A, B, C, D) by default. You can modify `COMPANIES` in `run_pipeline.py` to analyze any companies you want.

### 4. Regenerate PowerPoint from cached data (no API call needed)

```bash
python presentation/generate_pptx.py
```

### 5. Launch the interactive Streamlit app

```bash
streamlit run app/main.py
```

---

## Tech Stack

| Tool | Usage |
|------|-------|
| `openai` (gpt-4o + web_search) | Live web research agent |
| `python-pptx` | PowerPoint generation from code |
| `matplotlib` | Brand comparison visualizations |
| `plotly` | Interactive visualizations for Streamlit |
| `streamlit` | Interactive demo app |
| `numpy` | Numerical computations |

---

## What I Learned Building This

This project demonstrates:

- **LLM Agent Design** — Architecting prompts with structured JSON schemas and validation rules
- **API Integration** — Working with OpenAI's Responses API and web search tools
- **Data Pipeline Architecture** — Chaining multiple processing stages (research → visualization → presentation)
- **Presentation Automation** — Programmatic slide generation with custom layouts using python-pptx
- **Competitive Intelligence** — Extracting and structuring competitive insights from web research
- **Full-Stack Development** — Backend (AI agent), visualization (Matplotlib/Plotly), and frontend (Streamlit)

---

## Sample Output

The pipeline generates a presentation covering:

| Slides | Content |
|--------|---------|
| 1–2 | Title + Agenda |
| 3+ | Company analysis slides (Overview + Brand Scores for each company researched) |
| Final slides | Radar chart comparing companies + Activity heatmap + Strategic recommendations |

All slides include automated speaker notes generated from the research data.

---

## Configuration

You can customize the analysis by modifying:

- **Companies to research**: Edit `COMPANIES` list in `run_pipeline.py`
- **Brand dimensions**: Modify `DIMENSION_KEYS` in `presentation/generate_pptx.py`
- **AI prompt**: Customize research criteria in `app/research_agent.py`
- **Slide styling**: Update colors and layouts in `presentation/generate_pptx.py`

---

## Requirements

- Python 3.8+
- OpenAI API key (for the research agent)
- Dependencies listed in `requirements.txt`

---

## License

MIT License - feel free to use this project as a template for your own marketing intelligence systems.

---

## Contact

**Yael Azoulay**
- LinkedIn: [linkedin.com/in/yael-azoulay-data-ai-analyst](https://linkedin.com/in/yael-azoulay-data-ai-analyst)
- Email: yaelazoulay97@gmail.com

---

*This project was built to demonstrate AI agent development, data pipeline architecture, and automated business intelligence reporting capabilities.*
