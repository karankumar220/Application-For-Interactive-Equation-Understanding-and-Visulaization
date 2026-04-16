from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import anthropic
import ast
import re
import json
import os

app = FastAPI(title="IntelliReview")

# Only mount /static if the directory exists (prevents startup crash)
if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

client = anthropic.Anthropic()

class CodeRequest(BaseModel):
    code: str
    language: str = "python"

def static_python_analysis(code: str) -> list[dict]:
    """Basic static analysis without external tools."""
    issues = []
    lines = code.split('\n')

    for i, line in enumerate(lines, 1):
        # Check for bare except
        if re.search(r'except\s*:', line):
            issues.append({"line": i, "type": "warning", "message": "Bare except clause — catches all exceptions including system exits"})
        # Check for eval/exec
        if re.search(r'\beval\s*\(', line):
            issues.append({"line": i, "type": "error", "message": "Use of eval() is a security risk"})
        if re.search(r'\bexec\s*\(', line):
            issues.append({"line": i, "type": "error", "message": "Use of exec() is dangerous and hard to debug"})
        # Check for print as debugging
        if re.search(r'\bprint\s*\(', line) and 'logger' not in code:
            issues.append({"line": i, "type": "info", "message": "Consider using logging instead of print() for production code"})
        # Check long lines
        if len(line) > 100:
            issues.append({"line": i, "type": "warning", "message": f"Line too long ({len(line)} chars) — PEP8 recommends max 79"})
        # Check for TODO/FIXME
        if re.search(r'#\s*(TODO|FIXME|HACK|XXX)', line, re.IGNORECASE):
            issues.append({"line": i, "type": "info", "message": "Unresolved comment marker found"})

    # Try AST parse
    try:
        ast.parse(code)
    except SyntaxError as e:
        issues.append({"line": e.lineno or 0, "type": "error", "message": f"Syntax error: {e.msg}"})

    return issues

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/review")
async def review_code(req: CodeRequest):
    # Static analysis for Python
    static_issues = []
    if req.language == "python":
        static_issues = static_python_analysis(req.code)

    prompt = f"""You are a senior software engineer doing a thorough code review. Analyze this {req.language} code:

```{req.language}
{req.code}
```

Respond ONLY with a valid JSON object (no markdown, no extra text) with this exact structure:
{{
  "quality_score": <integer 0-100>,
  "summary": "<2-3 sentence overall assessment>",
  "bugs": [
    {{"line": <int or null>, "severity": "critical|high|medium|low", "issue": "<description>", "fix": "<suggested fix>"}}
  ],
  "improvements": [
    {{"category": "<Performance|Readability|Security|Best Practice|Architecture>", "suggestion": "<actionable suggestion>", "example": "<optional code snippet>"}}
  ],
  "good_practices": ["<thing done well>"],
  "grade": "<A|B|C|D|F>"
}}"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = message.content[0].text.strip()
        # Strip markdown fences if present
        raw = re.sub(r'^```[a-z]*\n?', '', raw)
        raw = re.sub(r'\n?```$', '', raw)

        ai_result = json.loads(raw)
        ai_result["static_issues"] = static_issues
        return ai_result

    except anthropic.AuthenticationError:
        raise HTTPException(status_code=401, detail="Invalid Anthropic API key. Please check your ANTHROPIC_API_KEY environment variable.")
    except anthropic.RateLimitError:
        raise HTTPException(status_code=429, detail="Rate limit reached. Please wait a moment and try again.")
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response as JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
