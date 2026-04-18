from flask import Flask, request, render_template, redirect, url_for
from detector.unused_variables import detect_unused_variables
from detector.missing_return    import detect_missing_return
from detector.syntax_error      import detect_syntax_errors
from detector.report            import generate_report
from database.models            import db, Analysis
import ast
import os
from flask import Flask, request, render_template, redirect, url_for, send_file
from detector.pdf_report import generate_pdf

app = Flask(__name__)

# ── Database Config ──
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = \
    'sqlite:///' + os.path.join(basedir, 'database', 'history.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create tables on startup
with app.app_context():
    db.create_all()

# ── Home Page ──
@app.route("/")
def home():
    return render_template("index.html")

# ── Analyze Code ──
@app.route("/analyze", methods=["POST"])
def analyze():
    code = ""

    # Option 1: File Upload
    uploaded_file = request.files.get("file")
    if uploaded_file and uploaded_file.filename.endswith(".py"):
        code = uploaded_file.read().decode("utf-8")

    # Option 2: Pasted Code
    else:
        code = request.form.get("code", "").strip()

    # Nothing submitted
    if not code:
        return render_template("index.html",
            error="⚠️ Please paste some code or upload a .py file!")

    # Step 1: Syntax check
    syntax_bugs = detect_syntax_errors(code)
    if syntax_bugs:
        report = generate_report(syntax_bugs)
        save_to_db(code, report)
        return render_template("report.html", report=report, code=code)

    # Step 2: Parse + detect
    tree  = ast.parse(code)
    bugs  = []
    bugs += detect_unused_variables(tree)
    bugs += detect_missing_return(tree)

    # Step 3: Generate report
    report = generate_report(bugs)

    # Step 4: Save to database ← NEW!
    save_to_db(code, report)

    return render_template("report.html", report=report, code=code)

# ── Save to DB ──
def save_to_db(code, report):
    analysis = Analysis(
        code       = code,
        total_bugs = report["total"],
        errors     = report["errors"],
        warnings   = report["warnings"],
        score      = report["score"],
        grade      = report["grade"]["label"]
    )
    db.session.add(analysis)
    db.session.commit()

# ── History Page ──
@app.route("/history")
def history():
    analyses = Analysis.query.order_by(Analysis.created_at.desc()).all()
    return render_template("history.html", analyses=analyses)

# ── Delete History ──
@app.route("/delete/<int:id>")
def delete(id):
    analysis = Analysis.query.get_or_404(id)
    db.session.delete(analysis)
    db.session.commit()
    return redirect(url_for('history'))

# ── Download PDF ──
@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    code        = request.form.get("code", "")
    total       = int(request.form.get("total", 0))
    errors      = int(request.form.get("errors", 0))
    warnings    = int(request.form.get("warnings", 0))
    score       = int(request.form.get("score", 100))
    grade_label = request.form.get("grade_label", "Excellent")

    # Rebuild report dict
    report = {
        "total"   : total,
        "errors"  : errors,
        "warnings": warnings,
        "score"   : score,
        "grade"   : {"label": grade_label},
        "bugs"    : []
    }

    # Rebuild bugs from form
    bug_count = int(request.form.get("bug_count", 0))
    for i in range(bug_count):
        report["bugs"].append({
            "severity"  : request.form.get(f"bug_severity_{i}"),
            "type"      : request.form.get(f"bug_type_{i}"),
            "message"   : request.form.get(f"bug_message_{i}"),
            "line"      : int(request.form.get(f"bug_line_{i}", 0)),
            "suggestion": request.form.get(f"bug_suggestion_{i}")
        })

    pdf_buffer = generate_pdf(report, code)

    return send_file(
        pdf_buffer,
        as_attachment = True,
        download_name = "bug_report.pdf",
        mimetype      = "application/pdf"
    )

if __name__ == "__main__":
    app.run(debug=True)