from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR)
)

app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

ALLOWED = {"pdf", "txt"}


def clean_text(value):
    return re.sub(r"\s+", " ", value or "").strip()


def summarize(text, limit=5):
    sentences = re.split(r"(?<=[.!?])\s+", clean_text(text))
    sentences = [s for s in sentences if len(s.split()) > 4]

    if not sentences:
        return "Not enough text to create a summary."

    ranked = sorted(
        enumerate(sentences),
        key=lambda x: len(x[1].split()),
        reverse=True
    )[:limit]

    selected = {i for i, _ in ranked}

    return " ".join(
        sentence for i, sentence in enumerate(sentences)
        if i in selected
    )


def tutor_reply(question):
    q = question.lower()

    if not q:
        return "Please enter a question."

    if "python" in q:
        return "Python is a beginner-friendly programming language. Learn variables, data types, conditions, loops, functions, lists and dictionaries."

    if "machine learning" in q:
        return "Machine Learning is a branch of AI where computers learn patterns from data. Its workflow includes data collection, preprocessing, training and testing."

    if "artificial intelligence" in q or " ai " in f" {q} ":
        return "Artificial Intelligence enables computers to perform tasks that normally require human intelligence, such as learning, reasoning and problem-solving."

    if "tf-idf" in q:
        return "TF-IDF converts text into numerical features. It gives importance to words that are frequent in one document but uncommon across other documents."

    if "loop" in q:
        return "A loop repeats a block of code. Common loops include for loops and while loops."

    if "html" in q:
        return "HTML stands for HyperText Markup Language. It is used to structure web pages using elements such as headings, paragraphs, images and links."

    return (
        "Let's understand this step by step. First learn the basic concept, "
        "then study examples and finally practise questions. "
        "This is a demo tutor with predefined responses, not a live AI model."
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    question = data.get("message", "")

    return jsonify({
        "reply": tutor_reply(question)
    })


@app.route("/api/notes", methods=["POST"])
def notes():
    data = request.get_json(silent=True) or {}
    text = clean_text(data.get("text", ""))

    if len(text) < 30:
        return jsonify({
            "error": "Please enter at least 30 characters."
        }), 400

    return jsonify({
        "summary": summarize(text, 6)
    })


@app.route("/api/quiz", methods=["POST"])
def quiz():
    data = request.get_json(silent=True) or {}
    topic = clean_text(data.get("topic", "")) or "General Learning"

    questions = [
        {
            "q": f"What is the best way to start learning {topic}?",
            "options": [
                "Understand basic concepts",
                "Skip the basics",
                "Avoid practice",
                "Only memorize"
            ],
            "answer": 0
        },
        {
            "q": f"How can you improve your knowledge of {topic}?",
            "options": [
                "Never revise",
                "Practice questions",
                "Ignore mistakes",
                "Stop learning"
            ],
            "answer": 1
        },
        {
            "q": f"What should you do after making a mistake in {topic}?",
            "options": [
                "Give up",
                "Ignore it",
                "Understand and correct it",
                "Stop practising"
            ],
            "answer": 2
        }
    ]

    return jsonify({
        "topic": topic,
        "questions": questions
    })


@app.route("/api/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file or not file.filename:
        return jsonify({"error": "Please select a file."}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()

    if ext not in ALLOWED:
        return jsonify({"error": "Only PDF and TXT files are supported."}), 400

    safe_name = secure_filename(file.filename)
    path = UPLOAD_DIR / safe_name

    file.save(path)

    try:
        if ext == "txt":
            extracted = path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        else:
            try:
                import fitz

                doc = fitz.open(path)
                extracted = "\n".join(
                    page.get_text() for page in doc
                )
                doc.close()

            except ImportError:
                return jsonify({
                    "error": "Install PyMuPDF using: py -m pip install pymupdf"
                }), 500

        extracted = clean_text(extracted)

        if not extracted:
            return jsonify({
                "error": "No readable text found in this file."
            }), 400

        return jsonify({
            "filename": safe_name,
            "text": extracted[:20000],
            "summary": summarize(extracted, 6)
        })

    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    print("Application:", BASE_DIR)
    print("Template folder exists:", TEMPLATE_DIR.exists())
    print("HTML file exists:", (TEMPLATE_DIR / "index.html").exists())

    app.run(debug=True)