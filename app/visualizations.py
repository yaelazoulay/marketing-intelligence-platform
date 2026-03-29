import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Brand colors for each company
COLORS = ["#006AFF", "#FF6B35", "#00C49F", "#FFB800"]

# The 4 brand dimensions we score each company on
DIMENSIONS = [
    "Market Reach",
    "Innovation",
    "Thought Leadership",
    "Brand Awareness & PR",
]

DIMENSION_KEYS = [
    "market_reach",
    "innovation",
    "thought_leadership",
    "brand_awareness",
]


def create_timeline(companies_data: list) -> go.Figure:
    """
    Creates a marketing activity timeline.
    Each company is a row, each quarter is a column.
    Hovering over a dot shows the standout moment for that quarter.
    """
    quarters = ["Q1", "Q2", "Q3", "Q4"]
    quarter_x = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}

    fig = go.Figure()

    for i, company in enumerate(companies_data):
        color = COLORS[i % len(COLORS)]
        name = company.get("company", f"Company {i+1}")

        x_vals, y_vals, hover_vals = [], [], []

        for q in quarters:
            qdata = company.get("quarters", {}).get(q, {})
            standout = qdata.get("standout_moment", "No data")
            positioning = qdata.get("brand_positioning", "")
            actions = qdata.get("actions", [])

            x_vals.append(quarter_x[q])
            y_vals.append(name)
            hover_vals.append(
                f"<b>{name} — {q} 2025</b><br><br>"
                f"<b>⭐ Standout moment:</b><br>{standout}<br><br>"
                f"<b>🎯 Positioning:</b><br>{positioning}<br><br>"
                f"<b>Key activities:</b><br>" + "<br>".join(f"• {a}" for a in actions)
            )

        fig.add_trace(go.Scatter(
            x=x_vals,
            y=y_vals,
            mode="markers",
            name=name,
            marker=dict(size=20, color=color, symbol="circle"),
            hovertext=hover_vals,
            hoverinfo="text",
        ))

    fig.update_layout(
        height=350,
        paper_bgcolor="#00152D",
        plot_bgcolor="#0a2240",
        font=dict(color="white", family="Poppins, sans-serif"),
        xaxis=dict(
            tickvals=[1, 2, 3, 4],
            ticktext=["Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025"],
            gridcolor="#1a3a5a",
            tickfont=dict(size=13, color="#e2e8f0"),
        ),
        yaxis=dict(
            gridcolor="#1a3a5a",
            tickfont=dict(size=12, color="#e2e8f0"),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5,
        ),
        hovermode="closest",
        margin=dict(t=30, b=60, l=20, r=20),
    )

    return fig


def create_visualizations(companies_data: list) -> go.Figure:
    """
    Takes a list of company data dictionaries returned by research_company().
    Returns a Plotly figure with two charts:
    - Left: radar chart comparing brand dimensions
    - Right: bar chart showing activity count per quarter
    """

    fig = make_subplots(
        rows=1,
        cols=1,
        subplot_titles=("Brand Positioning Comparison",),
        specs=[[{"type": "polar"}]],
    )

    for i, company in enumerate(companies_data):
        color = COLORS[i % len(COLORS)]
        name = company.get("company", f"Company {i+1}")

        # ── LEFT: Radar chart ──────────────────────────────────────────
        dims = company.get("brand_dimensions", {})
        # Each dimension is now {"score": X, "reason": "..."} so we extract just the score
        scores = [dims.get(k, {}).get("score", 5) if isinstance(dims.get(k), dict) else dims.get(k, 5) for k in DIMENSION_KEYS]
        # Close the polygon by repeating the first value at the end
        scores_closed = scores + [scores[0]]
        labels_closed = DIMENSIONS + [DIMENSIONS[0]]

        fig.add_trace(
            go.Scatterpolar(
                r=scores_closed,
                theta=labels_closed,
                fill="toself",
                name=name,
                line_color=color,
                fillcolor=color,
                opacity=0.2,
                legendgroup=name,
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Scatterpolar(
                r=scores_closed,
                theta=labels_closed,
                mode="lines+markers",
                name=name,
                line_color=color,
                showlegend=False,
                legendgroup=name,
            ),
            row=1, col=1,
        )

    # ── Layout ────────────────────────────────────────────────────────
    fig.update_layout(
        height=500,
        paper_bgcolor="#00152D",
        plot_bgcolor="#00132D",
        font=dict(color="white", family="Poppins, sans-serif"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5,
        ),
        polar=dict(
            bgcolor="#0a2240",
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                tickfont=dict(size=9, color="#7a9cc0"),
                gridcolor="#1a3a5a",
            ),
            angularaxis=dict(
                tickfont=dict(size=10, color="#e2e8f0"),
                gridcolor="#1a3a5a",
            ),
        ),
    )

    fig.update_annotations(font=dict(size=13, color="#e2e8f0"), yshift=15)

    return fig


EFFORT_CATEGORIES = [
    ("product_launches",       "🚀 Product Launches"),
    ("partnerships",           "🤝 Partnerships"),
    ("events_and_conferences", "🎤 Events & Conferences"),
    ("reports_and_research",   "📄 Reports & Research"),
    ("awards_and_press",       "🏆 Awards & Press"),
]


def create_activity_heatmap(companies_data: list) -> go.Figure:
    """
    Heatmap showing how many marketing activities each company had
    per category across the full year (all 4 quarters combined).
    Rows = effort categories, Columns = companies.
    Color intensity = number of activities found.
    Hover = the actual activity descriptions.
    """
    companies = [d.get("company", f"Company {i+1}") for i, d in enumerate(companies_data)]
    cat_keys   = [k  for k, _ in EFFORT_CATEGORIES]
    cat_labels = [lbl for _, lbl in EFFORT_CATEGORIES]

    # Build matrix: z[i][j] = count of activities for category i, company j
    z        = []
    hover    = []

    for cat_key, cat_label in EFFORT_CATEGORIES:
        row_z     = []
        row_hover = []
        for company_data in companies_data:
            items = []
            for q in ["Q1", "Q2", "Q3", "Q4"]:
                efforts = company_data.get("quarters", {}).get(q, {}).get("efforts", {})
                # fallback to old actions list
                if not efforts and cat_key == "product_launches":
                    items += company_data.get("quarters", {}).get(q, {}).get("actions", [])
                else:
                    items += efforts.get(cat_key, [])
            row_z.append(len(items))
            bullets = "<br>".join(f"• {it}" for it in items) if items else "None found"
            row_hover.append(f"<b>{cat_label}</b><br>{bullets}")
        z.append(row_z)
        hover.append(row_hover)

    fig = go.Figure(go.Heatmap(
        z=z,
        x=companies,
        y=cat_labels,
        text=[[str(v) if v > 0 else "" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(size=14, color="white"),
        hovertext=hover,
        hoverinfo="text",
        colorscale=[
            [0.0,  "#0a2240"],
            [0.01, "#0d3060"],
            [0.3,  "#0050cc"],
            [0.6,  "#006AFF"],
            [1.0,  "#66aaff"],
        ],
        showscale=False,
        xgap=4,
        ygap=4,
    ))

    fig.update_layout(
        height=380,
        paper_bgcolor="#00152D",
        plot_bgcolor="#00152D",
        font=dict(color="white", family="Poppins, sans-serif"),
        margin=dict(t=20, b=20, l=10, r=10),
        xaxis=dict(
            side="top",
            tickfont=dict(size=12, color="#e2e8f0"),
            tickangle=0,
        ),
        yaxis=dict(
            tickfont=dict(size=11, color="#e2e8f0"),
            autorange="reversed",
        ),
    )

    return fig
