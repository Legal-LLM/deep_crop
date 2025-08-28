import json
import logging
import time
from pathlib import Path


from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
)
from docling.document_converter import DocumentConverter, PdfFormatOption


_log = logging.getLogger(__name__)


def main():
    """
    Initializes the converter and processes a list of PDF documents.
    """
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s')

    # List of all the documents you want to process
    input_doc_paths = [
        "companies_act.pdf",
        "inland_rev.pdf",
        "labor_laws.pdf"
    ]

    # --- Configuration (Done once) ---
    # These options will be used for all documents.
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_ocr = True
    pipeline_options.do_table_structure = True
    pipeline_options.table_structure_options.do_cell_matching = True
    # Set to Spanish, change if needed
    pipeline_options.ocr_options.lang = ["es"]
    pipeline_options.accelerator_options = AcceleratorOptions(
        num_threads=4, device=AcceleratorDevice.AUTO
    )

    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    # Create the output directory if it doesn't exist
    output_dir = Path("scratch")
    output_dir.mkdir(parents=True, exist_ok=True)
    _log.info(f"Output will be saved to '{output_dir.resolve()}'")

    # --- Processing Loop ---
    # Loop through each document path and process it.
    for doc_path_str in input_doc_paths:
        input_doc_path = Path(doc_path_str)

        # Check if the file exists before processing
        if not input_doc_path.is_file():
            _log.warning(f"File not found: '{input_doc_path}'. Skipping.")
            continue

        _log.info(f"--- Starting processing for: {input_doc_path.name} ---")

        try:
            start_time = time.time()
            conv_result = doc_converter.convert(str(input_doc_path))
            end_time = time.time() - start_time

            _log.info(
                f"Document '{input_doc_path.name}' converted in {end_time:.2f} seconds.")

            # Export results
            doc_filename = conv_result.input.file.stem

            # Export Deep Search document JSON format:
            json_path = output_dir / f"{doc_filename}.json"
            with json_path.open("w", encoding="utf-8") as fp:
                fp.write(json.dumps(conv_result.document.export_to_dict()))

            # Export Text format:
            txt_path = output_dir / f"{doc_filename}.txt"
            with txt_path.open("w", encoding="utf-8") as fp:
                fp.write(conv_result.document.export_to_text())

            # Export Markdown format:
            md_path = output_dir / f"{doc_filename}.md"
            with md_path.open("w", encoding="utf-8") as fp:
                fp.write(conv_result.document.export_to_markdown())

            # Export Document Tags format:
            doctags_path = output_dir / f"{doc_filename}.doctags"
            with doctags_path.open("w", encoding="utf-8") as fp:
                fp.write(conv_result.document.export_to_document_tokens())

            _log.info(
                f"Successfully exported all formats for '{doc_filename}'.")

        except Exception as e:
            _log.error(
                f"An error occurred while processing {input_doc_path.name}: {e}")

        _log.info(f"--- Finished processing for: {input_doc_path.name} ---\n")


if __name__ == "__main__":
    main()
