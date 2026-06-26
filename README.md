# AI Translation Risk Analyzer MVP

This is a simple MVP for a translation risk assessment product.

## What it does

User uploads a PDF document. The app extracts text and returns:

- Risk score from 1-10
- Risk category: LOW, MEDIUM, HIGH
- Document type
- Recommended translation workflow
- Estimated human review time
- Key reasons
- Client-friendly explanation

## How to run locally

1. Install Python 3.10+
2. Open terminal in this folder
3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate it:

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

5. Install requirements:

```bash
pip install -r requirements.txt
```

6. Add your OpenAI API key:

Windows PowerShell:

```bash
$env:OPENAI_API_KEY="your_key_here"
```

Mac/Linux:

```bash
export OPENAI_API_KEY="your_key_here"
```

7. Run the app:

```bash
python app.py
```

8. Open this in your browser:

```text
http://127.0.0.1:5000
```

## Notes

- If you do not add an OpenAI API key, the app still works using a simple keyword-based fallback.
- This is not legal, medical, or certified translation advice.
- For production, add login, database, file privacy controls, payment, and stronger evaluation rules.
