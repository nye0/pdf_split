import fitz  # PyMuPDF
import os
from PyPDF2 import PdfReader, PdfWriter
from pathlib import Path
import re

def clean_title(title, max_len=120):
    # Collapse any whitespace/newlines to single spaces
    title = re.sub(r'\s+', ' ', title).strip()
    # Sanitize filename characters
    title = re.sub(r'[\\/*?:"<>|]', "_", title)
    # Trim to a safe length (avoid super-long filenames)
    return title[:max_len].rstrip(" ._")

def extract_headings(pdf_path, font_size_threshold=15, merge_size_tol=0.5, max_line_gap=20):
    """
    Find headings by merging consecutive big-font lines on the SAME page.
    - merge_size_tol: allow tiny size differences to count as the same heading
    - max_line_gap: max vertical pixel gap to merge lines into one heading
    """
    import fitz
    doc = fitz.open(pdf_path)
    headings = []

    for page_num, page in enumerate(doc):
        blocks = page.get_text("dict")["blocks"]

        cur_lines = []           # accumulating lines for the current heading
        cur_size = None          # representative font size of current heading
        prev_y1 = None           # previous line's top y to check proximity

        def flush_heading():
            nonlocal cur_lines, cur_size, prev_y1
            if cur_lines:
                text = " ".join(cur_lines).strip()
                if text:
                    headings.append((page_num, clean_title(text)))
            cur_lines, cur_size, prev_y1 = [], None, None

        for b in blocks:
            if "lines" not in b:
                continue
            for line in b["lines"]:
                # gather spans over threshold from this line
                spans = line.get("spans", [])
                big_span_texts = []
                big_span_sizes = []
                y_top = None

                for s in spans:
                    sz = s.get("size", 0)
                    if sz > font_size_threshold:
                        t = (s.get("text") or "").strip()
                        if t:
                            big_span_texts.append(t)
                            big_span_sizes.append(sz)
                            if y_top is None and "bbox" in s:
                                y_top = s["bbox"][1]  # (x0, y0, x1, y1)

                if not big_span_texts:
                    # Not a big line: end any active merged heading
                    flush_heading()
                    continue

                # This line qualifies as a heading line
                line_text = " ".join(big_span_texts)
                line_size = max(big_span_sizes) if big_span_sizes else font_size_threshold
                # Decide whether to MERGE with previous heading line
                if cur_lines:
                    same_size = abs(line_size - cur_size) <= merge_size_tol
                    close_vert = (prev_y1 is not None and y_top is not None and abs(y_top - prev_y1) <= max_line_gap)
                    if same_size and close_vert:
                        cur_lines.append(line_text)
                        cur_size = max(cur_size, line_size)
                        prev_y1 = y_top
                    else:
                        # different size or far apart -> new heading
                        flush_heading()
                        cur_lines = [line_text]
                        cur_size = line_size
                        prev_y1 = y_top
                else:
                    # start new heading
                    cur_lines = [line_text]
                    cur_size = line_size
                    prev_y1 = y_top

        # end of page
        flush_heading()

    # Post-pass: join obvious “Part X” + following title if we still missed any
    merged = []
    i = 0
    while i < len(headings):
        p, t = headings[i]
        # Pattern like "Part I" or "Part II"
        if re.match(r"(?i)^part\s+[ivxlcdm0-9]+\s*$", t) and i + 1 < len(headings) and headings[i+1][0] == p:
            # same page, join with next
            _, t2 = headings[i+1]
            merged.append((p, clean_title(f"{t} {t2}")))
            i += 2
        else:
            merged.append((p, t))
            i += 1

    return merged


def split_pdf(pdf_path, output_dir="splits", font_size_threshold=15):
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)

    headings = extract_headings(pdf_path, font_size_threshold)
    if not headings:
        print("No headings found. Try lowering font_size_threshold.")
        return

    
    reader = PdfReader(str(pdf_path))

    headings.append((len(reader.pages), "EOF"))

    for i in range(len(headings) - 1):
        start_page, title = headings[i]
        end_page, _ = headings[i + 1]

    # Skip if this heading yields no content (e.g., a pure Part line)
        if end_page <= start_page:
            continue

        writer = PdfWriter()
        for p in range(start_page, end_page):
            writer.add_page(reader.pages[p])

        out_path = output_dir / f"{i+1:02d}_{title}.pdf"
        with open(out_path, "wb") as f:
            writer.write(f)
        print(f"Saved: {out_path}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python split_pdf_by_headings.py input.pdf")
    else:
        split_pdf(sys.argv[1])

