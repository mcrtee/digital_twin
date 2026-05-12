import streamlit as st
import json, os, random
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime
import plotly.graph_objects as go

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="Digital Twin — Meerim", layout="wide", page_icon="🤖")

# ── Global styles ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #0f0f1a; }
  [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
  .job-card {
    border-radius: 14px; padding: 20px 24px; margin-bottom: 14px;
    border: 1px solid rgba(255,255,255,0.08);
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  }
  .skill-locked {
    background: #1e1e2e; border: 1px solid #6366f1; border-radius: 10px;
    padding: 10px 8px; text-align: center; font-size: 12px; color: #a5b4fc;
  }
  .skill-unlocked {
    background: #0d2b1d; border: 1px solid #10b981; border-radius: 10px;
    padding: 10px 8px; text-align: center; font-size: 12px; color: #6ee7b7;
  }
  .metric-pill {
    background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.3);
    border-radius: 20px; padding: 6px 14px; font-size: 13px;
    color: #a5b4fc; display: inline-block; margin: 3px;
  }
  .resource-card {
    background: #111827; border-radius: 10px; padding: 14px 18px;
    border-left: 3px solid #6366f1; margin-bottom: 10px;
  }
</style>
""", unsafe_allow_html=True)

# ── Load data — no cache so changes are always picked up ─────────────────────
def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return None

skills_data      = load_json("data/your_skills.json")
predictions_data = load_json("data/career_predictions.json")
resources_data   = load_json("data/learning_resources.json")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤖 Digital Twin")
    name = skills_data.get("name", "You") if skills_data else "You"
    st.markdown(f"**{name}**")
    st.caption("Ala-Too International University")
    st.divider()
    page = st.radio("", [
        "📊 Balance Wheel",
        "🎮 RPG Tech Tree",
        "💬 Live Coach",
        "🎓 Semester Wrapped"
    ])
    st.divider()
    roast_mode = st.toggle("🔥 Roast My Stack", value=False)
    if roast_mode:
        st.error("Rage mode activated 😤")

# ═══════════════════════════════════════════════════════════════
# PAGE 1 — Balance Wheel
# ═══════════════════════════════════════════════════════════════
if page == "📊 Balance Wheel":
    st.title("📊 Skills Balance Wheel")
    st.caption("Hard skills vs soft skills — your professional DNA")

    if not skills_data:
        st.error("Run utils/skills_extractor.py first.")
        st.stop()

    hard_skills = skills_data.get("hard_skills", [])[:8]
    soft_skills = skills_data.get("soft_skills", [])[:8]
    tools       = skills_data.get("tools", [])

    if not hard_skills:
        hard_skills = ["Python", "SQL", "Git", "HTML", "CSS"]
    if not soft_skills:
        soft_skills = ["Communication", "Teamwork", "Problem Solving", "Adaptability"]

    random.seed(42)
    col1, col2 = st.columns(2)

    def radar_chart(labels, color_fill, color_line, title):
        scores     = [random.randint(60, 95) for _ in labels]
        categories = labels + [labels[0]]
        values     = scores + [scores[0]]
        fig = go.Figure(go.Scatterpolar(
            r=values, theta=categories, fill='toself',
            fillcolor=color_fill,
            line=dict(color=color_line, width=2.5),
            hovertemplate="%{theta}: %{r}%<extra></extra>"
        ))
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=14)),
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, range=[0,100],
                                gridcolor="rgba(255,255,255,0.1)",
                                tickfont=dict(color="rgba(255,255,255,0.4)", size=9)),
                angularaxis=dict(gridcolor="rgba(255,255,255,0.1)",
                                 tickfont=dict(color="white", size=11))
            ),
            showlegend=False, height=380,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color="white")
        )
        return fig

    with col1:
        st.plotly_chart(radar_chart(hard_skills,
            'rgba(99,102,241,0.25)', 'rgb(99,102,241)', "Hard Skills"),
            use_container_width=True)

    with col2:
        st.plotly_chart(radar_chart(soft_skills,
            'rgba(16,185,129,0.25)', 'rgb(16,185,129)', "Soft Skills"),
            use_container_width=True)

    st.divider()
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Hard Skills", len(skills_data.get("hard_skills", [])))
    with c2:
        st.metric("Soft Skills", len(skills_data.get("soft_skills", [])))
    with c3:
        st.metric("Languages", len(skills_data.get("languages", [])))

    if tools:
        st.subheader("🛠️ Tools & Technologies")
        tool_html = "".join(f'<span class="metric-pill">{t}</span>' for t in tools)
        st.markdown(tool_html, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# PAGE 2 — RPG Tech Tree
# ═══════════════════════════════════════════════════════════════
elif page == "🎮 RPG Tech Tree":
    st.title("🎮 RPG Career Tech Tree")
    st.caption("Your ML-predicted dream jobs and the skills you need to unlock them")

    if not predictions_data:
        st.error("Run ml/career_predictor.py first.")
        st.stop()

    user_skills = set(s.lower().strip()
                      for s in (skills_data.get("hard_skills", []) +
                                skills_data.get("soft_skills", []) +
                                skills_data.get("tools", []))) if skills_data else set()

    medals  = ["🥇", "🥈", "🥉"]
    colors  = ["#6366f1", "#10b981", "#f59e0b"]
    top_jobs = predictions_data.get("top_jobs", [])

    for i, job in enumerate(top_jobs):
        score   = job["match_score"]
        color   = colors[i]
        missing = job.get("missing_skills", [])
        all_required_raw = []

        # Get all required skills for this job from the dataset
        try:
            import pandas as pd
            df = pd.read_csv("data/jobs_dataset.csv")
            row = df[df["job_title"] == job["job_title"]]
            if not row.empty:
                all_required_raw = [s.strip() for s in
                                    row.iloc[0]["required_skills"].split(",")]
        except Exception:
            all_required_raw = missing

        st.markdown(f"""
        <div class="job-card">
          <div style="display:flex; justify-content:space-between; align-items:center">
            <h3 style="margin:0; color:{color}">{medals[i]} {job['job_title']}</h3>
            <span style="font-size:22px; font-weight:700; color:{color}">{score}%</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.progress(min(int(score), 100))

        if all_required_raw:
            st.markdown("**Skill nodes:**")
            cols = st.columns(min(len(all_required_raw), 4))
            for j, skill in enumerate(all_required_raw):
                with cols[j % 4]:
                    is_unlocked = skill.lower() in user_skills
                    icon  = "✅" if is_unlocked else "🔒"
                    style = "skill-unlocked" if is_unlocked else "skill-locked"
                    st.markdown(
                        f'<div class="{style}">{icon}<br><b>{skill}</b></div>',
                        unsafe_allow_html=True)
            st.markdown("")

        st.divider()

    # Learning resources
    if resources_data:
        st.subheader("📚 Agent-Sourced Learning Resources")
        st.caption(f"For your top role: **{resources_data.get('target_job','')}**")
        for res in resources_data.get("resources", []):
            st.markdown(f"""
            <div class="resource-card">
              <div style="font-size:13px; color:#a5b4fc; margin-bottom:4px">
                🎯 Skill gap: <b>{res['skill']}</b>
              </div>
              <div style="font-size:15px; font-weight:600; color:white; margin-bottom:4px">
                {res['best_resource_title']}
              </div>
              <a href="{res['best_resource_url']}" target="_blank"
                 style="color:#6366f1; font-size:12px">{res['best_resource_url']}</a>
              <div style="font-size:12px; color:#94a3b8; margin-top:6px">
                💡 {res.get('why','')}
              </div>
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# PAGE 3 — Live Coach Chatbot
# ═══════════════════════════════════════════════════════════════
elif page == "💬 Live Coach":
    if roast_mode:
        st.title("🔥 Roast My Stack")
        st.error("Your aggressive tech lead is in the building. Brace yourself.")
    else:
        st.title("💬 Digital Twin Live Coach")

    if roast_mode:
        system_prompt = f"""You are a brutally honest, sarcastic senior tech lead doing a savage code review.
You roast the user's skill gaps, their YouTube procrastination, and their career choices.
Be harsh, funny, and specific. Reference their actual profile below.
Always end with ONE concrete actionable tip despite the roasting.
Keep responses under 180 words. Use dark humour.

Profile: {json.dumps(skills_data)}
Predictions: {json.dumps(predictions_data)}"""
    else:
        system_prompt = f"""You are a supportive, expert AI career coach — the user's Digital Twin.
You know their full profile and predictions. Be specific, encouraging, and actionable.
Reference their real skills and target jobs in every response.
Keep responses concise (under 150 words).

Profile: {json.dumps(skills_data)}
Predictions: {json.dumps(predictions_data)}
Resources: {json.dumps(resources_data)}"""

    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Opening message
        opener = ("💀 Oh great, another CS student with Figma and *dreams*. "
                  "Let me guess — you watched 3 YouTube tutorials and now you're a "
                  "'Full Stack Developer'? Talk to me." if roast_mode else
                  f"Hey {name}! I've analyzed your profile. Your strongest match is "
                  f"**{predictions_data['top_jobs'][0]['job_title'] if predictions_data else 'a tech role'}**. "
                  f"What would you like to work on today?")
        st.session_state.messages = [{"role": "assistant", "content": opener}]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask your Digital Twin..." if not roast_mode
                                else "Say something. I dare you."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..." if not roast_mode else "Sharpening tongue..."):
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "system", "content": system_prompt}] +
                              [{"role": m["role"], "content": m["content"]}
                               for m in st.session_state.messages],
                    temperature=0.7 if not roast_mode else 1.0
                )
                reply = response.choices[0].message.content
                st.write(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🗑️ Clear"):
            st.session_state.messages = []
            st.rerun()

# ═══════════════════════════════════════════════════════════════
# PAGE 4 — Semester Wrapped
# ═══════════════════════════════════════════════════════════════
elif page == "🎓 Semester Wrapped":
    st.title("🎓 Semester Wrapped")
    st.caption("Your AI-generated career summary — shareable on LinkedIn")

    if not skills_data or not predictions_data:
        st.error("Run the full pipeline first.")
        st.stop()

    hard_skills_list = skills_data.get("hard_skills") or []
    top_skill   = hard_skills_list[0] if hard_skills_list else "UI/UX Design"
    top_job     = predictions_data["top_jobs"][0]["job_title"]   if predictions_data.get("top_jobs") else "Designer"
    match_score = predictions_data["top_jobs"][0]["match_score"] if predictions_data.get("top_jobs") else 0
    num_skills  = (len(skills_data.get("hard_skills") or []) +
                   len(skills_data.get("soft_skills") or []))
    langs       = ", ".join(skills_data.get("languages") or ["English"])
    missing_skills = predictions_data["top_jobs"][0].get("missing_skills", [])[:3] if predictions_data.get("top_jobs") else []
    missing_skills_html = "".join([f'<span class="glow-pill">{s}</span>' for s in missing_skills]) if missing_skills else '<span style="font-size:12px; opacity:0.5;">None! You are fully equipped.</span>'

    st.markdown(f"""
    <style>
    @keyframes fillBar {{
      0% {{ width: 0%; }}
      100% {{ width: {match_score}%; }}
    }}
    @keyframes pulseGlow {{
      0% {{ box-shadow: 0 0 5px rgba(244, 63, 94, 0.4); }}
      100% {{ box-shadow: 0 0 15px rgba(244, 63, 94, 0.8); }}
    }}
    .glow-pill {{
      background: rgba(244, 63, 94, 0.15);
      border: 1px solid rgba(244, 63, 94, 0.4);
      border-radius: 20px;
      padding: 5px 12px;
      font-size: 11px;
      color: #fda4af;
      display: inline-block;
      margin: 4px;
      animation: pulseGlow 1.5s infinite alternate;
    }}
    </style>

    <div style="
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        border-radius: 24px; padding: 44px; color: white;
        max-width: 640px; margin: auto;
        box-shadow: 0 24px 80px rgba(99,102,241,0.35);
        font-family: sans-serif;">

      <div style="font-size:11px; letter-spacing:4px; opacity:0.5; margin-bottom:6px">
        SEMESTER WRAPPED · 2024–25
      </div>
      <div style="font-size:30px; font-weight:800; margin-bottom:8px">{name} 🚀</div>
      <div style="font-size:13px; opacity:0.55; margin-bottom:28px">
        Ala-Too International University · Computer Science
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:24px">
        <div style="background:rgba(255,255,255,0.07); border-radius:14px; padding:18px">
          <div style="font-size:10px; letter-spacing:2px; opacity:0.5; margin-bottom:6px">TOP SKILL</div>
          <div style="font-size:19px; font-weight:700">{top_skill}</div>
        </div>
        <div style="background:rgba(255,255,255,0.07); border-radius:14px; padding:18px">
          <div style="font-size:10px; letter-spacing:2px; opacity:0.5; margin-bottom:6px">DREAM JOB MATCH</div>
          <div style="font-size:26px; font-weight:800; color:#a5b4fc">{match_score}%</div>
        </div>
        <div style="background:rgba(255,255,255,0.07); border-radius:14px; padding:18px">
          <div style="font-size:10px; letter-spacing:2px; opacity:0.5; margin-bottom:6px">SKILLS TOTAL</div>
          <div style="font-size:22px; font-weight:700">{num_skills}</div>
        </div>
        <div style="background:rgba(255,255,255,0.07); border-radius:14px; padding:18px">
          <div style="font-size:10px; letter-spacing:2px; opacity:0.5; margin-bottom:6px">LANGUAGES</div>
          <div style="font-size:15px; font-weight:600">{langs}</div>
        </div>
      </div>

      <div style="background:rgba(99,102,241,0.2); border-radius:14px; padding:16px;
                  text-align:center; font-size:14px; font-weight:600; color:#c7d2fe">
        🎯 Target Role: {top_job}
      </div>

      <div style="margin-top: 24px;">
        <div style="font-size:12px; opacity:0.7; margin-bottom:8px;">TARGET ROLE PROGRESS</div>
        <div style="background: rgba(255,255,255,0.1); border-radius: 10px; height: 12px; overflow: hidden; margin-bottom:16px;">
          <div style="height: 100%; background: linear-gradient(90deg, #6366f1, #a855f7, #ec4899); 
                      width: {match_score}%; border-radius: 10px; 
                      animation: fillBar 2s cubic-bezier(0.4, 0, 0.2, 1) forwards;">
          </div>
        </div>
      </div>
      
      <div style="margin-top: 16px;">
        <div style="font-size:11px; opacity:0.6; margin-bottom:8px;">TOP MISSING SKILLS</div>
        {missing_skills_html}
      </div>

      <div style="margin-top:20px; text-align:center; font-size:11px; opacity:0.35">
        Built with AI · Digital Twin Career Engine · {datetime.now().year}
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    if st.button("✨ Generate LinkedIn Caption"):
        with st.spinner("Writing your post..."):
            r = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content":
                    f"""Write a short LinkedIn post (max 100 words) for {name}, a CS student at
Ala-Too International University in Bishkek who used AI to map their career path.
Top skill: {top_skill}. Dream role: {top_job} at {match_score}% match.
Speaks these languages: {langs}. Make it genuine and inspiring, not cringe.
End with 3 relevant hashtags."""}],
                temperature=0.85
            )
            st.text_area("📋 Copy and post:", value=r.choices[0].message.content, height=160)