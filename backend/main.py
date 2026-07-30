import os
import shutil
import tempfile
import zipfile
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

import converters

app = FastAPI(title="Free File Converter API")

# Allow the frontend (any origin for now - lock this down before going live)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Where uploaded/converted files live temporarily. In production, use a
# dedicated tmp folder + a scheduled cleanup job (see note at bottom).
WORK_DIR = tempfile.gettempdir()


def save_upload(upload: UploadFile) -> str:
    """Save an uploaded file to a unique temp path and return that path."""
    ext = os.path.splitext(upload.filename)[1]
    temp_path = os.path.join(WORK_DIR, f"{uuid.uuid4().hex}{ext}")
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(upload.file, f)
    return temp_path


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Converter API is running"}


@app.post("/convert/image-to-text")
async def convert_image_to_text(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "Please upload an image file (jpg, png, etc.)")

    input_path = save_upload(file)
    try:
        text = converters.image_to_text(input_path)
        return JSONResponse({"text": text})
    except Exception as e:
        raise HTTPException(500, f"OCR failed: {e}")
    finally:
        os.remove(input_path)  # always clean up the upload


@app.post("/convert/pdf-to-word")
async def convert_pdf_to_word(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(400, "Please upload a PDF file")

    input_path = save_upload(file)
    output_path = input_path.replace(".pdf", ".docx")
    try:
        converters.pdf_to_word(input_path, output_path)
        return FileResponse(
            output_path,
            filename="converted.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            background=None,  # see note below re: cleanup
        )
    except Exception as e:
        raise HTTPException(500, f"Conversion failed: {e}")
    finally:
        os.remove(input_path)
        # Note: output_path is cleaned up by a background task in production;
        # for local testing we leave it so FileResponse can still read it.


@app.post("/convert/image-to-pdf")
async def convert_image_to_pdf(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "Please upload an image file")

    input_path = save_upload(file)
    output_path = input_path + ".pdf"
    try:
        converters.image_to_pdf(input_path, output_path)
        return FileResponse(output_path, filename="converted.pdf", media_type="application/pdf")
    except Exception as e:
        raise HTTPException(500, f"Conversion failed: {e}")
    finally:
        os.remove(input_path)


@app.post("/convert/pdf-to-images")
async def convert_pdf_to_images(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(400, "Please upload a PDF file")

    input_path = save_upload(file)
    out_dir = tempfile.mkdtemp()
    try:
        image_paths = converters.pdf_to_images(input_path, out_dir)
        zip_path = os.path.join(out_dir, "pages.zip")
        with zipfile.ZipFile(zip_path, "w") as zf:
            for p in image_paths:
                zf.write(p, os.path.basename(p))
        return FileResponse(zip_path, filename="pages.zip", media_type="application/zip")
    except Exception as e:
        raise HTTPException(500, f"Conversion failed: {e}")
    finally:
        os.remove(input_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
