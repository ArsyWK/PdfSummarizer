<h1 align="center">READ AND SUMMARIZE PDF AND WORD FILES</h1>
<div align="center">

</div>

## Project Introduction
A web application for uploading a PDF or Word document, reading its extracted text, and getting a short summary. The backend is built with FastAPI and summarizes through the `nexussum` module. The frontend is a single HTML page with no build step.


## Key Features ✨
- 📄 Reads PDF, DOCX (including tables), and DOC files up to 20 MB
- 🧠 Summarization through NexusSum (`nexussum.llm`)
- 🖱️ File picker or drag and drop, with a progress bar
- 📋 Copy the summary or full text, or download the text as `.txt`
- ⚠️ Reports skipped image-only PDF pages and truncated long documents
---

## Directory Structure 📂
```
[TODO: root-folder]/
├── main.py                  # FastAPI server: file reading, summarization, static files
├── nexussum[TODO: .py or /] # Provides the `llm` object used for summarization
├── static/
│   └── index.html           # Landing page (rename LandingPage.html to this)
├── requirements.txt         # Dependencies
└── README.md                # Project documentation
```

---
## Data Preparation & Format 📄
No dataset preparation is needed. Users upload their own files.

| Format | Reader | Notes |
|---|---|---|
| `.pdf` | PyMuPDF | No OCR, so scanned pages are not read |
| `.docx` | python-docx | Paragraphs and tables |
| `.doc` | antiword | Requires the `antiword` system program |

## Quick Start ⚡

### 1. Install dependencies
```bash
pip install fastapi uvicorn python-multipart pymupdf python-docx
# Debian/Ubuntu, for .doc files
sudo apt install antiword
```

### 2. Configure the model

### 3. Place the landing page
```bash
mkdir -p static
cp LandingPage.html static/index.html
```

### 4. Run the server
```bash
uvicorn main:app --host ips --port 8000
```
Open http://Hostips:port.

Screenshot: **[TODO: add image]**

## API 🔌

### `POST /api/read`
Multipart form upload with the field `file`.
```json
{ "filename": "report.pdf", "text": "...", "unread_pages": 0 }
```

### `POST /api/summarize`
```json
{ "text": "..." }
```
Response:
```json
{ "summary": "...", "truncated": false }
```
Only the first 96,000 characters are summarized.

| Status | Meaning |
|---|---|
| 400 | No text to summarize |
| 413 | File is over 20 MB |
| 415 | Unsupported file type |
| 422 | File could not be read |
| 502 | Summary model failed |

## Known Issues & TODO 📝

### 🔧 Current Issues
- [ ] **No OCR**: a fully scanned PDF produces no text
- [ ] **Long documents**: text after 96,000 characters is ignored
- [ ] **Hidden read errors**: file reading failures are not logged, so a missing `antiword` looks like a damaged file
- [ ] **`.doc` on Windows**: the temporary file handling is unlikely to work there

### 🚀 Planned Features
- [ ] **input changed from longtextnarrative or novel to material for academic assistant**