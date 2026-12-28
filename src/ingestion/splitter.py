"""
Document-aware PDF page splitter.
Merges continuation pages (e.g. 'Page 2/2') into their parent invoice while
keeping separate invoices (and true duplicates marked '1/1') distinct.
"""

import re
from dataclasses import dataclass
from pathlib import Path
import fitz  # PyMuPDF

PAGE_OF_TOTAL_RE = re.compile(r"\bPage\s+(\d+)\s*/\s*(\d+)\b", re.IGNORECASE)


@dataclass
class LogicalDocument:
    doc_index: int
    source_file: str
    pages: list[int]
    raw_text: str


def split_pdf_to_documents(pdf_path: Path) -> list[LogicalDocument]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(str(pdf_path))
    logical_docs: list[LogicalDocument] = []

    for idx, page in enumerate(doc, start=1):
        text = page.get_text()
        match = PAGE_OF_TOTAL_RE.search(text)
        is_continuation = bool(match and int(match.group(1)) > 1)

        if is_continuation and logical_docs:
            logical_docs[-1].pages.append(idx)
            logical_docs[-1].raw_text += f"\n--- Page {idx} ---\n{text}"
        else:
            logical_docs.append(
                LogicalDocument(
                    doc_index=len(logical_docs) + 1,
                    source_file=pdf_path.name,
                    pages=[idx],
                    raw_text=f"--- Page {idx} ---\n{text}",
                )
            )

    doc.close()
    return logical_docs