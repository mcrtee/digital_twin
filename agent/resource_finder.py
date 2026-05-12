import json
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DigitalTwinBot/1.0)"}

def web_search(query, num_results=3):
    """Uses DuckDuckGo HTML search (no API key needed)."""
    url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")
    results = []
    for a in soup.select(".result__a")[:num_results]:
        href = a.get("href", "")
        title = a.get_text(strip=True)
        results.append({"title": title, "url": href})
    return results

def fetch_page_summary(url):
    """Fetch a page and extract the first meaningful paragraph."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=8)
        soup = BeautifulSoup(resp.text, "html.parser")
        paragraphs = soup.find_all("p")
        text = " ".join(p.get_text(strip=True) for p in paragraphs[:5])
        return text[:600]
    except Exception:
        return "Could not retrieve page content."

def find_resources_for_skill(skill, target_job):
    """Agent loop: search → fetch → summarize with GPT."""
    print(f"\n🔍 Searching resources for: {skill} (target: {target_job})")
    query   = f"learn {skill} for {target_job} tutorial github 2024"
    results = web_search(query)

    enriched = []
    for r in results:
        summary = fetch_page_summary(r["url"])
        enriched.append({**r, "snippet": summary})

    # GPT summarizes the best resource
    context = "\n\n".join([f"URL: {r['url']}\nTitle: {r['title']}\nSnippet: {r['snippet']}"
                           for r in enriched])

    prompt = f"""
You are a career coach. A user wants to become a {target_job} and needs to learn: {skill}.

Here are 3 web results found:
{context}

Pick the single best resource and respond ONLY with this JSON:
{{
  "skill": "{skill}",
  "best_resource_title": "...",
  "best_resource_url": "...",
  "why": "One sentence why this is the best resource."
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json","").replace("```","").strip()
    try:
        return json.loads(raw)
    except Exception:
        return {"skill": skill, "best_resource_title": "Search manually",
                "best_resource_url": f"https://google.com/search?q=learn+{skill}",
                "why": "Auto-parse failed; use this search link."}

def run():
    with open("data/career_predictions.json") as f:
        predictions = json.load(f)

    top_job = predictions["top_jobs"][0]
    job_title = top_job["job_title"]
    missing_skills = top_job["missing_skills"][:3]   # top 3 gaps only

    print(f"\n🎯 Target job: {job_title}")
    print(f"📋 Missing skills to find resources for: {missing_skills}")

    resources = []
    for skill in missing_skills:
        resource = find_resources_for_skill(skill, job_title)
        resources.append(resource)
        print(f"  ✅ Found: {resource['best_resource_title']}")

    output = {
        "target_job": job_title,
        "resources":  resources
    }

    with open("data/learning_resources.json", "w") as f:
        json.dump(output, f, indent=2)

    print("\n✅ Saved to data/learning_resources.json")
    print(json.dumps(output, indent=2))
    return output

if __name__ == "__main__":
    run()