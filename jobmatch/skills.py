from __future__ import annotations


SKILL_ALIASES: dict[str, tuple[str, ...]] = {
    "Python": ("python",),
    "Django": ("django",),
    "FastAPI": ("fastapi", "fast api"),
    "Streamlit": ("streamlit",),
    "Flask": ("flask",),
    "React": ("react", "react.js", "reactjs"),
    "Next.js": ("next.js", "nextjs", "next js"),
    "Node.js": ("node.js", "nodejs", "node js"),
    "JavaScript": ("javascript", "js"),
    "TypeScript": ("typescript", "ts"),
    "Java": ("java",),
    "Spring Boot": ("spring boot", "springboot"),
    "SQL": ("sql",),
    "SQLite": ("sqlite", "sqlite3"),
    "PostgreSQL": ("postgresql", "postgres"),
    "MySQL": ("mysql",),
    "Oracle": ("oracle", "oracle db"),
    "MongoDB": ("mongodb", "mongo"),
    "REST API": ("rest api", "restful", "api development"),
    "GraphQL": ("graphql",),
    "Docker": ("docker", "container"),
    "Kubernetes": ("kubernetes", "k8s"),
    "AWS": ("aws", "amazon web services"),
    "Azure": ("azure",),
    "GCP": ("gcp", "google cloud"),
    "Linux": ("linux", "ubuntu"),
    "Git": ("git",),
    "GitHub": ("github",),
    "CI/CD": ("ci/cd", "cicd", "github actions", "gitlab ci"),
    "Machine Learning": ("machine learning", "ml"),
    "Deep Learning": ("deep learning",),
    "NLP": ("nlp", "natural language processing"),
    "LLM": ("llm", "large language model", "large language models"),
    "RAG": ("rag", "retrieval augmented generation", "retrieval-augmented generation"),
    "LangChain": ("langchain",),
    "OpenAI": ("openai", "gpt"),
    "Gemini": ("gemini", "google generative ai"),
    "Pandas": ("pandas",),
    "NumPy": ("numpy",),
    "Scikit-learn": ("scikit-learn", "sklearn"),
    "TensorFlow": ("tensorflow",),
    "PyTorch": ("pytorch",),
    "Data Analysis": ("data analysis", "analytics"),
    "MLOps": ("mlops", "model deployment", "model serving"),
    "Prompt Engineering": ("prompt engineering", "prompting"),
    "Web Scraping": ("web scraping", "scraping", "beautifulsoup", "selenium", "playwright"),
    "Automation": ("automation", "workflow automation"),
    "Security": ("security", "cybersecurity", "network security"),
    "Networking": ("networking", "tcp", "udp", "packet"),
}


def extract_skills(text: str) -> list[str]:
    lowered = f" {text.lower()} "
    found = []
    for skill, aliases in SKILL_ALIASES.items():
        if any(f" {alias.lower()} " in lowered or alias.lower() in lowered for alias in aliases):
            found.append(skill)
    return sorted(set(found))
