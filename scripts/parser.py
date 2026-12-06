import os
import json
import re
import pdfplumber
import pandas as pd

from bs4 import BeautifulSoup
from docx import Document

# =====================================
# Dossiers
# =====================================

DOCUMENT_FOLDER = "documents"
OUTPUT_FOLDER = "output/json"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# =====================================
# Nettoyage du texte
# =====================================

def clean_text(text):
    if not text:
        return ""

    text = re.sub(r"\s+", " ", text)
    return text.strip()

# =====================================
# HTML
# =====================================

def parse_html(path):

    with open(
        path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        soup = BeautifulSoup(
            f,
            "html.parser"
        )

    return clean_text(
        soup.get_text(separator=" ")
    )

# =====================================
# PDF
# =====================================

def parse_pdf(path):

    documents = []

    with pdfplumber.open(path) as pdf:

        for page_num, page in enumerate(
            pdf.pages,
            start=1
        ):

            page_text = page.extract_text()

            if page_text:

                documents.append(
                    {
                        "source": os.path.basename(path),
                        "page": page_num,
                        "text": clean_text(page_text)
                    }
                )

    return documents

# =====================================
# DOCX
# =====================================

def parse_docx(path):

    doc = Document(path)

    text = "\n".join(
        p.text
        for p in doc.paragraphs
    )

    return clean_text(text)

# =====================================
# CSV
# =====================================

def parse_csv(path):

    df = pd.read_csv(path)

    return clean_text(
        df.to_string(index=False)
    )

# =====================================
# XLSX
# =====================================

def parse_xlsx(path):

    df = pd.read_excel(path)

    return clean_text(
        df.to_string(index=False)
    )

# =====================================
# TXT
# =====================================

def parse_txt(path):

    with open(
        path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        return clean_text(
            f.read()
        )

# =====================================
# TSV
# =====================================

def parse_tsv(path):

    df = pd.read_csv(
        path,
        sep="\t"
    )

    return clean_text(
        df.to_string(index=False)
    )

# =====================================
# Sauvegarde JSON
# =====================================

def save_json(data, source):

    base_name = os.path.splitext(source)[0]

    output_file = os.path.join(
        OUTPUT_FOLDER,
        base_name + ".json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )

# =====================================
# Main
# =====================================

for file in os.listdir(DOCUMENT_FOLDER):

    path = os.path.join(
        DOCUMENT_FOLDER,
        file
    )

    if os.path.isdir(path):
        continue

    try:

        ext = file.lower()

        # ===== PDF =====

        if ext.endswith(".pdf"):

            data = parse_pdf(path)

        # ===== HTML =====

        elif ext.endswith(".html"):

            text = parse_html(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        # ===== DOCX =====

        elif ext.endswith(".docx"):

            text = parse_docx(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        # ===== XLSX =====

        elif ext.endswith(".xlsx"):

            text = parse_xlsx(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        # ===== CSV =====

        elif ext.endswith(".csv"):

            text = parse_csv(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        # ===== TXT =====

        elif ext.endswith(".txt"):

            text = parse_txt(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        # ===== TSV =====

        elif ext.endswith(".tsv"):

            text = parse_tsv(path)

            data = [
                {
                    "source": file,
                    "page": 1,
                    "text": text
                }
            ]

        else:

            print(f"Ignoré : {file}")
            continue

        save_json(
            data,
            file
        )

        print(f"OK : {file}")

    except Exception as e:

        print(f"ERREUR : {file} -> {e}")
