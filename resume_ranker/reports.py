from __future__ import annotations

from pathlib import Path
import csv


def build_csv_report(candidates: list[dict], output_path: Path) -> Path:
    rows = []
    for candidate in candidates:
        rows.append(
            {
                "Rank": candidate["rank"],
                "Candidate File": candidate["filename"],
                "Final Score": candidate["score"],
                "TF-IDF Score": candidate["tfidf_score"],
                "Skill Score": candidate["skill_score"],
                "Keyword Score": candidate["keyword_score"],
                "Recommendation": candidate["recommendation"],
                "Matched Skills": ", ".join(candidate["matched_skills"]),
                "Missing Skills": ", ".join(candidate["missing_skills"]),
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not rows:
        return output_path

    with output_path.open("w", newline="", encoding="utf-8") as report_file:
        writer = csv.DictWriter(report_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    return output_path
