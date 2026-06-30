from __future__ import annotations

import math
from collections import Counter

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    TfidfVectorizer = None
    cosine_similarity = None

from resume_ranker.config import DEFAULT_SKILLS, SCORING_WEIGHTS
from resume_ranker.nlp import extract_keywords, normalize_text, preprocess_text


def find_skills(text: str, skills: set[str] | None = None) -> set[str]:
    skills = skills or DEFAULT_SKILLS
    normalized = normalize_text(text)
    return {skill for skill in skills if skill in normalized}


def coverage_score(required: set[str], actual: set[str]) -> float:
    if not required:
        return 0.0
    return len(required & actual) / len(required)


def rank_resumes(job_description: str, resumes: list[dict]) -> list[dict]:
    job_processed = preprocess_text(job_description)
    resume_processed = [preprocess_text(resume["text"]) for resume in resumes]

    similarity_scores = similarity_for_documents(job_processed, resume_processed)

    required_skills = find_skills(job_description)
    required_keywords = extract_keywords(job_description)

    ranked = []
    for index, resume in enumerate(resumes):
        resume_text = resume["text"]
        candidate_skills = find_skills(resume_text)
        candidate_keywords = extract_keywords(resume_text)

        skill_score = coverage_score(required_skills, candidate_skills)
        keyword_score = coverage_score(required_keywords, candidate_keywords)
        tfidf_score = float(similarity_scores[index])

        final_score = (
            tfidf_score * SCORING_WEIGHTS["tfidf_similarity"]
            + skill_score * SCORING_WEIGHTS["skill_coverage"]
            + keyword_score * SCORING_WEIGHTS["keyword_coverage"]
        )

        matched_skills = sorted(required_skills & candidate_skills)
        missing_skills = sorted(required_skills - candidate_skills)

        ranked.append(
            {
                "rank": 0,
                "filename": resume["filename"],
                "score": round(final_score * 100, 2),
                "tfidf_score": round(tfidf_score * 100, 2),
                "skill_score": round(skill_score * 100, 2),
                "keyword_score": round(keyword_score * 100, 2),
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "recommendation": recommendation_for(final_score),
            }
        )

    ranked.sort(key=lambda candidate: candidate["score"], reverse=True)
    for rank, candidate in enumerate(ranked, start=1):
        candidate["rank"] = rank

    return ranked


def recommendation_for(score: float) -> str:
    if score >= 0.75:
        return "Strong shortlist"
    if score >= 0.55:
        return "Review manually"
    if score >= 0.35:
        return "Possible backup"
    return "Low match"


def similarity_for_documents(job_text: str, resume_texts: list[str]) -> list[float]:
    if TfidfVectorizer is not None and cosine_similarity is not None:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
        matrix = vectorizer.fit_transform([job_text, *resume_texts])
        return [float(score) for score in cosine_similarity(matrix[0:1], matrix[1:]).flatten()]

    job_vector = Counter(job_text.split())
    return [cosine_from_counters(job_vector, Counter(text.split())) for text in resume_texts]


def cosine_from_counters(left: Counter, right: Counter) -> float:
    shared_terms = set(left) & set(right)
    numerator = sum(left[term] * right[term] for term in shared_terms)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))

    if not left_norm or not right_norm:
        return 0.0

    return numerator / (left_norm * right_norm)
