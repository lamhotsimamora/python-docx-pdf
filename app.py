from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from docx import Document
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
import os
import uuid

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
PDF_FOLDER = 'generated'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']

    if not file.filename.endswith('.docx'):
        return jsonify({"error": "Only .docx allowed"}), 400

    docx_filename = str(uuid.uuid4()) + ".docx"
    docx_path = os.path.join(UPLOAD_FOLDER, docx_filename)
    file.save(docx_path)

    # Baca DOCX
    document = Document(docx_path)
    full_text = [para.text for para in document.paragraphs]
    text_content = "\n".join(full_text)

    # Generate PDF
    pdf_filename = str(uuid.uuid4()) + ".pdf"
    pdf_path = os.path.join(PDF_FOLDER, pdf_filename)

    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    style = styles["Normal"]

    for line in full_text:
        elements.append(Paragraph(line, style))
        elements.append(Spacer(1, 0.2 * inch))

    doc.build(elements)

    return jsonify({
        "filename": file.filename,
        "content": text_content,
        "pdf_url": f"http://localhost:8000/download/{pdf_filename}"
    })


@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(PDF_FOLDER, filename, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True, port=8000)
