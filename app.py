"""
app.py — Flask web server for the Handwritten Code Judge.
"""

import os
import uuid
import json
from flask import (Flask, render_template, request,
                   redirect, url_for, session, jsonify)
from werkzeug.utils import secure_filename

from problems import all_problems, get_problem
from judge import run_test_cases, validate_syntax
from ocr import image_to_code

# ─────────────────────────────────────────────
#  App Setup
# ─────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "handwritten-judge-secret-key-2024"

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}
MAX_FILE_SIZE_MB = 10

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_MB * 1024 * 1024


def allowed_file(filename: str) -> bool:
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ─────────────────────────────────────────────
#  Routes
# ─────────────────────────────────────────────

@app.route("/")
def index():
    problems = all_problems()
    selected = request.args.get("problem", problems[0]["id"])
    problem  = get_problem(selected)
    return render_template("index.html",
                           problems=problems,
                           selected_problem=problem)


@app.route("/judge", methods=["POST"])
def judge():
    problem_id = request.form.get("problem_id", "")
    mode       = request.form.get("mode", "image")   # "image" or "text"

    if not get_problem(problem_id):
        return redirect(url_for("index"))

    # ── Get code from image upload or direct text paste ──
    code        = ""
    ocr_used    = False
    upload_path = None
    error       = None

    if mode == "text":
        code = request.form.get("code_text", "").strip()
        if not code:
            return redirect(url_for("index", problem=problem_id,
                                    error="Please paste some code."))
    else:
        # Image upload
        if "image" not in request.files or request.files["image"].filename == "":
            return redirect(url_for("index", problem=problem_id,
                                    error="No image uploaded."))

        file = request.files["image"]
        if not allowed_file(file.filename):
            return redirect(url_for("index", problem=problem_id,
                                    error="Invalid file type. Use PNG/JPG."))

        filename    = secure_filename(f"{uuid.uuid4()}_{file.filename}")
        upload_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(upload_path)

        try:
            code    = image_to_code(upload_path)
            ocr_used = True
        except Exception as e:
            error = f"OCR failed: {str(e)}"
            code  = ""

    # ── Validate syntax ──
    syntax_ok, syntax_error = validate_syntax(code) if code else (False, "No code extracted.")

    # ── Run test cases ──
    result_data = None
    if syntax_ok and code:
        result_data = run_test_cases(code, problem_id)
    else:
        # Build a minimal error response
        problem = get_problem(problem_id)
        result_data = {
            "problem": problem,
            "code":    code,
            "results": [],
            "summary": {"total": 0, "passed": 0, "failed": 0},
            "syntax_error": syntax_error or error,
        }

    # Attach extra metadata
    result_data["ocr_used"]    = ocr_used
    result_data["syntax_ok"]   = syntax_ok
    result_data["syntax_error"] = result_data.get("syntax_error", syntax_error)

    # Store in session (lightweight — avoids URL length issues)
    session["last_result"] = result_data
    return redirect(url_for("result"))


@app.route("/result")
def result():
    data = session.get("last_result")
    if not data:
        return redirect(url_for("index"))
    problems = all_problems()
    return render_template("result.html", data=data, problems=problems)


@app.route("/api/problem/<problem_id>")
def api_problem(problem_id):
    """AJAX endpoint — returns problem description as JSON."""
    p = get_problem(problem_id)
    if not p:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"id": p["id"], "title": p["title"],
                    "description": p["description"]})


# ─────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  Handwritten Code Judge")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
