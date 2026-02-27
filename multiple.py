from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from docx import Document
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
import os
import uuid
import zipfile

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
PDF_FOLDER = 'generated'
ZIP_FOLDER = 'zips'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)
os.makedirs(ZIP_FOLDER, exist_ok=True)


@app.route('/upload-multiple', methods=['POST'])
def upload_multiple():

    if 'files' not in request.files:
        return jsonify({"error": "No files uploaded"}), 400

    files = request.files.getlist('files')

    pdf_list = []
    zip_id = str(uuid.uuid4())
    zip_filename = f"{zip_id}.zip"
    zip_path = os.path.join(ZIP_FOLDER, zip_filename)

    with zipfile.ZipFile(zip_path, 'w') as zipf:

        for file in files:

            if not file.filename.endswith('.docx'):
                continue

            docx_name = str(uuid.uuid4()) + ".docx"
            docx_path = os.path.join(UPLOAD_FOLDER, docx_name)
            file.save(docx_path)

            # Baca docx
            document = Document(docx_path)
            lines = [para.text for para in document.paragraphs]

            # Generate PDF
            pdf_name = str(uuid.uuid4()) + ".pdf"
            pdf_path = os.path.join(PDF_FOLDER, pdf_name)

            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            style = styles["Normal"]

            for line in lines:
                elements.append(Paragraph(line, style))
                elements.append(Spacer(1, 0.2 * inch))

            doc.build(elements)

            # Tambah ke ZIP
            zipf.write(pdf_path, arcname=file.filename.replace(".docx", ".pdf"))

            pdf_list.append({
                "original_name": file.filename,
                "pdf_url": f"http://localhost:8000/download/{pdf_name}"
            })

    return jsonify({
        "files": pdf_list,
        "zip_url": f"http://localhost:8000/download-zip/{zip_filename}"
    })


@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(PDF_FOLDER, filename, as_attachment=True)


@app.route('/download-zip/<filename>')
def download_zip(filename):
    return send_from_directory(ZIP_FOLDER, filename, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True, port=8000)
