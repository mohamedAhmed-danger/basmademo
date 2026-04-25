import os
import json
from flask import Flask, request, jsonify, render_template, send_file
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import io
import datetime

load_dotenv()

from database.seed import seed_db
from agent.graph import run_agent

app = Flask(__name__)

# ── seed on startup ────────────────────────────────────────────────────────────
seed_db()

# ── routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data     = request.get_json()
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "Empty question"}), 400

    try:
        result = run_agent(question)
        return jsonify({
            "question":     result["question"],
            "sql_query":    result["sql_query"],
            "db_results":   result["db_results"],
            "final_answer": result["final_answer"],
            "db_error":     result["db_error"],
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/export-pdf", methods=["POST"])
def export_pdf():
    data = request.get_json()
    question     = data.get("question", "")
    sql_query    = data.get("sql_query", "")
    final_answer = data.get("final_answer", "")
    db_results   = data.get("db_results", [])

    buffer = io.BytesIO()
    doc    = SimpleDocTemplate(buffer, pagesize=letter,
                               leftMargin=0.8*inch, rightMargin=0.8*inch,
                               topMargin=0.8*inch, bottomMargin=0.8*inch)
    styles = getSampleStyleSheet()
    story  = []

    # header style
    title_style = ParagraphStyle("Title", parent=styles["Title"],
                                 fontSize=20, textColor=colors.HexColor("#C2185B"),
                                 spaceAfter=4)
    sub_style   = ParagraphStyle("Sub", parent=styles["Normal"],
                                 fontSize=9, textColor=colors.grey)
    h2_style    = ParagraphStyle("H2", parent=styles["Heading2"],
                                 fontSize=13, textColor=colors.HexColor("#880E4F"),
                                 spaceBefore=14, spaceAfter=4)
    body_style  = ParagraphStyle("Body", parent=styles["Normal"],
                                 fontSize=10, leading=16)
    code_style  = ParagraphStyle("Code", parent=styles["Code"],
                                 fontSize=8, backColor=colors.HexColor("#FFF8F9"),
                                 borderColor=colors.HexColor("#FFCDD2"),
                                 borderWidth=1, borderPadding=6,
                                 fontName="Courier", leading=13)

    # title block
    story.append(Paragraph("Glamora Cosmetics — Chat Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}", sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#F48FB1"), spaceAfter=10))

    # question
    story.append(Paragraph("Question", h2_style))
    story.append(Paragraph(question, body_style))

    # sql query
    if sql_query:
        story.append(Paragraph("SQL Query", h2_style))
        story.append(Paragraph(sql_query.replace("\n","<br/>"), code_style))

    # answer
    story.append(Paragraph("Analysis &amp; Insights", h2_style))
    for line in final_answer.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
        else:
            story.append(Paragraph(line, body_style))

    # data table (max 30 rows)
    if db_results:
        story.append(Paragraph("Data Results", h2_style))
        headers = list(db_results[0].keys())
        rows    = [headers] + [[str(r.get(h,"")) for h in headers] for r in db_results[:30]]

        tbl = Table(rows, repeatRows=1, hAlign="LEFT")
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,0),  colors.HexColor("#C2185B")),
            ("TEXTCOLOR",     (0,0), (-1,0),  colors.white),
            ("FONTNAME",      (0,0), (-1,0),  "Helvetica-Bold"),
            ("FONTSIZE",      (0,0), (-1,-1),  8),
            ("ROWBACKGROUNDS",(0,1), (-1,-1),  [colors.white, colors.HexColor("#FCE4EC")]),
            ("GRID",          (0,0), (-1,-1), 0.4, colors.HexColor("#F48FB1")),
            ("PADDING",       (0,0), (-1,-1),  4),
        ]))
        story.append(tbl)

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(Paragraph("Glamora Cosmetics — Confidential", sub_style))

    doc.build(story)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True,
                     download_name=f"glamora_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                     mimetype="application/pdf")


if __name__ == "__main__":
 app.run(debug=True, host="0.0.0.0", port=7000)