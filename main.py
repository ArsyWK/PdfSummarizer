import base64, io, os, subprocess, tempfile
from fastapi.responses import FileResponse
import pymupdf
from docx import Document
from nexussum import llm
from fastapi import FastAPI, File, HTTPException, UploadFile
import logging
log = logging.getLogger("uvicorn.error")

MAX_BYTES = 20 * 1024 * 1024
app = FastAPI()


def read_pdf(data):
    pages, skipped = [], 0
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        for page in pdf:
            text = page.get_text().strip()
            if not text and page.get_images():
                text = ""
                skipped += not text
            pages.append(text)
    return "\n\n".join(pages), skipped


def read_docx(data):
    lines = []
    for block in Document(io.BytesIO(data)).iter_inner_content():
        if hasattr(block, "rows"):  # table
            lines += ["\t".join(c.text for c in row.cells) for row in block.rows]
        else:
            lines.append(block.text)
    return "\n".join(lines)


def read_doc(data):
    with tempfile.NamedTemporaryFile(suffix=".doc") as f:
        f.write(data)
        f.flush()
        return subprocess.run(["antiword", f.name], capture_output=True,
                              text=True, check=True, timeout=60).stdout


CHUNK = 12000   # characters per request
MAX_CHUNKS = 8  # about 96k characters; the rest is skipped

@app.post("/api/summarize")
def summarize(body: dict):
    text = str(body.get("text", "")).strip()
    if not text:
        raise HTTPException(400, "There is no text to summarize.")
    limit = CHUNK * MAX_CHUNKS
    try:
        out = llm.invoke({"raw_text": text[:limit]})   # string, not list. Check what your llm expects
        summary = out["iterative_compression"]
    except Exception:
        log.exception("summarize failed")
        raise HTTPException(502, "The summary model failed. Check the server logs.")
    return {"summary": summary, "truncated": len(text) > limit}


@app.post("/api/read")
def read(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is over 20 MB. Choose a smaller one.")
    ext = os.path.splitext(file.filename or "")[1].lower()
    skipped = 0
    try:
        if ext == ".pdf":
            text, skipped = read_pdf(data)
        elif ext == ".docx":
            text = read_docx(data)
        elif ext == ".doc":
            text = read_doc(data)
        else:
            raise HTTPException(415, "Choose a PDF, DOC or DOCX file.")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Could not read this file. It may be damaged or password protected.")
    return {"filename": file.filename, "text": text.strip(), "unread_pages": skipped}


@app.get("/")
def home():
    return FileResponse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "LandingPage.html"))
