# Quick Start Guide

## Setup (5 minutes)

### 1. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure OpenAI API

```bash
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-your-actual-key
```

### 3. Run the pipeline

```bash
python run_pipeline.py
```

The PowerPoint will open automatically when complete.

---

## What Gets Generated

After running the pipeline, you'll find:

```
presentation/
  ├── Marketing_Intelligence_Report.pptx  # Main output
  ├── radar_chart.png                     # Brand dimension comparison
  └── activity_heatmap.png                # Marketing activity heatmap

data/
  └── research_results.json               # AI research output (cached)
```

---

## Customize the Analysis

### Change which companies to research

Edit `run_pipeline.py`:

```python
COMPANIES = ["Your Company 1", "Your Company 2", "Your Company 3", "Your Company 4"]
```

### Modify the research prompt

Edit `app/research_agent.py` — customize what data the AI agent extracts.

### Adjust slide styling

Edit `presentation/generate_pptx.py` — change colors, fonts, or layouts.

---

## Troubleshooting

**Error: OpenAI API key not found**
- Make sure you created `.env` file (not just `.env.example`)
- Verify your API key starts with `sk-`

**Error: No module named 'openpyxl' or 'matplotlib'**
- Run `pip install -r requirements.txt` again
- Make sure your virtual environment is activated

---

## Run Individual Components

Don't want to run the full pipeline? Run stages independently:

```bash
# Just rebuild PowerPoint (uses cached data)
python presentation/generate_pptx.py

# Launch interactive Streamlit app
streamlit run app/main.py
```

---

## Project Timeline

This project demonstrates:
- AI agent development (OpenAI API + web search)
- Automated presentation generation
- Interactive web dashboard

Total lines of code: **~1,500 lines** across core modules.
