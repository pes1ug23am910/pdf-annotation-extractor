import fitz
import os
import sys
import re
from tkinter import Tk, filedialog, simpledialog
from math import sqrt

# ==========================
# CONFIG VARIABLES
# ==========================

COLOR_MAP = {
    "#ffff00": "Yellow",
    "#ff6100": "Orange",
    "#ff0000": "Red",
    "#00ff00": "Green",
    "#00ffff": "Cyan",
    "#0000ff": "Blue",
    "#9642fb": "Purple",
    "#ff00ff": "Magenta",
}

MATH_PATTERNS = [
    r"\\rightarrow", r"\\leftarrow", r"\\leftrightarrow",
    r"\\sum", r"\\frac", r"[A-Za-z]_[0-9A-Za-z]",
    r"[A-Za-z]\^[0-9A-Za-z]"
]


# ==========================
# TEXT PROCESSING UTILITIES
# ==========================

def clean_text(text):
    """Fix spacing, duplicated lines, broken PDF extraction artifacts."""
    if not text:
        return text

    text = text.replace("\n", " ").replace("\t", " ")

    # Fix spaced-out characters like: "t r e a t m e n t"
    text = re.sub(r"(?<!\S)([A-Za-z])(?:\s[A-Za-z]){2,}(?!\S)",
                  lambda m: m.group(0).replace(" ", ""), text)

    # Collapse repeated punctuation
    text = re.sub(r"([.,!?])\1+", r"\1", text)

    # Fix spacing before punctuation
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)

    # Remove multiple spaces
    text = re.sub(r"\s{2,}", " ", text)

    return text.strip()


def polish_text(text):
    """Improve grammar lightly while preserving meaning."""
    if not text:
        return text

    text = clean_text(text)

    # Capitalize first letter
    if text[0].islower():
        text = text[0].upper() + text[1:]

    # Add ending punctuation if missing
    if text[-1].isalnum():
        text += "."

    # Light grammar smoothing
    subs = {
        "doesnt": "doesn't",
        "cant": "can't",
        "wont": "won't",
        " isnt ": " isn't ",
        " dont ": " don't ",
    }

    for a, b in subs.items():
        text = text.replace(a, b)

    return text


def rewrite_text(text):
    """Create simplified readability-based explanation."""
    text = polish_text(text)

    replacements = {
        "therefore": "so",
        "however": "but",
        "consequently": "as a result",
        "in other words": "simply put",
    }

    for a, b in replacements.items():
        text = text.replace(a, b)

    return text


# ==========================
# FORMATTING (LaTeX + Markdown)
# ==========================

def format_math(text):
    """Convert raw text to structured math formatting."""
    if not text:
        return text

    if any(tag in text for tag in ["\\begin{", "$$", "\\[", "\\("]):
        return text

    # Arrow detection
    replacements = {
        "->": r"\rightarrow ",
        "<-": r"\leftarrow ",
        "<->": r"\leftrightarrow ",
        "-->": r"\Rightarrow ",
        "<--": r"\Leftarrow ",
        "<-->": r"\Leftrightarrow "
    }
    for a, b in replacements.items():
        text = text.replace(a, b)

    text = re.sub(r"([A-Za-z])([0-9])", r"\1_\2", text)

    if any(k in text for k in MATH_PATTERNS):
        if len(text.split()) > 30:
            return text
        if len(text) < 40:
            return f"${text}$"
        return f"$$\n{text}\n$$"

    return text


def rgb_to_hex(rgb):
    if not rgb:
        return None
    return "#{:02x}{:02x}{:02x}".format(
        int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)
    )


def color_badge(hex_color):
    if not hex_color:
        return ""
    return f"<span style='background-color:{hex_color}; width:14px; height:14px; display:inline-block; border-radius:3px;'></span>"


# ==========================
# USER MODE SELECTION
# ==========================

def ask_mode():
    Tk().withdraw()
    return simpledialog.askinteger(
        "Mode Selection",
        "Choose extraction mode:\n\n"
        "1️⃣  Extract from entire folder (recursive)\n"
        "2️⃣  Select specific PDF files\n\n"
        "Enter 1 or 2:"
    )


def ask_output_detail():
    Tk().withdraw()
    return simpledialog.askinteger(
        "Output Style",
        "Choose output formatting style:\n\n"
        "1️⃣  Raw text only\n"
        "2️⃣  Raw + Grammar Polish\n"
        "3️⃣  Raw + Polish + Readability Rewrite\n\n"
        "Enter 1, 2, or 3:"
    )


def pick_folder():
    Tk().withdraw()
    return filedialog.askdirectory(title="Select Folder Containing PDFs")


def pick_files():
    Tk().withdraw()
    return filedialog.askopenfilenames(title="Select PDF Files", filetypes=[("PDF Files", "*.pdf")])


# ==========================
# MAIN PROCESSING FUNCTION
# ==========================

def process_pdf(pdf_path, output_folder, detail_level):
    doc = fitz.open(pdf_path)
    pdf_name = os.path.basename(pdf_path).replace(".pdf", "")
    md = [f"# 📄 Annotations for **{pdf_name}**", "---\n"]

    for page_num, page in enumerate(doc, start=1):
        annots = list(page.annots() or [])
        if not annots:
            continue

        md.append(f"\n## 📍 Page {page_num}\n")

        highlight_section, note_section = [], []

        for annot in annots:
            annot_type = annot.type[1]
            comment = clean_text(annot.info.get("content", "") or "")

            if annot_type in ("Highlight", "Underline", "StrikeOut"):
                extracted = []
                for i in range(0, len(annot.vertices), 4):
                    rect = fitz.Quad(annot.vertices[i:i+4]).rect
                    extracted.append(page.get_text("text", clip=rect))

                raw = clean_text(" ".join(extracted))
                processed = format_math(raw)

                hex_color = rgb_to_hex(annot.colors.get("stroke"))
                badge = color_badge(hex_color)

                entry = f"> [!highlight] 🟧 {badge}\n> {processed}\n"

                if detail_level >= 2:
                    entry += f"\n> [!polish]\n> {polish_text(processed)}\n"

                if detail_level == 3:
                    entry += f"\n> [!rewrite]\n> {rewrite_text(processed)}\n"

                highlight_section.append(entry)

            elif annot_type == "Text":
                entry = f"> [!note]\n> {format_math(comment)}\n"
                note_section.append(entry)

        if highlight_section:
            md.append("### 🖍 Highlights\n")
            md.extend(highlight_section)

        if note_section:
            md.append("### 🗒 Notes\n")
            md.extend(note_section)

    output_path = os.path.join(output_folder, f"{pdf_name}_annotations.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print(f"✔ Saved: {pdf_name}")


# ==========================
# EXECUTION ENTRY POINT
# ==========================

if __name__ == "__main__":
    mode = ask_mode()
    detail_level = ask_output_detail()

    if mode == 1:
        folder = pick_folder()
        if not folder:
            sys.exit("❌ No folder selected.")

        output_dir = os.path.join(folder, "PDF_Annotations_Output")
        os.makedirs(output_dir, exist_ok=True)

        pdfs = []
        for root, _, files in os.walk(folder):
            for f in files:
                if f.lower().endswith(".pdf"):
                    pdfs.append(os.path.join(root, f))

        print(f"\n📂 Found {len(pdfs)} PDFs\n")
        for p in pdfs:
            process_pdf(p, output_dir, detail_level)

    else:
        pdfs = pick_files()
        if not pdfs:
            sys.exit("❌ No PDFs selected.")

        output_dir = os.path.join(os.path.dirname(pdfs[0]), "PDF_Annotations_Output")
        os.makedirs(output_dir, exist_ok=True)

        print(f"\n📄 Processing {len(pdfs)} PDFs\n")
        for p in pdfs:
            process_pdf(p, output_dir, detail_level)

    print("\n🎉 Extraction Complete!")
    print(f"📁 Output saved to:\n{output_dir}")

    try:
        os.startfile(output_dir)
    except:
        pass

    input("\nPress ENTER to exit...")
