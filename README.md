# 📚 PDF Split Toolkit

This repository provides a complete toolkit to:

1. 🔍 **Automatically split a large PDF into chapters** based on font size headings.
2. 📝 **Assign split chapters** to individuals using an Excel file (`chapters_assignment_v2.xlsx`).
3. 📂 **Group chapters by assignee** into folders.
4. 📦 **Zip each group folder** for distribution or archival.

## 🗂️ Project Structure

```
pdf-split/
├── split_pdf.py                 # Split PDF into chapter files using font size + layout
├── list_file_name.py           # List all split PDF files into file_list.txt
├── chapters_assignment_v2.xlsx # Assignment table: who is responsible for which chapter
├── group_chapters.py           # Organize PDFs by name and zip folders
```

---

## 📌 1. Split PDF by Headings

**`split_pdf.py`** will:
- Identify headings based on large font sizes and layout proximity
- Merge multi-line titles like `"Part I\nIntroduction"`
- Output one PDF per chapter into the `splits/` folder

```bash
python split_pdf.py path/to/full_book.pdf
```

👉 Output saved in `./splits/`

---

## 📌 2. List Split Files

Run **`list_file_name.py`** to generate `file_list.txt` for mapping in Excel.

```bash
python list_file_name.py
```

Ensure the `folder_path` variable is set to your splits directory:
```python
folder_path = '/Users/ningrongye/splits'
```

---

## 📌 3. Assign Chapters (Excel)

Use `chapters_assignment_v2.xlsx` to record who is responsible for each chapter.

**Excel columns required:**
- `name`: Translator or assignee name
- `chapter name chinese`: 中文章节名
- `chapter name`: English title (used for fuzzy matching to filenames)
- `file_path`: Full path to each chapter PDF

---

## 📌 4. Group & Zip by Person

Use **`group_chapters.py`** to create folders by `name` and zip each group.

```bash
python group_chapters.py \
  --xlsx chapters_assignment_v2.xlsx \
  --out-dir grouped_chapters
```

### Optional flags:
- `--move`: Move files instead of copying
- `--overwrite`: Overwrite existing files if needed
- `--zip-only`: Only zip folders, skip file copying
- `--dry-run`: Print actions without making changes

After running, you’ll get:
```
grouped_chapters/
├── Wang Xiaoping/
│   └── 23_Non-dominant, Non-lesional Orbitofrontal-Plus Epilepsy.pdf
├── Wang Xiaoping.zip
...
```

---

## 👤 Translator Credits

The individuals listed in `chapters_assignment_v2.xlsx` are considered the **translators** of their respective chapters.

---

## 💡 Requirements

- Python 3.7+
- Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 📖 License

MIT License. See `LICENSE` file (if added).

---

## 🙋‍♀️ Questions?

Open an issue or contact the repository maintainer.
