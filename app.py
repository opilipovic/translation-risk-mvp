import os
import json
from flask import Flask, render_template, request
from pypdf import PdfReader
from openai import OpenAI

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

RISK_PROMPT = """
You are an expert translation risk assessment assistant for professional translation agencies.

Your job is NOT to translate the document. Your job is to evaluate how risky it would be to translate it using AI.

Classify the uploaded document into one of these categories:

LOW RISK:
- marketing copy
- blog posts
- casual emails
- internal communication
- general non-sensitive content

MEDIUM RISK:
- CVs/resumes
- school documents
- business proposals
- presentations
- product descriptions
- customer-facing documents where wording matters

HIGH RISK:
- contracts
- legal documents
- government documents
- medical records
- financial statements
- immigration documents
- notarized/certified translations
- documents where mistranslation could create legal, financial, medical, or official consequences

Return your answer ONLY as valid JSON with this exact structure:
{
  "risk_score": 1-10,
  "risk_category": "LOW" | "MEDIUM" | "HIGH",
  "document_type": "short description",
  "recommended_workflow": "AI only" | "AI + human review" | "Professional human translator required" | "Certified translator / court interpreter required",
  "estimated_review_time": "short estimate",
  "key_reasons": ["reason 1", "reason 2", "reason 3"],
  "client_explanation": "simple explanation written for a translation agency owner"
}
"""


def extract_pdf_text(file_stream, max_pages=8):
    reader = PdfReader(file_stream)
    texts = []
    for i, page in enumerate(reader.pages[:max_pages]):
        text = page.extract_text() or ""
        texts.append(text)
    return "\n\n".join(texts).strip()


def fallback_analysis(text):
    lower = text.lower()
    high_words = ["contract", "agreement", "court", "legal", "medical", "patient", "invoice", "financial", "passport", "visa", "government", "notary", "certified"]
    medium_words = ["resume", "cv", "proposal", "presentation", "diploma", "certificate", "school", "business"]

    if any(w in lower for w in high_words):
        category = "HIGH"
        score = 8
        workflow = "Professional human translator required"
    elif any(w in lower for w in medium_words):
        category = "MEDIUM"
        score = 5
        workflow = "AI + human review"
    else:
        category = "LOW"
        score = 3
        workflow = "AI only"

    return {
        "risk_score": score,
        "risk_category": category,
        "document_type": "Automatically detected document",
        "recommended_workflow": workflow,
        "estimated_review_time": "10-30 minutes depending on length",
        "key_reasons": [
            "The system used keyword-based fallback analysis because OpenAI API key was not configured.",
            "This result is only for prototype testing.",
            "A production version should use AI analysis and human validation."
        ],
        "client_explanation": "This is a prototype-level risk estimate. Add your OpenAI API key for stronger document analysis."
    }


def analyze_with_openai(text):
    if not os.getenv('OPENAI_API_KEY'):
        return fallback_analysis(text)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": RISK_PROMPT},
            {"role": "user", "content": f"Analyze this document text:\n\n{text[:12000]}"}
        ],
        temperature=0.2,
    )

    raw = response.choices[0].message.content
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "risk_score": "Unknown",
            "risk_category": "Unknown",
            "document_type": "Unknown",
            "recommended_workflow": "Manual review required",
            "estimated_review_time": "Unknown",
            "key_reasons": ["AI response could not be parsed as JSON."],
            "client_explanation": raw
        }


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        uploaded_file = request.files.get('document')
        if not uploaded_file or uploaded_file.filename == '':
            return render_template('index.html', error='Please upload a PDF file.')

        if not uploaded_file.filename.lower().endswith('.pdf'):
            return render_template('index.html', error='Only PDF files are supported in this MVP.')

        try:
            text = extract_pdf_text(uploaded_file)
            if not text:
                return render_template('index.html', error='Could not extract text from this PDF. Try a text-based PDF, not a scanned image.')
            result = analyze_with_openai(text)
            return render_template('result.html', result=result)
        except Exception as e:
            return render_template('index.html', error=f'Error processing file: {str(e)}')

    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)
