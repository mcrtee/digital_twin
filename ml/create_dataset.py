import pandas as pd

# Realistic tech job dataset — expand this as much as you want
jobs = [
    {"job_title": "UI/UX Designer",          "required_skills": "figma, ui/ux design, user research, wireframing, prototyping, adobe xd, communication, critical thinking"},
    {"job_title": "Front-end Developer",      "required_skills": "javascript, react, html, css, figma, git, rest apis, ui/ux design, typescript"},
    {"job_title": "Full Stack Developer",     "required_skills": "javascript, react, node.js, python, sql, git, rest apis, docker"},
    {"job_title": "Product Designer",         "required_skills": "figma, ui/ux design, user research, prototyping, communication, critical thinking, creative thinking, adobe xd"},
    {"job_title": "3D Artist / Designer",     "required_skills": "blender, 3d modeling, python, creative thinking, figma, animation, rendering, adobe suite"},
    {"job_title": "Creative Technologist",    "required_skills": "python, javascript, 3d modeling, blender, creative thinking, front-end development, webgl, figma"},
    {"job_title": "AI Interaction Designer",  "required_skills": "figma, ui/ux design, python, llms, prompt engineering, javascript, critical thinking, communication"},
    {"job_title": "Data Scientist",           "required_skills": "python, machine learning, statistics, sql, tensorflow, data visualization, pandas, numpy"},
    {"job_title": "ML Engineer",              "required_skills": "python, tensorflow, pytorch, mlops, docker, kubernetes, ci/cd, machine learning"},
    {"job_title": "Backend Developer",        "required_skills": "python, node.js, sql, rest apis, docker, postgresql, git, system design"},
    {"job_title": "Data Analyst",             "required_skills": "sql, python, excel, tableau, statistics, data visualization, critical thinking, communication"},
    {"job_title": "Game Developer",           "required_skills": "python, java, 3d modeling, blender, unity, c#, creative thinking, problem-solving"},
    {"job_title": "Product Manager",          "required_skills": "communication, critical thinking, public speaking, sql, user research, agile, roadmapping, figma"},
    {"job_title": "DevOps Engineer",          "required_skills": "docker, kubernetes, ci/cd, linux, terraform, aws, git, python"},
    {"job_title": "Mobile Developer",         "required_skills": "java, kotlin, swift, rest apis, git, ui/ux design, figma, sql"},
    {"job_title": "Cloud Architect",          "required_skills": "aws, azure, terraform, docker, kubernetes, python, networking, security"},
    {"job_title": "Cybersecurity Analyst",    "required_skills": "networking, linux, python, security, ethical hacking, critical thinking, sql, risk assessment"},
    {"job_title": "NLP Engineer",             "required_skills": "python, nlp, transformers, huggingface, tensorflow, pytorch, llms, text processing"},
    {"job_title": "Research Scientist",       "required_skills": "python, research, statistics, critical thinking, academic writing, mathematics, data analysis, communication"},
    {"job_title": "Technical Writer",         "required_skills": "communication, critical thinking, academic writing, public speaking, english, python, research, documentation"},
]

df = pd.DataFrame(jobs)
df.to_csv("data/jobs_dataset.csv", index=False)
print("✅ Created data/jobs_dataset.csv with", len(df), "jobs")