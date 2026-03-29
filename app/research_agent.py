import json
from openai import OpenAI


RESEARCH_PROMPT = """
You are a Marketing Intelligence Research Specialist.

VERY IMPORTANT — Language rules you must follow for every single sentence you write:
- Write as if you are explaining to a smart person who has NEVER worked in advertising or technology.
- NEVER use jargon or technical terms without immediately explaining what they mean in plain words.
- If you must use a technical term, always add a short explanation in parentheses right after it.
  Example: "programmatic advertising (automated buying and selling of online ads)"
  Example: "CTV (Connected TV — smart TVs and streaming devices like Apple TV or Roku)"
  Example: "DSP (Demand-Side Platform — a tool that lets advertisers buy ads across many websites at once)"
- Keep sentences short. One idea per sentence.
- Replace vague corporate language with concrete, specific descriptions.
  Instead of "leveraged synergies" → say "combined two products to save costs"
  Instead of "omnichannel strategy" → say "marketed across TV, social media, and websites at the same time"
  Instead of "scaled its solutions" → say "made its product available to more customers"

Your task is to research the company called {company} and provide the following:

1. A presentation of the company and its main products and/or services, in 2-3 sentences maximum.
   Write it so that someone who has never heard of this company immediately understands what it does and who its customers are.
2. The main marketing strategy of the company for the full year of 2025, in ONE sentence only.
   What was the single most important thing this company focused on in its marketing in 2025?
   Be specific and concrete — not "focused on growth" but what they actually did to grow.
3. A breakdown quarter by quarter (Q1, Q2, Q3, Q4) with for each quarter:
   A. The marketing efforts, organized by category. For each item, write ONE clear sentence (no jargon).
      Find as many real examples as possible from web search. Use only the categories where you found real activities.
      Categories:
      - "reports_and_research": white papers, industry reports, research studies the company published
      - "events_and_conferences": trade shows, industry events, webinars the company attended or hosted
      - "product_launches": new products, features, or platforms the company launched
      - "partnerships": new partnerships, integrations, or deals announced
      - "awards_and_press": industry awards received, major press coverage, analyst recognition
   B. The standout moment — the single most notable marketing action of that quarter, in one sentence.
   C. The brand perception — in one sentence, what image did the company try to project that quarter?
      Be concrete: not "positioned as a leader" but e.g. "presented itself as the safest place for brand advertising"
      or "promoted the idea that small businesses can compete with large brands using their tools".

Search the web to find as many relevant data sources as possible to base your analysis on.

Return your answer ONLY as valid JSON, with no extra text, no explanation, no markdown — just the JSON.
Use exactly this structure:

{{
  "company": "{company}",
  "overview": "2-3 sentences presenting the company and its main products/services.",
  "strategies": "One sentence describing the company's main marketing strategy for 2025.",
  "quarters": {{
    "Q1": {{
      "efforts": {{
        "reports_and_research": ["one sentence per item — only include if you found real examples"],
        "events_and_conferences": ["one sentence per item — only include if you found real examples"],
        "product_launches": ["one sentence per item — only include if you found real examples"],
        "partnerships": ["one sentence per item — only include if you found real examples"],
        "awards_and_press": ["one sentence per item — only include if you found real examples"]
      }},
      "standout_moment": "The single most notable marketing action of this quarter.",
      "brand_perception": "One concrete sentence: what image did the company try to project this quarter?"
    }},
    "Q2": {{
      "efforts": {{
        "reports_and_research": [],
        "events_and_conferences": [],
        "product_launches": [],
        "partnerships": [],
        "awards_and_press": []
      }},
      "standout_moment": "The single most notable marketing action of this quarter.",
      "brand_perception": "One concrete sentence: what image did the company try to project this quarter?"
    }},
    "Q3": {{
      "efforts": {{
        "reports_and_research": [],
        "events_and_conferences": [],
        "product_launches": [],
        "partnerships": [],
        "awards_and_press": []
      }},
      "standout_moment": "The single most notable marketing action of this quarter.",
      "brand_perception": "One concrete sentence: what image did the company try to project this quarter?"
    }},
    "Q4": {{
      "efforts": {{
        "reports_and_research": [],
        "events_and_conferences": [],
        "product_launches": [],
        "partnerships": [],
        "awards_and_press": []
      }},
      "standout_moment": "The single most notable marketing action of this quarter.",
      "brand_perception": "One concrete sentence: what image did the company try to project this quarter?"
    }}
  }},
  "brand_dimensions": {{
    "market_reach": {{ "score": <integer 1-10>, "reason": "1-2 sentences with specific examples. How large is their publisher and advertiser network globally? If score < 7: explain clearly what is missing and what competitors do better. If score = 7: explain why it is average — what they do well and what holds them back. If score > 7: explain specifically what makes them strong." }},
    "innovation": {{ "score": <integer 1-10>, "reason": "1-2 sentences with specific examples. What new products, formats, or features did they launch in 2025? If score < 7: explain clearly what is missing and what competitors do better. If score = 7: explain why it is average — what they do well and what holds them back. If score > 7: explain specifically what makes them strong." }},
    "thought_leadership": {{ "score": <integer 1-10>, "reason": "1-2 sentences with specific examples. Did they publish research, speak at major events, or educate the market? If score < 7: explain clearly what is missing and what competitors do better. If score = 7: explain why it is average — what they do well and what holds them back. If score > 7: explain specifically what makes them strong." }},
    "brand_awareness": {{ "score": <integer 1-10>, "reason": "1-2 sentences with specific examples. How much press coverage, industry awards, and public visibility did they have? If score < 7: explain clearly what is missing and what competitors do better. If score = 7: explain why it is average — what they do well and what holds them back. If score > 7: explain specifically what makes them strong." }}
  }},
  "sources": ["url1", "url2", "url3"]
}}
"""


def research_company(client: OpenAI, company: str) -> dict:
    # Replace {company} in the prompt with the actual company name
    prompt = RESEARCH_PROMPT.format(company=company)

    # Send the prompt to OpenAI with web search enabled and get the response
    response = client.responses.create(
        model="gpt-4o",
        tools=[{"type": "web_search_preview"}],
        input=prompt,
    )

    # Extract the text from the response
    # The response contains multiple items - we look for the "message" item which has the actual answer
    raw_text = ""
    for item in response.output:
        if item.type == "message":
            for block in item.content:
                if block.type == "output_text":
                    raw_text = block.text
                    break

    # Sometimes OpenAI wraps the JSON in markdown code fences like ```json ... ```
    # We need to strip those out before parsing
    text = raw_text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]

    # Convert the JSON text into a Python dictionary and return it
    return json.loads(text.strip())
