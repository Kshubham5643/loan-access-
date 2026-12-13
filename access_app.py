#!/usr/bin/env python3
"""
Loan Approval Prediction - Access Interface
Pure Python (no extra packages needed)

How to run:
    python access_app.py
Then open browser:
    http://127.0.0.1:8080
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import html
import socket

HOST = "0.0.0.0"
PORT = 8080


def predict_loan(income, credit_history, employment_status, loan_amount):
    """Simple prediction logic matching the Orange project features."""
    score = 0.0

    # Income
    if income >= 60000:
        score += 3.0
    elif income >= 45000:
        score += 2.0
    elif income >= 30000:
        score += 1.0
    else:
        score -= 0.5

    # Credit History (most important)
    if credit_history == "Good":
        score += 3.5
    elif credit_history == "Average":
        score += 1.0
    else:  # Poor
        score -= 1.5

    # Employment Status
    if employment_status == "Employed":
        score += 2.0
    elif employment_status == "Self-Employed":
        score += 1.0
    else:  # Unemployed
        score -= 1.0

    # Loan amount vs income risk
    if income > 0:
        ratio = loan_amount / income
        if ratio > 10:
            score -= 1.5
        elif ratio > 7:
            score -= 0.5

    approved = score >= 4.0
    confidence = min(95, max(15, int(50 + score * 8)))
    return ("Yes" if approved else "No"), confidence


def build_page(result=None, confidence=None, form=None, error=None):
    form = form or {
        "income": "",
        "credit_history": "Good",
        "employment_status": "Employed",
        "loan_amount": "",
    }

    result_html = ""
    if error:
        result_html = f'''
        <div class="result result-error">
            <h2>Error</h2>
            <p>{html.escape(str(error))}</p>
        </div>'''
    elif result == "Yes":
        result_html = f'''
        <div class="result result-yes">
            <h2>Loan Approved : YES</h2>
            <p>Confidence: {confidence}%</p>
        </div>'''
    elif result == "No":
        result_html = f'''
        <div class="result result-no">
            <h2>Loan Approved : NO</h2>
            <p>Confidence of Approval: {confidence}%</p>
        </div>'''

    credit_opts = ""
    for v in ["Good", "Average", "Poor"]:
        sel = " selected" if form["credit_history"] == v else ""
        credit_opts += f'<option value="{v}"{sel}>{v}</option>'

    emp_opts = ""
    for v in ["Employed", "Self-Employed", "Unemployed"]:
        sel = " selected" if form["employment_status"] == v else ""
        emp_opts += f'<option value="{v}"{sel}>{v}</option>'

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Loan Approval Prediction</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; font-family:Segoe UI,Tahoma,Geneva,Verdana,sans-serif; }}
body {{
    background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 55%, #2c7a7b 100%);
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 20px;
}}
.box {{
    background: #fff;
    border-radius: 16px;
    box-shadow: 0 20px 50px rgba(0,0,0,0.28);
    width: 100%;
    max-width: 460px;
    overflow: hidden;
}}
.header {{
    background: #1a365d;
    color: #fff;
    padding: 20px 24px;
    text-align: center;
}}
.header h1 {{ font-size: 1.3rem; }}
.header p {{ font-size: 0.82rem; opacity: 0.85; margin-top: 5px; }}
.body {{ padding: 26px 24px; }}
.group {{ margin-bottom: 16px; }}
label {{ display:block; font-size:0.9rem; font-weight:600; color:#2d3748; margin-bottom:5px; }}
input, select {{
    width:100%; padding:11px 13px; border:1.5px solid #cbd5e0;
    border-radius:8px; font-size:0.95rem; background:#f7fafc; color:#1a202c;
}}
input:focus, select:focus {{
    outline:none; border-color:#2b6cb0;
    box-shadow:0 0 0 3px rgba(43,108,176,0.18); background:#fff;
}}
.note {{ font-size:0.78rem; color:#718096; margin-top:3px; }}
.btn {{
    width:100%; padding:13px; margin-top:6px;
    background:#2b6cb0; color:#fff; border:none; border-radius:8px;
    font-size:1.05rem; font-weight:600; cursor:pointer;
}}
.btn:hover {{ background:#1a365d; }}
.result {{ margin-top:22px; padding:16px; border-radius:10px; text-align:center; }}
.result-yes {{ background:#c6f6d5; border:2px solid #38a169; color:#22543d; }}
.result-no  {{ background:#fed7d7; border:2px solid #e53e3e; color:#742a2a; }}
.result-error {{ background:#feebc8; border:2px solid #dd6b20; color:#7b341e; }}
.result h2 {{ font-size:1.2rem; margin-bottom:4px; }}
.footer {{
    text-align:center; padding:12px 16px 16px;
    font-size:0.75rem; color:#718096; border-top:1px solid #edf2f7;
}}
</style>
</head>
<body>
<div class="box">
    <div class="header">
        <h1>Loan Approval Prediction</h1>
        <p>AI-Based Access System | Orange Data Mining Project</p>
    </div>
    <div class="body">
        <form method="POST" action="/">
            <div class="group">
                <label>Monthly Income (Rs)</label>
                <input type="number" name="income" placeholder="e.g. 45000"
                       min="5000" max="500000" required value="{html.escape(str(form['income']))}">
                <div class="note">Enter applicant monthly income</div>
            </div>
            <div class="group">
                <label>Credit History</label>
                <select name="credit_history">{credit_opts}</select>
            </div>
            <div class="group">
                <label>Employment Status</label>
                <select name="employment_status">{emp_opts}</select>
            </div>
            <div class="group">
                <label>Loan Amount Requested (Rs)</label>
                <input type="number" name="loan_amount" placeholder="e.g. 200000"
                       min="10000" max="2000000" required value="{html.escape(str(form['loan_amount']))}">
            </div>
            <button type="submit" class="btn">Predict Loan Approval</button>
        </form>
        {result_html}
    </div>
    <div class="footer">
        CBSE Class XII Artificial Intelligence Project<br>
        Techno India Group Public School | 2026-27
    </div>
</div>
</body>
</html>'''


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"Request: {args[0]}")

    def do_GET(self):
        page = build_page()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = parse_qs(body)

        form = {
            "income": data.get("income", [""])[0],
            "credit_history": data.get("credit_history", ["Good"])[0],
            "employment_status": data.get("employment_status", ["Employed"])[0],
            "loan_amount": data.get("loan_amount", [""])[0],
        }

        try:
            income = float(form["income"])
            loan_amount = float(form["loan_amount"])
            result, confidence = predict_loan(
                income,
                form["credit_history"],
                form["employment_status"],
                loan_amount
            )
            page = build_page(result=result, confidence=confidence, form=form)
        except Exception as e:
            page = build_page(error=str(e), form=form)

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))


if __name__ == "__main__":
    # Find local IP for phone
    local_ip = "127.0.0.1"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    print("=" * 55)
    print("  Loan Approval Prediction - Access System")
    print("=" * 55)
    print(f"  On this computer :  http://127.0.0.1:{PORT}")
    print(f"  On your phone    :  http://{local_ip}:{PORT}")
    print()
    print("  (Phone must be on the same Wi-Fi)")
    print("  Press Ctrl+C to stop")
    print("=" * 55)

    server = HTTPServer((HOST, PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
