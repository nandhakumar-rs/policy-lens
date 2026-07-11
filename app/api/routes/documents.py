from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.documents.pdf_loader import PDFLoader
from app.schemas.documents import PDFExtractionResponse

router = APIRouter(prefix="/documents", tags=["Documents"])

pdf_loader = PDFLoader()


@router.post("/extract", response_model=PDFExtractionResponse)
async def extract_pdf(
    file: UploadFile = File(...),
) -> PDFExtractionResponse:
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    try:
        file_content = await file.read()

        with NamedTemporaryFile(suffix=".pdf", delete=False) as temp_file:
            temp_file.write(file_content)
            temp_path = Path(temp_file.name)

        result = pdf_loader.extract(temp_path)
        result.filename = file.filename or "uploaded.pdf"

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"PDF extraction failed: {exc}",
        )

    finally:
        if "temp_path" in locals() and temp_path.exists():
            temp_path.unlink()