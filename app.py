from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from flask import Flask, Response, flash, redirect, render_template, request, send_file, url_for
from werkzeug.utils import secure_filename

from resume_ranker.config import ALLOWED_EXTENSIONS, REPORT_DIR, SAMPLE_JOB_DESCRIPTION, UPLOAD_DIR
from resume_ranker.extraction import extract_text_from_file
from resume_ranker.reports import build_csv_report
from resume_ranker.scoring import rank_resumes


app = Flask(__name__)
app.secret_key = "change-this-secret-key-in-production"

UPLOAD_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    sample_job_description = SAMPLE_JOB_DESCRIPTION.read_text(encoding="utf-8")
    return render_template("index.html", sample_job_description=sample_job_description)


@app.route("/rank", methods=["POST"])
def rank():
    job_description = request.form.get("job_description", "").strip()
    files = request.files.getlist("resumes")

    if not job_description:
        flash("Add a job description before ranking resumes.", "error")
        return redirect(url_for("index"))

    if not files or all(not file.filename for file in files):
        flash("Upload at least one resume.", "error")
        return redirect(url_for("index"))

    resumes = []
    extraction_errors = []

    batch_id = uuid4().hex[:10]
    batch_dir = UPLOAD_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    for uploaded_file in files:
        if not uploaded_file.filename:
            continue

        original_name = secure_filename(uploaded_file.filename)
        if not allowed_file(original_name):
            extraction_errors.append(f"{uploaded_file.filename}: unsupported file type")
            continue

        saved_path = batch_dir / original_name
        uploaded_file.save(saved_path)

        try:
            text = extract_text_from_file(saved_path)
        except Exception as exc:
            extraction_errors.append(f"{uploaded_file.filename}: {exc}")
            continue

        if not text.strip():
            extraction_errors.append(f"{uploaded_file.filename}: no readable text found")
            continue

        resumes.append({"filename": uploaded_file.filename, "text": text})

    if not resumes:
        for error in extraction_errors:
            flash(error, "error")
        flash("No resumes could be ranked.", "error")
        return redirect(url_for("index"))

    ranked_candidates = rank_resumes(job_description, resumes)
    report_path = build_csv_report(ranked_candidates, REPORT_DIR / f"resume_rank_report_{batch_id}.csv")

    for error in extraction_errors:
        flash(error, "warning")

    return render_template(
        "index.html",
        sample_job_description=job_description,
        results=ranked_candidates,
        report_filename=report_path.name,
    )


@app.route("/reports/<path:filename>", methods=["GET"])
def download_report(filename: str):
    path = REPORT_DIR / secure_filename(filename)
    if not path.exists():
        return Response("Report not found", status=404)
    return send_file(path, as_attachment=True, download_name=path.name)


if __name__ == "__main__":
    app.run(debug=True)

