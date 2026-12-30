
import streamlit as st
from pathlib import Path
import tempfile

from pipeline import run_pipeline


# ============================================================
# 1. DATAFRAME DISPLAY HELPER
# ============================================================

def prepare_dataframe_for_display(df):
    display_df = df.copy()

    new_columns = []
    seen = {}

    for column in display_df.columns:
        name = str(column).strip()

        if name in seen:
            seen[name] += 1
            name = f"{name}_{seen[name]}"
        else:
            seen[name] = 1

        new_columns.append(name)

    display_df.columns = new_columns

    return display_df


# ============================================================
# 2. STREAMLIT PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Intelligent Table Extraction",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Intelligent Multi-Page Table Extraction")

st.caption(
    "AI-powered PDF extraction, reconstruction and validation"
)


# ============================================================
# 3. SIDEBAR SETTINGS
# ============================================================

st.sidebar.header("Processing Settings")

use_genai = st.sidebar.checkbox(
    "Enable GenAI-assisted reconstruction",
    value=False
)

st.sidebar.info(
    "GenAI is optional. Keep it disabled for synthetic dataset testing."
)


# ============================================================
# 4. PDF UPLOAD
# ============================================================

st.header("Upload Document")

uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)


# ============================================================
# 5. PDF PROCESSING
# ============================================================

if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button("🚀 Process PDF", type="primary"):

        try:

            with tempfile.TemporaryDirectory() as temp_dir:

                pdf_path = Path(temp_dir) / uploaded_file.name

                output_path = (
                    Path(temp_dir) / "reconstructed_tables.xlsx"
                )

                pdf_path.write_bytes(
                    uploaded_file.getvalue()
                )

                with st.spinner(
                    "Extracting, reconstructing and validating tables..."
                ):

                    result = run_pipeline(
                        pdf_path=str(pdf_path),
                        output_path=str(output_path),
                        use_genai=use_genai
                    )

                # Preserve Excel bytes before temporary directory closes
                result["excel_bytes"] = output_path.read_bytes()

                # Store results for displaying after processing
                st.session_state["pipeline_result"] = result

            st.success("PDF processing completed successfully!")

        except Exception as error:

            st.error(f"Processing failed: {error}")


# ============================================================
# 6. DISPLAY PIPELINE RESULTS
# ============================================================

if "pipeline_result" in st.session_state:

    result = st.session_state["pipeline_result"]

    st.divider()

    # --------------------------------------------------------
    # PROCESSING SUMMARY
    # --------------------------------------------------------

    st.header("📊 Processing Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Native Tables",
        result["native_tables"]
    )

    col2.metric(
        "OCR Tables",
        result["ocr_tables"]
    )

    col3.metric(
        "Extracted Tables",
        result["total_extracted_tables"]
    )

    col4.metric(
        "Reconstructed Groups",
        result["total_reconstructed_groups"]
    )

    st.divider()

    # --------------------------------------------------------
    # EXTRACTED TABLES
    # --------------------------------------------------------

    st.header("📄 Extracted Tables")

    for index, table in enumerate(
        result["extracted_tables"],
        start=1
    ):

        with st.expander(
            f"Table {index} — Page {table['page_number']} "
            f"({table.get('source', 'UNKNOWN')})"
        ):

            st.dataframe(
                prepare_dataframe_for_display(table["data"]),
                use_container_width=True
            )

    st.divider()

    # --------------------------------------------------------
    # RECONSTRUCTED TABLES
    # --------------------------------------------------------

    st.header("🔗 Reconstructed Tables")

    for index, group in enumerate(
        result["reconstructed_groups"],
        start=1
    ):

        with st.expander(
            f"Reconstructed Table {index} — "
            f"Pages {group['start_page']}–{group['end_page']}"
        ):

            if group["review_required"]:

                st.warning("Human review required")

                st.write(
                    group["review_reasons"]
                )

            else:

                st.success("No human review flag")

            st.dataframe(
                prepare_dataframe_for_display(group["data"]),
                use_container_width=True
            )

    st.divider()

    # --------------------------------------------------------
    # VALIDATION RESULTS
    # --------------------------------------------------------

    st.header("✅ Validation Results")

    for validation in result["validation_results"]:

        with st.expander(
            f"Table Group {validation['table_group']} — "
            f"{validation['financial_type']}"
        ):

            structural = validation["structural_validation"]

            if structural["status"] == "PASSED":

                st.success("Structural validation passed")

            else:

                st.error("Structural validation failed")

            st.json(structural)

            if validation["financial_validation"] is not None:

                st.write("Financial Validation")

                st.json(
                    validation["financial_validation"]
                )

    st.divider()

    # --------------------------------------------------------
    # DOWNLOAD RESULTS
    # --------------------------------------------------------

    st.header("📥 Download Results")

    if result.get("excel_bytes"):

        st.download_button(
            label="Download Reconstructed Excel",
            data=result["excel_bytes"],
            file_name=(
                f"{Path(result['file_name']).stem}_reconstructed.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )
