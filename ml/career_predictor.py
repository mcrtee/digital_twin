import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def load_user_skills(path="data/your_skills.json"):
    with open(path) as f:
        data = json.load(f)
    all_skills = (
        data.get("hard_skills", []) +
        data.get("soft_skills", []) +
        data.get("tools", []) +
        data.get("top_strengths", [])
    )
    # Normalize: lowercase, strip spaces
    normalized = [s.lower().strip() for s in all_skills]
    return normalized, data

def predict_careers(skills_list):
    df = pd.read_csv("data/jobs_dataset.csv")

    # User skills as a single comma-joined string
    user_skill_str = ", ".join(skills_list)

    # Job corpus — each job is its required_skills string
    corpus = [user_skill_str] + df["required_skills"].str.lower().tolist()

    # Tokenizer: split on comma, strip whitespace
    def comma_tokenizer(text):
        return [t.strip() for t in text.split(",") if t.strip()]

    vectorizer = TfidfVectorizer(
        tokenizer=comma_tokenizer,
        lowercase=True,
        token_pattern=None
    )
    tfidf_matrix = vectorizer.fit_transform(corpus)

    user_vec = tfidf_matrix[0]
    job_vecs = tfidf_matrix[1:]

    similarities = cosine_similarity(user_vec, job_vecs)[0]
    df["match_score"] = (similarities * 100).round(1)
    df_sorted = df.sort_values("match_score", ascending=False).head(3)

    results = []
    for _, row in df_sorted.iterrows():
        required = set(s.strip().lower() for s in row["required_skills"].split(","))
        user_set  = set(skills_list)
        missing   = [s for s in required if s not in user_set]

        results.append({
            "job_title":      row["job_title"],
            "match_score":    row["match_score"],
            "missing_skills": missing[:5]
        })

    return results

def run():
    skills_list, profile = load_user_skills()
    print(f"Loaded {len(skills_list)} skills for: {profile.get('name','User')}")
    print(f"Skills: {skills_list}")

    predictions = predict_careers(skills_list)

    output = {
        "user_name": profile.get("name", "User"),
        "top_jobs":  predictions
    }

    with open("data/career_predictions.json", "w") as f:
        json.dump(output, f, indent=2)

    print("\n✅ Career predictions saved to data/career_predictions.json")
    print(json.dumps(output, indent=2))
    return output

if __name__ == "__main__":
    run()