import json
import os
from openai import OpenAI
from dotenv import load_dotenv
import pdfplumber

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
    except Exception as e:
        print(f"  ⚠️  Could not read {pdf_path}: {e}")
    return text.strip()

def extract_skills_with_gpt(cv_text, linkedin_text, transcript_text):
    # Build context — skip empty docs, always send something
    sections = []
    if cv_text:
        sections.append(f"=== CV / RESUME ===\n{cv_text[:3000]}")
    else:
        sections.append("=== CV / RESUME ===\n[Could not extract text from this PDF]")

    if linkedin_text:
        sections.append(f"=== LINKEDIN PROFILE ===\n{linkedin_text[:2000]}")
    else:
        sections.append("=== LINKEDIN PROFILE ===\n[Could not extract text from this PDF]")

    if transcript_text:
        sections.append(f"=== ACADEMIC TRANSCRIPT ===\n{transcript_text[:2000]}")
    else:
        sections.append("=== ACADEMIC TRANSCRIPT ===\n[Could not extract text from this PDF]")

    combined = "\n\n".join(sections)

    # Warn if all PDFs failed
    if not cv_text and not linkedin_text and not transcript_text:
        print("\n⚠️  All PDFs returned empty text.")
        print("   This usually means they are scanned images or protected.")
        print("   Switching to MANUAL INPUT mode...\n")
        return manual_input_fallback()

    prompt = f"""You are a career analyst AI. Analyze the documents below and extract a skill profile.
Even if some documents say they could not be extracted, do your best with whatever text is available.

CRITICAL: You MUST return hard_skills, soft_skills, and tools as non-empty arrays.
If you cannot find explicit skills, infer them from course names, job titles, or any context clues.
Minimum 5 items in hard_skills, 4 in soft_skills, 3 in tools.

{combined}

Return ONLY valid JSON, no markdown, no extra text:
{{
  "name": "Full Name",
  "hard_skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
  "soft_skills": ["skill1", "skill2", "skill3", "skill4"],
  "tools": ["tool1", "tool2", "tool3"],
  "education": ["Degree - Institution"],
  "experience_years": 1,
  "languages": ["English"],
  "top_strengths": ["strength1", "strength2"]
}}"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)

def manual_input_fallback():
    """
    Used when PDFs are unreadable.
    Paste your info as plain text and GPT will structure it.
    """
    print("=" * 55)
    print("MANUAL INPUT MODE")
    print("Paste your CV/background info below as plain text.")
    print("Include: name, degree, courses, skills, any jobs.")
    print("Press ENTER twice when done.")
    print("=" * 55)

    lines = []
    while True:
        line = input()
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    raw_text = "\n".join(lines).strip()

    prompt = f"""Extract a career profile from this text and return ONLY JSON:
{{
  "name": "...",
  "hard_skills": [...],
  "soft_skills": [...],
  "tools": [...],
  "education": [...],
  "experience_years": 0,
  "languages": [...],
  "top_strengths": [...]
}}

Text:
{raw_text}

Rules: hard_skills min 5 items, soft_skills min 4, tools min 3.
Return ONLY the JSON object."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)

def run():
    print("Reading PDFs...")
    cv_text         = extract_text_from_pdf("data/cv.pdf")
    linkedin_text   = extract_text_from_pdf("data/linkedin.pdf")
    transcript_text = extract_text_from_pdf("data/transcript.pdf")

    print(f"  CV:         {len(cv_text)} chars extracted")
    print(f"  LinkedIn:   {len(linkedin_text)} chars extracted")
    print(f"  Transcript: {len(transcript_text)} chars extracted")

    print("\nSending to GPT-4o...")
    skills = extract_skills_with_gpt(cv_text, linkedin_text, transcript_text)

    with open("data/your_skills.json", "w") as f:
        json.dump(skills, f, indent=2)

    print("\n✅ Saved to data/your_skills.json")
    print(json.dumps(skills, indent=2))

    # Validate
    if not skills.get("hard_skills"):
        print("\n❌ hard_skills still empty — check output above and edit data/your_skills.json manually")
    else:
        print(f"\n✅ {len(skills['hard_skills'])} hard skills, "
              f"{len(skills['soft_skills'])} soft skills extracted successfully")

if __name__ == "__main__":
    run()