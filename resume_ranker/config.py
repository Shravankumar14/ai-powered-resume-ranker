from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
REPORT_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"
SAMPLE_JOB_DESCRIPTION = DATA_DIR / "sample_job_description.txt"

ALLOWED_EXTENSIONS = {"pdf", "txt", "docx", "doc"}

DEFAULT_SKILLS = {
    "python",
    "flask",
    "django",
    "fastapi",
    "sql",
    "postgresql",
    "mysql",
    "mongodb",
    "machine learning",
    "deep learning",
    "nlp",
    "natural language processing",
    "spacy",
    "scikit-learn",
    "sklearn",
    "pandas",
    "numpy",
    "tensorflow",
    "pytorch",
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",
    "git",
    "rest api",
    "data analysis",
    "data visualization",
    "power bi",
    "tableau",
    "excel",
    "javascript",
    "react",
    "node.js",
    "html",
    "css",
}

SCORING_WEIGHTS = {
    "tfidf_similarity": 0.55,
    "skill_coverage": 0.30,
    "keyword_coverage": 0.15,
}

