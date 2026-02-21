from fastapi import FastAPI, UploadFile, File
from fastapi import APIRouter
import pymupdf

from app.routers import openai

router = APIRouter(
    prefix="/api/v1/file",
    tags=["file"],
    responses={
        404: {"description": "File not found"},
        422: {"description": "Validation error"},
        401: {"description": "Unauthorized - invalid token"}
    }
)

# POST upload file and process
@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    # You can now access file.filename, file.content_type, etc.
    contents = await file.read() 
    # print({
    #     "filename": file.filename,
    #     "size": len(contents),
    #     "message": "File received successfully"
    # })

    doc = pymupdf.open(stream=contents, filetype="pdf") # open a document
    full_text = ""

    for page in doc:
        full_text += page.get_text()
    doc.close()

    result = await openai.send_pdf(full_text)
    return result
    
    return {
        "filename": file.filename,
        "size": len(contents),
        "message": "File received successfully",
        "fulltext": full_text
    }