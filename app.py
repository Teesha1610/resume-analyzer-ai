from flask import Flask, render_template, request, jsonify, Response, stream_with_context
import ollama
import json
import os
from werkzeug.utils import secure_filename

# PDF reading
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    import pdfplumber
    PLUMBER_SUPPORT = True
except ImportError:
    PLUMBER_SUPPORT = False

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath):
    text = ""
    # Try pdfplumber first (better)
    if PLUMBER_SUPPORT:
        try:
            import pdfplumber
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text += t + "\n"
            if text.strip():
                return text
        except:
            pass
    # Fallback to PyPDF2
    if PDF_SUPPORT:
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    t = page.extract_text()
                    if t:
                        text += t + "\n"
        except Exception as e:
            return None
    return text if text.strip() else None

def build_prompt(resume_text, job_role=""):
    job_context = f"The candidate is targeting: {job_role}" if job_role else "Analyze for general software/AI roles."
    return f"""You are an expert tech recruiter and career coach at a top tech company. Analyze this resume thoroughly.

{job_context}

RESUME:
{resume_text[:4000]}

Provide a detailed analysis with these exact sections:

## Overall Score: X/10

## ✅ Strengths
List 3-5 specific strengths from this resume.

## ⚠️ Weaknesses  
List 3-5 specific areas that need improvement.

## 🎯 Missing Keywords
List important technical keywords/skills missing for this role.

## 📝 Bullet Point Improvements
Pick 2-3 weak bullet points and rewrite them with stronger action verbs and quantifiable impact.

## 💡 Top 3 Recommendations
Give the 3 most impactful changes this person should make right now.

## 🏆 ATS Score: X/10
Rate how well this resume will pass Applicant Tracking Systems and why.

Be specific, honest, and actionable. Reference actual content from the resume."""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/models')
def get_models():
    try:
        models = ollama.list()
        names = [m.model for m in models.models]
        return jsonify({"models": names, "status": "ok"})
    except:
        return jsonify({"models": ["llama3.2:1b"], "status": "ok"})

@app.route('/api/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['resume']
    job_role = request.form.get('job_role', '').strip()
    model = request.form.get('model', 'llama3.2:1b')

    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF or TXT files allowed"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Extract text
    if filename.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            resume_text = f.read()
    else:
        resume_text = extract_text_from_pdf(filepath)

    # Cleanup file
    try:
        os.remove(filepath)
    except:
        pass

    if not resume_text or len(resume_text.strip()) < 50:
        return jsonify({"error": "Could not extract text from file. Try a text-based PDF or .txt file."}), 400

    prompt = build_prompt(resume_text, job_role)

    def generate():
        try:
            stream = ollama.chat(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )
            for chunk in stream:
                token = chunk["message"]["content"]
                yield f"data: {json.dumps({'token': token, 'done': False})}\n\n"
            yield f"data: {json.dumps({'token': '', 'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")

if __name__ == '__main__':
    print("\n📄 Resume Analyzer running at http://localhost:5000\n")
    app.run(debug=True, threaded=True)
