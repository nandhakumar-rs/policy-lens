from pathlib import Path

from app.documents.pdf_loader import PDFLoader


loader = PDFLoader()
result = loader.extract(Path("data/synthetic/sample-policy.pdf"))

print(result.model_dump_json(indent=2))