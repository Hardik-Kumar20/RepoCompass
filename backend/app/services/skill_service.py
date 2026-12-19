# 1. Languages: Python, JavaScript, Java, C++, etc.
# 2. Technologies: React, FastAPI, Express, Django, etc., from repository topics and descriptions.
# 3. Experience signals: repository count, stars, and recent activity.
# 4. Manual skills: technologies the developer knows but hasn't demonstrated on GitHub.




TECHNOLOGY_KEYWORDS = {
    "react": ["react"],
    "node.js": ["node", "nodejs"],
    "express": ["express"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "mongodb": ["mongodb", "mongoose"],
    "postgresql": ["postgres", "postgresql"],
    "docker": ["docker"],
    "aws": ["aws", "amazon-web-services"],
    "redis": ["redis"],
    "machine learning": ["machine-learning", "ml"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
}


def infer_skills(repositories: list , manual_skills: list = None):
    language_counts = {}
    detected_technologies = set()

    for repo in repositories:
        language = repo.get("language")

        if language:
            language_counts[language] = (
                language_counts.get(language, 0) + 1
            )

        
        searchable_text = " ".join([
            repo.get("name") or "",
            repo.get("description") or "",
            " ".join(repo.get("topics") or [])
        ]).lower()


        for technology, keywords in TECHNOLOGY_KEYWORDS.items():
            if any(keyword in searchable_text for keyword in keywords):
                detected_technologies.add(technology)

        
    manual_skills = manual_skills or []

    for skill in manual_skills:
        if skill.strip():
            detected_technologies.add(skill.strip())


    languages = sorted(
        language_counts,
        key=lambda language: language_counts[language],
        reverse=True
    )


    return {
        "languages": languages,
        "technology_skills": sorted(detected_technologies),
        "language_usage": language_counts,
        "self_reported_skills": sorted(manual_skills),
        "repository_count": len(repositories),
    }
