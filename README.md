# PDF Annotation Extractor — Highlight & Comment Export Tool

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![PyMuPDF](https://img.shields.io/badge/PyMuPDF-fitz-red.svg)](https://pymupdf.readthedocs.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Extract highlights, underlines, and comments from PDF files and export them as clean, organized Markdown. Supports batch processing, color detection, OCR artifact cleaning, and math pattern recognition.

---

## Features

### Single File Mode
- **Annotation Extraction** — Highlights, underlines, strikeouts, sticky notes
- **Color Detection** — Maps annotation colors to human-readable names (Yellow, Red, Blue, etc.)
- **Color Badges** — HTML color swatches in the Markdown output
- **Page Organization** — Annotations grouped by page number

### Batch Mode
- **Multi-PDF Processing** — Select a folder and process all PDFs at once
- **Text Cleaning Pipeline**:
  - Fixes spaced-out OCR characters (`t r e a t m e n t` → `treatment`)
  - Removes duplicate punctuation
  - Fixes spacing before punctuation
  - Light grammar polishing (capitalization, contractions)
- **Math Detection** — Identifies LaTeX-like patterns in annotations
- **Summary Statistics** — Total annotations per file, by type and color

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.8+ |
| PDF Library | PyMuPDF (fitz) |
| GUI | Tkinter (file/folder dialogs) |
| Output | Markdown (.md) |

---

## Project Structure

```
pdf-annotation-extractor/
├── PDF_Comments.py          # Single-file annotation extractor
├── PDF_Batch_Comments.py    # Batch processor with text cleaning
├── output/                  # Generated Markdown files
└── README.md
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/pes1ug23am910/pdf-annotation-extractor.git
cd pdf-annotation-extractor

# Install dependencies
pip install PyMuPDF
```

---

## Usage

### Extract from a Single PDF

```bash
python PDF_Comments.py
# A file dialog opens — select your PDF
# Output saved to output/<filename>_annotations.md
```

### Batch Process a Folder

```bash
python PDF_Batch_Comments.py
# A folder dialog opens — select folder with PDFs
# All annotations exported to output/
```

---

## Output Example

```markdown
# 📄 Annotations for **Machine_Learning.pdf**
---

## 📖 Page 12

- 🟡 **Yellow Highlight**: The gradient descent algorithm minimizes the loss
  function by iteratively adjusting model parameters.

- 🔴 **Red Highlight**: Critical assumption — data must be i.i.d.

## 📖 Page 15

- 📝 **Sticky Note**: Review this section before the exam.
```

---

## Color Support

| Color | Hex Code | Badge |
|-------|----------|-------|
| Yellow | `#ffff00` | 🟡 |
| Orange | `#ff6100` | 🟠 |
| Red | `#ff0000` | 🔴 |
| Green | `#00ff00` | 🟢 |
| Cyan | `#00ffff` | 🔵 |
| Blue | `#0000ff` | 🔵 |
| Purple | `#9642fb` | 🟣 |
| Magenta | `#ff00ff` | 🟣 |

---

## Learning Outcomes

- **PDF Parsing** — Low-level annotation extraction with PyMuPDF
- **Text Processing** — Regex-based cleaning pipelines for OCR artifacts
- **Color Theory** — Nearest-color matching using Euclidean distance in RGB space
- **Batch Processing** — File system traversal with progress tracking
- **Markdown Generation** — Programmatic document creation

---

## License

MIT License — see [LICENSE](LICENSE) for details.
