"""Full pipeline runner: research → charts → PowerPoint."""
import os, sys, json, subprocess
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# Add app/ to path so we can import research_agent
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))
from openai import OpenAI
from research_agent import research_company

COMPANIES  = ["Company A", "Company B", "Company C", "Company D"]
JSON_PATH  = os.path.join(os.path.dirname(__file__), "data", "research_results.json")

def main():
    client  = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    results = {}

    print("\n=== STEP 1 — Research ===")
    for i, company in enumerate(COMPANIES, 1):
        print(f"[{i}/{len(COMPANIES)}] Researching {company}...", flush=True)
        results[company] = research_company(client, company)
        print(f"  ✓ Done — {company}")

    os.makedirs(os.path.dirname(JSON_PATH), exist_ok=True)
    with open(JSON_PATH, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Results saved → {JSON_PATH}")

    print("\n=== STEP 2 — Build PowerPoint ===")
    pptx_script = os.path.join(os.path.dirname(__file__), "presentation", "generate_pptx.py")
    subprocess.run([sys.executable, pptx_script], check=True)
    print("✓ PowerPoint built")

    pptx_path = os.path.join(os.path.dirname(__file__), "presentation",
                             "Marketing_Intelligence_Report.pptx")
    os.system(f'open "{pptx_path}"')
    print("\n🎉 All done! PowerPoint is opening now.")

if __name__ == "__main__":
    main()
