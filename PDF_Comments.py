import fitz
import os
import sys
from tkinter import Tk, filedialog
from math import sqrt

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

def rgb_to_hex(rgb):
    if not rgb:
        return None
    return "#{:02x}{:02x}{:02x}".format(
        int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255)
    )

def nearest_color(hex_color):
    if not hex_color:
        return None

    r1, g1, b1 = tuple(int(hex_color[i:i+2], 16) for i in (1, 3, 5))
    best_name = None
    best_dist = float("inf")

    for hex_val, name in COLOR_MAP.items():
        r2, g2, b2 = tuple(int(hex_val[i:i+2], 16) for i in (1, 3, 5))
        dist = sqrt((r1-r2)**2 + (g1-g2)**2 + (b1-b2)**2)

        if dist < best_dist:
            best_dist = dist
            best_name = name

    return best_name


def color_badge(hex_color):
    """Return HTML span for background color badge"""
    if not hex_color:
        return ""
    return f"<span style='background-color:{hex_color}; padding:2px 6px; border-radius:4px; color:black; font-weight:bold;'> </span>"


def extract_annotations_to_markdown(pdf_path, output_folder="output"):
    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)
    pdf_name = os.path.basename(pdf_path)

    md = [f"# 📄 Annotations for **{pdf_name}**", "---\n"]

    for page_num, page in enumerate(doc, start=1):
        annots = list(page.annots() or [])
        if not annots:
            continue

        md.append(f"\n## 📍 Page {page_num}")

        for annot in annots:
            annot_type = annot.type[1]
            comment = annot.info.get("content", "") or ""
            text = ""

            # Highlight / Underline type
            if annot_type in ("Highlight", "Underline", "StrikeOut"):
                extracted = []
                for i in range(0, len(annot.vertices), 4):
                    rect = fitz.Quad(annot.vertices[i:i+4]).rect
                    extracted.append(page.get_text("text", clip=rect))

                text = " ".join(extracted).strip()

                # Detect the highlight color
                hex_color = rgb_to_hex(annot.colors.get("stroke"))
                color_name = nearest_color(hex_color)
                badge = color_badge(hex_color)

                md.append(f"**➡ {annot_type} {badge}:**")

            elif annot_type == "Text":
                text = comment.strip()
                md.append(f"**➡ 🗒 Note:**")

            else:
                continue

            if text:
                md.append(f"> {text}")

            if comment and annot_type != "Text":
                md.append(f"💬 _Comment_: `{comment}`")

    output_file = os.path.join(output_folder, pdf_name.replace(".pdf", "_annotations.md"))

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("\n✔ Extraction complete!")
    print(f"📁 File saved as:\n{output_file}")


def choose_file():
    if len(sys.argv) > 1:
        return sys.argv[1].strip('"')
    Tk().withdraw()
    return filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])


if __name__ == "__main__":
    pdf = choose_file()
    if not pdf or not os.path.isfile(pdf):
        print("❌ No valid PDF selected.")
    else:
        extract_annotations_to_markdown(pdf)

    input("\nPress ENTER to exit...")
