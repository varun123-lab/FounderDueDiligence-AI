import re

import fitz

from app.models import DeckSection


class PDFExtractor:
    """Extracts clean text and simple sections from uploaded pitch decks."""

    def extract(self, content: bytes) -> tuple[str, int, list[DeckSection]]:
        try:
            document = fitz.open(stream=content, filetype="pdf")
        except Exception as exc:
            raise ValueError("Could not read PDF. Make sure the file is a valid PDF.") from exc

        page_texts: list[str] = []
        for page_index, page in enumerate(document, start=1):
            text = page.get_text("text")
            cleaned = self._clean_text(text)
            if cleaned:
                page_texts.append(f"Page {page_index}\n{cleaned}")

        raw_text = "\n\n".join(page_texts).strip()
        if not raw_text:
            raise ValueError("No readable text found in PDF. Scanned image-only PDFs are not supported in this MVP.")

        sections = self._sections_from_pages(page_texts)
        return raw_text, document.page_count, sections

    def _clean_text(self, text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        lines = [line.strip() for line in text.splitlines()]
        return "\n".join(line for line in lines if line).strip()

    def _sections_from_pages(self, page_texts: list[str]) -> list[DeckSection]:
        sections: list[DeckSection] = []
        for page in page_texts:
            lines = [line.strip() for line in page.splitlines() if line.strip()]
            if not lines:
                continue

            page_title = lines[0]
            possible_heading = next((line for line in lines[1:4] if 4 <= len(line) <= 80), None)
            title = possible_heading or page_title
            content = "\n".join(lines[1:])
            sections.append(DeckSection(title=title[:100], content=content[:3000]))
        return sections
