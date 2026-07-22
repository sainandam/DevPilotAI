from datetime import datetime
from pathlib import Path

from config import REPORTS_DIR
from planner.schema import WorkflowReport


def save_html_report(report: WorkflowReport, path: Path | None = None) -> Path:
    if path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = REPORTS_DIR / "html" / f"report_{timestamp}.html"

    verified_rows = "".join(
        f"""
        <tr>
            <td style="padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.05); font-weight: 500;">{v.check_name}</td>
            <td style="padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.05); color: {'#2ecc71' if v.passed else '#e74c3c'}; font-weight: 600;">{v.message}</td>
            <td style="padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.05); font-family: monospace; font-size: 13px; color: #a5b1c2;">{v.actual[:100]}</td>
        </tr>
        """
        for v in report.verified
    )

    status_color = "#2ecc71" if report.status == "Success" else ("#f1c40f" if report.status == "Partial" else "#e74c3c")

    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>DevPilot AI - Execution Report</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Outfit', sans-serif;
            background-color: #0b0f19;
            color: #dfe6e9;
            margin: 0;
            padding: 40px 20px;
            display: flex;
            justify-content: center;
        }}
        .container {{
            max-width: 800px;
            width: 100%;
            background: rgba(17, 25, 40, 0.75);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }}
        h1 {{
            font-size: 28px;
            font-weight: 700;
            margin-top: 0;
            background: linear-gradient(135deg, #0984e3 0%, #00cec9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            padding-bottom: 15px;
        }}
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin: 20px 0;
        }}
        .meta-box {{
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 15px;
            text-align: center;
        }}
        .meta-label {{
            font-size: 11px;
            color: #636e72;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }}
        .meta-value {{
            font-size: 20px;
            font-weight: 700;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin-top: 15px;
            background: rgba(255, 255, 255, 0.01);
            border-radius: 8px;
            overflow: hidden;
        }}
        th {{
            background-color: rgba(9, 132, 227, 0.1);
            color: #0984e3;
            text-align: left;
            padding: 12px;
            font-weight: 600;
            border-bottom: 2px solid rgba(9, 132, 227, 0.2);
        }}
        ul {{
            padding-left: 20px;
            color: #b2bec3;
        }}
        li {{
            margin-bottom: 6px;
        }}
        .footer {{
            margin-top: 40px;
            text-align: center;
            font-size: 12px;
            color: #636e72;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            padding-top: 15px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 DevPilot AI &mdash; Execution Report</h1>
        <div style="margin: 20px 0; font-size: 15px;">
            <p><strong>Goal Request:</strong> <span style="color: #ffffff;">{report.request}</span></p>
            <p><strong>Outcome Summary:</strong> {report.summary}</p>
        </div>

        <div class="meta-grid">
            <div class="meta-box">
                <div class="meta-label">Status</div>
                <div class="meta-value" style="color: {status_color};">{report.status}</div>
            </div>
            <div class="meta-box">
                <div class="meta-label">Duration</div>
                <div class="meta-value" style="color: #00cec9;">{report.duration}</div>
            </div>
            <div class="meta-box">
                <div class="meta-label">Commands Run</div>
                <div class="meta-value" style="color: #0984e3;">{report.commands_executed}</div>
            </div>
        </div>

        {"<div style='background: rgba(46, 204, 113, 0.1); border: 1px solid rgba(46, 204, 113, 0.2); color: #2ecc71; padding: 12px; border-radius: 8px; margin-bottom: 20px; font-size: 14px;'><strong>Notice:</strong> Automatic recovery was invoked successfully to bypass step errors.</div>" if report.recovered else ""}

        <h3 style="color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 8px; margin-top: 30px;">Installed Software Components</h3>
        <ul>
            {''.join(f'<li>{i}</li>' for i in report.installed)}
        </ul>

        {f'''
        <h3 style="color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 8px; margin-top: 30px;">Verification Checks</h3>
        <table>
            <thead>
                <tr>
                    <th style="width: 40%;">Check</th>
                    <th style="width: 20%;">Result</th>
                    <th style="width: 40%;">Output snippet</th>
                </tr>
            </thead>
            <tbody>
                {verified_rows}
            </tbody>
        </table>
        ''' if report.verified else ""}

        <div class="footer">
            Generated autonomously by DevPilot AI &bull; {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        </div>
    </div>
</body>
</html>"""

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return path
