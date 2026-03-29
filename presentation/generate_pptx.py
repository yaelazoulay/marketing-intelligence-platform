"""
Presentation Generator
Generates a PowerPoint presentation combining competitor research and advertiser data analysis.
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ── Brand colors ───────────────────────────────────────────────────────────────
NAVY   = RGBColor(0x00, 0x15, 0x2D)
BLUE   = RGBColor(0x00, 0x6A, 0xFF)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GRAY   = RGBColor(0x94, 0xA3, 0xB8)
LIGHT  = RGBColor(0xE2, 0xE8, 0xF0)
ORANGE = RGBColor(0xFF, 0x6B, 0x35)
GREEN  = RGBColor(0x00, 0xC4, 0x9F)
YELLOW = RGBColor(0xFF, 0xB8, 0x00)

COMPANY_COLORS = [BLUE, ORANGE, GREEN, YELLOW]

DIMENSIONS     = ["Market\nReach", "Innovation", "Thought\nLeadership", "Brand\nAwareness & PR"]
DIMENSION_KEYS = ["market_reach", "innovation", "thought_leadership", "brand_awareness"]

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


# ── Helpers ────────────────────────────────────────────────────────────────────

def add_notes(slide, text):
    notes_frame = slide.notes_slide.notes_text_frame
    notes_frame.text = text


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, text, left, top, width, height,
             font_size=14, bold=False, color=WHITE,
             align=PP_ALIGN.LEFT, italic=False, v_align=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf  = box.text_frame
    tf.word_wrap = True
    if v_align is not None:
        tf.vertical_anchor = v_align
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.italic = italic
    return box


def add_rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(1, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def score_val(v):
    return v["score"] if isinstance(v, dict) else v


# ── Radar chart and heatmap (saved as PNG) ─────────────────────────────────────

def make_activity_heatmap(results, path):
    """Generate a marketing activity heatmap as a PNG."""
    companies  = list(results.keys())
    cat_keys   = ["product_launches", "partnerships", "events_and_conferences",
                  "reports_and_research", "awards_and_press"]
    cat_labels = ["Product Launches", "Partnerships", "Events & Conferences",
                  "Reports & Research", "Awards & Press"]

    z = []
    for cat_key in cat_keys:
        row = []
        for company_data in results.values():
            count = sum(
                len(company_data.get("quarters", {}).get(q, {}).get("efforts", {}).get(cat_key, []))
                for q in ["Q1", "Q2", "Q3", "Q4"]
            )
            row.append(count)
        z.append(row)

    n_rows = len(cat_keys)
    n_cols = len(companies)
    cell_w, cell_h = 2.2, 0.9
    gap = 0.08

    fig_w = n_cols * cell_w + 2.5
    fig_h = n_rows * cell_h + 0.9
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("#00152D")
    ax.set_facecolor("#00152D")
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.axis("off")

    max_val = max(max(row) for row in z) or 1

    label_x = 2.2
    start_x = label_x + 0.15
    start_y = 0.35

    # Column headers
    for j, company in enumerate(companies):
        cx = start_x + j * cell_w + cell_w / 2
        cy = fig_h - 0.22
        ax.text(cx, cy, company, color="#e2e8f0", fontsize=11,
                fontweight="bold", ha="center", va="center")

    # Rows
    for i, (cat_label, row) in enumerate(zip(cat_labels, z)):
        cy = fig_h - start_y - (i + 1) * cell_h

        # Row label
        ax.text(label_x - 0.1, cy + cell_h / 2 - gap, cat_label,
                color="#e2e8f0", fontsize=10, ha="right", va="center")

        for j, val in enumerate(row):
            cx = start_x + j * cell_w
            intensity = val / max_val
            r = int(0x0a + (0x00 - 0x0a) * intensity)
            g = int(0x22 + (0x6A - 0x22) * intensity)
            b = int(0x40 + (0xFF - 0x40) * intensity)
            cell_color = f"#{r:02x}{g:02x}{b:02x}"

            rect = plt.Rectangle(
                (cx + gap, cy + gap),
                cell_w - 2 * gap, cell_h - 2 * gap,
                facecolor=cell_color,
                edgecolor="#00152D",
                linewidth=2,
            )
            ax.add_patch(rect)

            text_color = "white" if val > 0 else "#3a5a7a"
            label = str(val) if val > 0 else "–"
            ax.text(cx + cell_w / 2, cy + cell_h / 2,
                    label, color=text_color, fontsize=14,
                    fontweight="bold", ha="center", va="center")

    plt.tight_layout(pad=0.2)
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor="#00152D")
    plt.close()


def make_radar_chart(results, path):
    companies = list(results.keys())
    colors_hex = ["#006AFF", "#FF6B35", "#00C49F", "#FFB800"]

    N = len(DIMENSION_KEYS)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7, 6), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor("#00152D")
    ax.set_facecolor("#0a2240")
    ax.spines["polar"].set_color("#1a3a5a")
    ax.tick_params(colors="#e2e8f0")
    ax.set_yticklabels([])
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(DIMENSIONS, color="#e2e8f0", size=9)
    ax.set_ylim(0, 10)
    ax.yaxis.grid(color="#1a3a5a")
    ax.xaxis.grid(color="#1a3a5a")

    linestyles = ["-", "--", "-.", ":"]
    for i, (company, data) in enumerate(results.items()):
        dims = data.get("brand_dimensions", {})
        scores = [score_val(dims.get(k, 5)) for k in DIMENSION_KEYS]
        scores += scores[:1]
        color = colors_hex[i % len(colors_hex)]
        ls = linestyles[i % len(linestyles)]
        ax.plot(angles, scores, color=color, linewidth=2.5, label=company,
                linestyle=ls, zorder=3 + i)
        ax.fill(angles, scores, color=color, alpha=0.05)
        for angle, score in zip(angles[:-1], scores[:-1]):
            ax.text(angle, score + 0.55, str(score),
                    color=color, fontsize=8, fontweight="bold",
                    ha="center", va="center")

    ax.legend(loc="upper right", bbox_to_anchor=(1.38, 1.15),
              facecolor="#00152D", edgecolor="#1a3a5a",
              labelcolor="#e2e8f0", fontsize=9)

    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor="#00152D")
    plt.close()




RECOMMENDATIONS = [
    ("Close the Thought Leadership gap",
     "Invest in publishing market research reports and benchmark data to establish authority in the industry. Companies with strong thought leadership scores consistently publish quarterly research and host educational events."),
    ("Amplify product innovation in marketing",
     "New product launches should be accompanied by aggressive PR campaigns and industry event presence to maximize visibility and brand awareness. Innovation alone isn't enough without marketing behind it."),
    ("Invest in Brand Awareness & PR",
     "Increase presence at major industry events and pursue awards strategy to close perception gaps with leading competitors. Award wins and analyst recognition significantly boost credibility with enterprise clients."),
    ("Build strategic partnerships for market expansion",
     "Strategic partnerships (particularly with major platforms and publishers) appear consistently in successful competitor strategies. These partnerships create immediate market access and credibility."),
    ("Develop a strong content marketing program",
     "Companies with the highest brand scores publish regular industry reports, host webinars, and create educational content. This establishes thought leadership and generates quality leads."),
]


# ── Slide builders ─────────────────────────────────────────────────────────────

def slide_title(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_rect(slide, Inches(0), Inches(5.5), SLIDE_W, Inches(0.04), BLUE)
    add_text(slide, title, Inches(0.5), Inches(2.2), Inches(12), Inches(1.5),
             font_size=36, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    add_text(slide, subtitle, Inches(0.5), Inches(3.8), Inches(10), Inches(0.6),
             font_size=16, color=GRAY, align=PP_ALIGN.LEFT)
    add_notes(slide,
        "This presentation demonstrates an automated marketing intelligence system.\n\n"
        "The presentation is built from:\n"
        "- AI-powered competitive research using OpenAI API with live web search\n"
        "- Strategic insights extracted from competitive intelligence\n\n"
        "All slides, charts, and speaker notes were generated programmatically from code."
    )


def slide_agenda(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_text(slide, "Agenda", Inches(0.5), Inches(0.3), Inches(12), Inches(0.7),
             font_size=28, bold=True, color=WHITE)
    add_rect(slide, Inches(0.5), Inches(1.1), Inches(12.3), Inches(0.03), BLUE)

    items = [
        ("Part 1", "Competitor Marketing Analysis", "Brand positioning, 2025 strategy, and quarterly breakdown for researched companies"),
        ("Part 2", "Strategic Recommendations", "Data-driven recommendations based on competitive intelligence"),
    ]

    for i, (part, heading, desc) in enumerate(items):
        top = Inches(1.4 + i * 2.2)
        add_rect(slide, Inches(0.5), top, Inches(0.06), Inches(1.2), BLUE)
        add_text(slide, part, Inches(0.8), top, Inches(2), Inches(0.4),
                 font_size=11, bold=True, color=BLUE)
        add_text(slide, heading, Inches(0.8), top + Inches(0.35), Inches(11), Inches(0.5),
                 font_size=18, bold=True, color=WHITE)
        add_text(slide, desc, Inches(0.8), top + Inches(0.85), Inches(11), Inches(0.5),
                 font_size=12, color=GRAY)
    add_notes(slide,
        "The presentation is structured in two parts:\n\n"
        "Part 1: Competitive landscape analysis using AI-powered web research\n"
        "Part 2: Strategic recommendations based on competitive intelligence"
    )


EFFORT_META = [
    ("product_launches",       "🚀", "Product Launches"),
    ("partnerships",           "🤝", "Partnerships"),
    ("events_and_conferences", "🎤", "Events & Conferences"),
    ("reports_and_research",   "📄", "Reports & Research"),
    ("awards_and_press",       "🏆", "Awards & Press"),
]


def slide_quarterly_breakdown(prs, data, color):
    """Overview slide per company."""
    company  = data.get("company", "")
    slide    = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)

    DARK_CARD  = RGBColor(0x0a, 0x22, 0x40)
    STRIP_W    = Inches(1.05)
    X0         = Inches(1.25)
    CW         = SLIDE_W - X0 - Inches(0.25)

    # Left accent strip
    add_rect(slide, Inches(0), Inches(0), STRIP_W, SLIDE_H, color)
    cx, cy = STRIP_W / 2, SLIDE_H / 2
    vbox = add_text(slide, company.upper(),
                    cx - SLIDE_H / 2, cy - STRIP_W / 2, SLIDE_H, STRIP_W,
                    font_size=22, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, v_align=MSO_ANCHOR.MIDDLE)
    vbox.rotation = 270
    add_rect(slide, Inches(0.15), Inches(0.3),  Inches(0.75), Inches(0.03), WHITE)
    add_rect(slide, Inches(0.15), Inches(7.17), Inches(0.75), Inches(0.03), WHITE)

    # Header
    add_text(slide, company,
             X0, Inches(0.12), CW, Inches(0.65),
             font_size=40, bold=True, color=WHITE, v_align=MSO_ANCHOR.MIDDLE)

    add_rect(slide, X0, Inches(0.78), Inches(2.5), Inches(0.05), color)
    add_rect(slide, X0 + Inches(2.65), Inches(0.78), CW - Inches(2.65), Inches(0.05),
             RGBColor(0x1a, 0x3a, 0x5a))

    # Two info cards (Overview | Strategy)
    INFO_TOP  = Inches(0.96)
    INFO_H    = SLIDE_H - INFO_TOP - Inches(0.15)
    HALF_W    = (CW - Inches(0.2)) / 2

    # Overview card
    add_rect(slide, X0, INFO_TOP, HALF_W, INFO_H, DARK_CARD)
    add_rect(slide, X0, INFO_TOP, HALF_W, Inches(0.04), color)

    add_text(slide, "COMPANY OVERVIEW",
             X0 + Inches(0.2), INFO_TOP + Inches(0.12),
             HALF_W - Inches(0.3), Inches(0.36),
             font_size=11, bold=True, color=color, v_align=MSO_ANCHOR.MIDDLE)

    add_rect(slide, X0 + Inches(0.2), INFO_TOP + Inches(0.52),
             HALF_W - Inches(0.35), Inches(0.02), RGBColor(0x1a,0x3a,0x5a))

    overview_txt = data.get("overview", "")
    add_text(slide, overview_txt,
             X0 + Inches(0.2), INFO_TOP + Inches(0.6),
             HALF_W - Inches(0.35), INFO_H - Inches(0.72),
             font_size=12.5, color=LIGHT, v_align=MSO_ANCHOR.MIDDLE)

    # Strategy card
    sx = X0 + HALF_W + Inches(0.2)
    add_rect(slide, sx, INFO_TOP, HALF_W, INFO_H, DARK_CARD)
    add_rect(slide, sx, INFO_TOP, HALF_W, Inches(0.04), color)

    add_text(slide, "2025 MARKETING STRATEGY",
             sx + Inches(0.2), INFO_TOP + Inches(0.12),
             HALF_W - Inches(0.3), Inches(0.36),
             font_size=11, bold=True, color=color, v_align=MSO_ANCHOR.MIDDLE)

    add_rect(slide, sx + Inches(0.2), INFO_TOP + Inches(0.52),
             HALF_W - Inches(0.35), Inches(0.02), RGBColor(0x1a,0x3a,0x5a))

    strategies = data.get("strategies", "")
    strategy_text = " ".join(strategies) if isinstance(strategies, list) else strategies
    add_text(slide, strategy_text,
             sx + Inches(0.2), INFO_TOP + Inches(0.6),
             HALF_W - Inches(0.35), INFO_H - Inches(0.72),
             font_size=12.5, color=LIGHT, v_align=MSO_ANCHOR.MIDDLE)

    # Source
    raw_sources = data.get("sources", [])
    domains = []
    for url in raw_sources:
        try:
            from urllib.parse import urlparse
            host = urlparse(url).netloc.replace("www.", "")
            if host and host not in domains:
                domains.append(host)
        except Exception:
            pass
    source_text = "Source: " + ", ".join(domains[:3]) if domains else "Source: AI web research, March 2025"
    add_text(slide, source_text,
             X0, SLIDE_H - Inches(0.25), CW, Inches(0.2),
             font_size=7.5, color=GRAY, italic=True)

    add_notes(slide, f"Company overview and 2025 marketing strategy for {company}.")


def slide_company(prs, data, color):
    """Brand dimension scores slide."""
    company = data.get("company", "")
    slide   = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)

    DARK_CARD = RGBColor(0x0a, 0x22, 0x40)
    DIM_GRAY  = RGBColor(0x1a, 0x2e, 0x44)
    STRIP_W   = Inches(1.05)
    X0        = Inches(1.25)
    CW        = SLIDE_W - X0 - Inches(0.25)

    # Left accent strip
    add_rect(slide, Inches(0), Inches(0), STRIP_W, SLIDE_H, color)
    cx, cy = STRIP_W / 2, SLIDE_H / 2
    vbox = add_text(slide, company.upper(),
                    cx - SLIDE_H / 2, cy - STRIP_W / 2, SLIDE_H, STRIP_W,
                    font_size=22, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, v_align=MSO_ANCHOR.MIDDLE)
    vbox.rotation = 270
    add_rect(slide, Inches(0.15), Inches(0.3),  Inches(0.75), Inches(0.03), WHITE)
    add_rect(slide, Inches(0.15), Inches(7.17), Inches(0.75), Inches(0.03), WHITE)

    # Header
    add_text(slide, company,
             X0, Inches(0.1), CW * 0.7, Inches(0.58),
             font_size=38, bold=True, color=WHITE, v_align=MSO_ANCHOR.MIDDLE)

    add_text(slide, "2025 — Brand Positioning Report",
             X0 + CW * 0.7, Inches(0.18), CW * 0.3, Inches(0.42),
             font_size=12, bold=False, color=color,
             align=PP_ALIGN.RIGHT, v_align=MSO_ANCHOR.MIDDLE, italic=True)

    add_rect(slide, X0, Inches(0.72), Inches(2.5), Inches(0.05), color)
    add_rect(slide, X0 + Inches(2.65), Inches(0.72), CW - Inches(2.65), Inches(0.05),
             RGBColor(0x1a, 0x3a, 0x5a))

    # 4 dimension cards
    dim_display = [
        ("Market Reach",       "market_reach"),
        ("Innovation",         "innovation"),
        ("Thought Leadership", "thought_leadership"),
        ("Brand Awareness",    "brand_awareness"),
    ]
    brand_dims = data.get("brand_dimensions", {})

    CARD_TOP  = Inches(0.92)
    CARD_H    = SLIDE_H - CARD_TOP - Inches(0.2)
    CARD_GAP  = Inches(0.18)
    CARD_W    = (CW - CARD_GAP * 3) / 4

    for i, (label, key) in enumerate(dim_display):
        cx_card = X0 + i * (CARD_W + CARD_GAP)
        score   = brand_dims.get(key, {}).get("score", 0)
        reason  = brand_dims.get(key, {}).get("reason", "")
        try:
            score_int = int(score)
        except (ValueError, TypeError):
            score_int = 0

        # Card background
        add_rect(slide, cx_card, CARD_TOP, CARD_W, CARD_H, DARK_CARD)
        add_rect(slide, cx_card, CARD_TOP, CARD_W, Inches(0.05), color)

        # Large score
        add_text(slide, str(score),
                 cx_card, CARD_TOP + Inches(0.1),
                 CARD_W, Inches(1.2),
                 font_size=80, bold=True, color=color,
                 align=PP_ALIGN.CENTER, v_align=MSO_ANCHOR.MIDDLE)

        add_text(slide, "/ 10",
                 cx_card, CARD_TOP + Inches(1.1),
                 CARD_W, Inches(0.3),
                 font_size=11, bold=False, color=GRAY,
                 align=PP_ALIGN.CENTER)

        # Score bar
        bar_top  = CARD_TOP + Inches(1.48)
        bar_h    = Inches(0.18)
        n_blocks = 10
        block_gap = Inches(0.04)
        total_bar_w = CARD_W - Inches(0.3)
        block_w = (total_bar_w - block_gap * (n_blocks - 1)) / n_blocks
        for b in range(n_blocks):
            bx   = cx_card + Inches(0.15) + b * (block_w + block_gap)
            bcol = color if b < score_int else DIM_GRAY
            add_rect(slide, bx, bar_top, block_w, bar_h, bcol)

        # Label
        add_text(slide, label.upper(),
                 cx_card + Inches(0.1), CARD_TOP + Inches(1.78),
                 CARD_W - Inches(0.2), Inches(0.4),
                 font_size=11, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, v_align=MSO_ANCHOR.MIDDLE)

        # Separator
        add_rect(slide, cx_card + Inches(0.2), CARD_TOP + Inches(2.22),
                 CARD_W - Inches(0.4), Inches(0.02), RGBColor(0x1a,0x3a,0x5a))

        # Reasoning
        add_text(slide, reason,
                 cx_card + Inches(0.15), CARD_TOP + Inches(2.32),
                 CARD_W - Inches(0.3), CARD_H - Inches(2.44),
                 font_size=10.5, color=LIGHT, v_align=MSO_ANCHOR.TOP)

    add_notes(slide, f"Brand dimension scores for {company} based on AI research.")


def slide_radar(prs, radar_path):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_text(slide, "Brand Positioning Comparison", Inches(0.3), Inches(0.2), Inches(12), Inches(0.6),
             font_size=26, bold=True, color=WHITE)
    add_text(slide, "AI-scored brand dimensions based on web research (scale 1–10)",
             Inches(0.3), Inches(0.8), Inches(12), Inches(0.4), font_size=12, color=GRAY)

    slide.shapes.add_picture(radar_path, Inches(1.5), Inches(1.5), Inches(10), Inches(5.5))
    add_notes(slide,
        "This radar chart compares how each company performs across 4 brand dimensions, "
        "each scored from 1 to 10 by the AI based on web research."
    )


def slide_heatmap(prs, heatmap_path):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_text(slide, "Comparing Marketing Efforts — Activity by Category", Inches(0.3), Inches(0.18),
             Inches(12.5), Inches(0.55), font_size=22, bold=True, color=WHITE)
    add_text(slide,
             "Total marketing activities found per category across all 4 quarters of 2025  ·  "
             "Darker = more activity  ·  Empty cell = no activity found",
             Inches(0.3), Inches(0.75), Inches(12.5), Inches(0.35), font_size=10, color=GRAY, italic=True)
    add_rect(slide, Inches(0.3), Inches(1.12), Inches(12.7), Inches(0.03), BLUE)

    slide.shapes.add_picture(heatmap_path, Inches(0.8), Inches(1.25), Inches(11.7), Inches(5.2))

    add_notes(slide,
        "This heatmap shows the volume of marketing activities by category for each company. "
        "It helps identify where each company is most active and where there are gaps."
    )


def slide_section_divider(prs, part_num, part_label, title, subtitle):
    """Full-screen section transition slide."""
    DARK_CARD = RGBColor(0x0a, 0x22, 0x40)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)

    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.12), BLUE)

    add_rect(slide, Inches(0.5), Inches(0.5), Inches(2.2), Inches(0.5), BLUE)
    add_text(slide, f"PART {part_num}",
             Inches(0.55), Inches(0.52), Inches(2.1), Inches(0.46),
             font_size=13, bold=True, color=WHITE)

    add_text(slide, part_label,
             Inches(2.9), Inches(0.57), Inches(9.0), Inches(0.38),
             font_size=11, color=GRAY)

    add_text(slide, title,
             Inches(0.5), Inches(1.8), Inches(12.3), Inches(1.4),
             font_size=40, bold=True, color=WHITE)

    add_rect(slide, Inches(0.5), Inches(3.35), Inches(4.0), Inches(0.05), BLUE)

    add_text(slide, subtitle,
             Inches(0.5), Inches(3.6), Inches(12.3), Inches(0.6),
             font_size=14, color=LIGHT)

    add_rect(slide, Inches(0.5), Inches(4.5), Inches(12.3), Inches(2.6), DARK_CARD)
    add_text(slide, "Analytical approach:",
             Inches(0.75), Inches(4.65), Inches(11.8), Inches(0.38),
             font_size=11, bold=True, color=BLUE)
    add_text(slide,
             "→  Data understanding — dataset profile, quality check & metric selection\n"
             "→  Analysis — key insights from 1,000 advertisers across 13 verticals\n"
             "→  Visualizations — 3 charts supporting the findings",
             Inches(0.75), Inches(5.1), Inches(11.8), Inches(1.8),
             font_size=12, color=LIGHT)

    add_notes(slide, f"Section divider for {title}")


def slide_methodology(prs):
    """Metric engineering methodology slide."""
    DARK_CARD = RGBColor(0x0a, 0x22, 0x40)
    GREEN_OK  = RGBColor(0x00, 0xC4, 0x9F)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)

    add_text(slide, "Methodology — Metric Engineering",
             Inches(0.3), Inches(0.18), Inches(12.5), Inches(0.55),
             font_size=24, bold=True, color=WHITE)
    add_text(slide, "How raw impression & click data was transformed into strategic metrics",
             Inches(0.3), Inches(0.72), Inches(12.5), Inches(0.3),
             font_size=10, color=GRAY)
    add_rect(slide, Inches(0.3), Inches(1.05), Inches(12.7), Inches(0.03), BLUE)

    col_left   = [Inches(0.3), Inches(4.65), Inches(9.0)]
    col_width  = Inches(4.0)
    col_height = Inches(5.95)
    col_top    = Inches(1.15)

    # Column 1: Raw inputs
    add_rect(slide, col_left[0], col_top, col_width, col_height, DARK_CARD)
    add_text(slide, "RAW DATA INPUTS",
             col_left[0] + Inches(0.2), col_top + Inches(0.13), col_width - Inches(0.3), Inches(0.35),
             font_size=10, bold=True, color=BLUE)

    raw_inputs = [
        "Banner imps × 3  (top / mid / below)",
        "Banner clicks × 3",
        "Video impressions & clicks",
        "Carousel impressions & clicks",
        "Unmute rate  (video engagement)",
        "Carousel depth  (scroll engagement)",
        "avg_cpc  (advertiser bid price)",
    ]
    for i, item in enumerate(raw_inputs):
        add_text(slide, f"• {item}",
                 col_left[0] + Inches(0.2), col_top + Inches(0.65 + i * 0.75),
                 col_width - Inches(0.3), Inches(0.55), font_size=10, color=LIGHT)

    # Column 2: Engineered metrics
    add_rect(slide, col_left[1], col_top, col_width, col_height, DARK_CARD)
    add_text(slide, "ENGINEERED METRICS",
             col_left[1] + Inches(0.2), col_top + Inches(0.13), col_width - Inches(0.3), Inches(0.35),
             font_size=10, bold=True, color=GREEN_OK)

    metrics = [
        ("total_imps",       "Banner + Video + Carousel impressions"),
        ("total_clicks",     "Banner + Video + Carousel clicks"),
        ("global_ctr",       "total_clicks ÷ total_imps × 100"),
        ("engagement_score", "Unmute_rate + Carousel_depth ÷ 10"),
    ]
    for i, (name, formula) in enumerate(metrics):
        top = col_top + Inches(0.65 + i * 1.2)
        add_rect(slide, col_left[1] + Inches(0.15), top,
                 col_width - Inches(0.25), Inches(1.05), RGBColor(0x06, 0x19, 0x30))
        add_text(slide, name,
                 col_left[1] + Inches(0.25), top + Inches(0.08),
                 col_width - Inches(0.4), Inches(0.4),
                 font_size=12, bold=True, color=GREEN_OK)
        add_text(slide, formula,
                 col_left[1] + Inches(0.25), top + Inches(0.5),
                 col_width - Inches(0.4), Inches(0.45),
                 font_size=9, color=LIGHT, italic=True)

    # Column 3: Strategic outputs
    add_rect(slide, col_left[2], col_top, col_width, col_height, DARK_CARD)
    add_text(slide, "STRATEGIC OUTPUTS",
             col_left[2] + Inches(0.2), col_top + Inches(0.13), col_width - Inches(0.3), Inches(0.35),
             font_size=10, bold=True, color=ORANGE)

    outputs = [
        ("Volume Leader",      BLUE,   "Which vertical drives\nthe most impression volume"),
        ("ROI Sweet Spot",     GREEN,  "High CTR + Low CPC\n= best advertiser value"),
        ("Engagement Hero",    ORANGE, "Highest quality of attention\n(Unmute + Carousel depth)"),
    ]
    for i, (name, col, desc) in enumerate(outputs):
        top = col_top + Inches(0.65 + i * 1.2)
        add_rect(slide, col_left[2] + Inches(0.15), top,
                 col_width - Inches(0.25), Inches(1.05), RGBColor(0x06, 0x19, 0x30))
        add_rect(slide, col_left[2] + Inches(0.15), top,
                 Inches(0.06), Inches(1.05), col)
        add_text(slide, name,
                 col_left[2] + Inches(0.3), top + Inches(0.08),
                 col_width - Inches(0.45), Inches(0.4),
                 font_size=12, bold=True, color=col)
        add_text(slide, desc,
                 col_left[2] + Inches(0.3), top + Inches(0.5),
                 col_width - Inches(0.45), Inches(0.5),
                 font_size=9, color=LIGHT)

    add_notes(slide, "Methodology explaining how raw data was transformed into strategic insights.")


def slide_insights(prs, insights, start, end, title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_text(slide, title, Inches(0.3), Inches(0.2), Inches(12.5), Inches(0.6),
             font_size=24, bold=True, color=WHITE)
    add_text(slide, "Based on analysis of 1,000 campaigns across 13 verticals",
             Inches(0.3), Inches(0.8), Inches(12), Inches(0.35), font_size=11, color=GRAY)
    add_rect(slide, Inches(0.3), Inches(1.2), Inches(12.7), Inches(0.03), BLUE)

    for i, (heading, body) in enumerate(insights[start:end]):
        top = Inches(1.35 + i * 1.1)
        add_rect(slide, Inches(0.3), top + Inches(0.05), Inches(0.06), Inches(0.8), BLUE)
        add_text(slide, heading, Inches(0.55), top, Inches(12.3), Inches(0.42),
                 font_size=12, bold=True, color=WHITE)
        add_text(slide, body, Inches(0.55), top + Inches(0.42), Inches(12.3), Inches(0.55),
                 font_size=10, color=GRAY)
    add_notes(slide, "Key insights from advertiser data analysis.")


def slide_chart(prs, chart_path, title, subtitle, notes_text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    add_text(slide, title, Inches(0.3), Inches(0.2), Inches(12.5), Inches(0.6),
             font_size=22, bold=True, color=WHITE)
    add_text(slide, subtitle, Inches(0.3), Inches(0.8), Inches(12.5), Inches(0.35),
             font_size=11, color=GRAY)
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.2), Inches(12.7), Inches(5.9))
    add_notes(slide, notes_text)


def slide_recommendations(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.08), SLIDE_H, BLUE)
    
    add_text(slide, "Strategic Recommendations", Inches(0.3), Inches(0.2), Inches(12.5), Inches(0.6),
             font_size=28, bold=True, color=WHITE)
    add_text(slide, "Data-driven recommendations based on competitive intelligence research",
             Inches(0.3), Inches(0.8), Inches(12.5), Inches(0.35), font_size=11, color=GRAY, italic=True)
    add_rect(slide, Inches(0.3), Inches(1.2), Inches(12.7), Inches(0.03), BLUE)

    for i, (heading, body) in enumerate(RECOMMENDATIONS):
        top = Inches(1.4 + i * 1.0)
        add_rect(slide, Inches(0.3), top, Inches(12.7), Inches(0.85), RGBColor(0x0a, 0x22, 0x40))
        add_text(slide, f"{i+1}. {heading}", Inches(0.5), top + Inches(0.1), Inches(12.3), Inches(0.3),
                 font_size=12, bold=True, color=BLUE)
        add_text(slide, body, Inches(0.5), top + Inches(0.4), Inches(12.3), Inches(0.4),
                 font_size=10, color=LIGHT)
    
    add_notes(slide, "Strategic recommendations derived from the analysis.")


# ── Main ───────────────────────────────────────────────────────────────────────

def generate(results_path, output_path):
    with open(results_path) as f:
        results = json.load(f)

    radar_path   = os.path.join(os.path.dirname(output_path), "radar_chart.png")
    heatmap_path = os.path.join(os.path.dirname(output_path), "activity_heatmap.png")
    make_radar_chart(results, radar_path)
    make_activity_heatmap(results, heatmap_path)

    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H

    slide_title(prs,
                "Marketing Intelligence Report 2025",
                "AI-Powered Competitive Analysis")

    slide_agenda(prs)

    colors = [BLUE, ORANGE, GREEN, YELLOW]
    for i, (company, data) in enumerate(results.items()):
        slide_quarterly_breakdown(prs, data, colors[i % len(colors)])
        slide_company(prs, data, colors[i % len(colors)])

    slide_radar(prs, radar_path)
    slide_heatmap(prs, heatmap_path)

    slide_recommendations(prs)

    prs.save(output_path)
    print(f"Presentation saved to: {output_path}")


if __name__ == "__main__":
    generate(
        results_path="data/research_results.json",
        output_path="presentation/Marketing_Intelligence_Report.pptx",
    )
