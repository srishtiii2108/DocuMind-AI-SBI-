
import pandas as pd
from pathlib import Path
import tempfile
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse

from app.pipeline import run_pipeline

from document.document_builder import build_document
from export.document_json_exporter import export_document_to_json
from export.markdown_renderer import render_document_markdown


# ============================================================
# 1. DATAFRAME SERIALIZATION
# ============================================================

def dataframe_to_json(df: pd.DataFrame) -> dict:
    safe_df = df.astype(object).where(pd.notna(df), None)

    return {
        "columns": [str(column) for column in safe_df.columns],
        "rows": safe_df.to_dict(orient="records")
    }


# ============================================================
# 2. EXTRACTED TABLE SERIALIZATION
# ============================================================

def serialize_extracted_tables(tables: list) -> list:
    serialized = []

    for index, table in enumerate(tables, start=1):
        serialized.append({
            "table_id": index,
            "page_number": table.get("page_number"),
            "table_number": table.get("table_number"),
            "source": table.get("source", "UNKNOWN"),
            "data": dataframe_to_json(table["data"])
        })

    return serialized


# ============================================================
# 3. RECONSTRUCTED TABLE SERIALIZATION
# ============================================================

def serialize_reconstructed_groups(groups: list) -> list:
    serialized = []

    for index, group in enumerate(groups, start=1):
        serialized.append({
            "group_id": index,
            "start_page": group.get("start_page"),
            "end_page": group.get("end_page"),
            "source_tables": group.get("source_tables", []),
            "continuation_scores": group.get("continuation_scores", []),
            "genai_decisions": group.get("genai_decisions", []),
            "review_required": group.get("review_required", False),
            "review_reasons": group.get("review_reasons", []),
            "data": dataframe_to_json(group["data"])
        })

    return serialized


# ============================================================
# 4. VALIDATION SERIALIZATION
# ============================================================

def serialize_validation_results(results: list) -> list:
    serialized = []

    for result in results:
        serialized.append({
            "table_group": result.get("table_group"),
            "financial_type": result.get("financial_type"),
            "structural_validation": result.get(
                "structural_validation"
            ),
            "financial_validation": result.get(
                "financial_validation"
            )
        })

    return serialized


# ============================================================
# 5. FASTAPI APPLICATION AND EXPORT DIRECTORY
# ============================================================

API_EXPORT_DIR = Path("outputs/api_exports")
API_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="DocuMind AI API",
    description="Intelligent Multi-Page Table Extraction and Reconstruction",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to DocuMind AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# ============================================================
# 6. PDF PROCESSING ENDPOINT
# ============================================================

@app.post("/process-pdf")
async def process_pdf(
    file: UploadFile = File(...),
    use_genai: bool = Form(False)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir)
            pdf_path = temp_path / Path(file.filename).name

            job_id = uuid4().hex

            excel_path = API_EXPORT_DIR / f"{job_id}.xlsx"
            json_path = API_EXPORT_DIR / f"{job_id}.json"
            markdown_path = API_EXPORT_DIR / f"{job_id}.md"

            content = await file.read()

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded PDF is empty."
                )

            pdf_path.write_bytes(content)

            # Execute existing Python pipeline
            result = run_pipeline(
                pdf_path=str(pdf_path),
                output_path=str(excel_path),
                use_genai=use_genai
            )

            if not excel_path.exists():
                raise RuntimeError("Excel output was not generated.")

            # Build structured document JSON
            document = build_document(
                result,
                result["reconstructed_groups"]
            )

            # Export JSON
            export_document_to_json(
                document,
                str(json_path)
            )

            # Generate and save Markdown
            markdown_content = render_document_markdown(document)

            markdown_path.write_text(
                markdown_content,
                encoding="utf-8"
            )

            if not json_path.exists() or not markdown_path.exists():
                raise RuntimeError(
                    "JSON or Markdown export was not generated."
                )

            # Return processing results and all download URLs
            return {
                "message": "PDF processed successfully",
                "job_id": job_id,
                "file_name": result["file_name"],

                "native_tables": result["native_tables"],
                "ocr_tables": result["ocr_tables"],

                "total_extracted_tables": (
                    result["total_extracted_tables"]
                ),

                "total_reconstructed_groups": (
                    result["total_reconstructed_groups"]
                ),

                "genai_enabled": result["genai_enabled"],

                "downloads": {
                    "excel": f"/download/{job_id}",
                    "json": f"/download-json/{job_id}",
                    "markdown": f"/download-markdown/{job_id}"
                },

                "extracted_tables": serialize_extracted_tables(
                    result["extracted_tables"]
                ),

                "reconstructed_groups": (
                    serialize_reconstructed_groups(
                        result["reconstructed_groups"]
                    )
                ),

                "validation_results": (
                    serialize_validation_results(
                        result["validation_results"]
                    )
                )
            }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(error)}"
        )


# ============================================================
# 7. EXCEL DOWNLOAD
# ============================================================

@app.get("/download/{job_id}")
def download_excel(job_id: str):

    if not job_id.isalnum():
        raise HTTPException(
            status_code=400,
            detail="Invalid download ID."
        )

    file_path = API_EXPORT_DIR / f"{job_id}.xlsx"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Excel file not found."
        )

    return FileResponse(
        path=file_path,
        filename="reconstructed_tables.xlsx",
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )


# ============================================================
# 8. JSON DOWNLOAD
# ============================================================

@app.get("/download-json/{job_id}")
def download_json(job_id: str):

    if not job_id.isalnum():
        raise HTTPException(
            status_code=400,
            detail="Invalid download ID."
        )

    file_path = API_EXPORT_DIR / f"{job_id}.json"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="JSON file not found."
        )

    return FileResponse(
        path=file_path,
        filename="document.json",
        media_type="application/json"
    )


# ============================================================
# 9. MARKDOWN DOWNLOAD
# ============================================================

@app.get("/download-markdown/{job_id}")
def download_markdown(job_id: str):

    if not job_id.isalnum():
        raise HTTPException(
            status_code=400,
            detail="Invalid download ID."
        )

    file_path = API_EXPORT_DIR / f"{job_id}.md"

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Markdown file not found."
        )

    return FileResponse(
        path=file_path,
        filename="document.md",
        media_type="text/markdown"
    )
