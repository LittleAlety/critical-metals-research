import fitz  # PyMuPDF
import json

pdf_path = r"F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf"
doc = fitz.open(pdf_path)
page = doc[6]  # page 7 (0-indexed)

# Extract all text spans with bounding boxes
text_dict = page.get_text("dict")
spans = []
for block in text_dict["blocks"]:
    if "lines" not in block:
        continue
    for line in block["lines"]:
        for span in line["spans"]:
            text = span["text"].strip()
            if not text:
                continue
            bbox = span["bbox"]  # [x0, y0, x1, y1]
            spans.append({
                "text": text,
                "x0": bbox[0],
                "y0": bbox[1],
                "x1": bbox[2],
                "y1": bbox[3],
                "size": span["size"],
                "font": span["font"],
            })

# Print all spans sorted by y then x
print("=== ALL TEXT SPANS ON PAGE 7 ===")
for s in sorted(spans, key=lambda s: (round(s["y0"], 1), s["x0"])):
    print(f"{s['text']:20s}  y={s['y0']:7.2f}-{s['y1']:7.2f}  x={s['x0']:7.2f}-{s['x1']:7.2f}  size={s['size']:.1f}")

# Try to identify x-axis ticks: they should be near the bottom of the figure
# and y-axis ticks: they should be on the left side of each panel
print("\n=== CANDIDATE X-AXIS TICKS (bottom area, y > 400) ===")
for s in sorted(spans, key=lambda s: s["x0"]):
    if s["y0"] > 400:
        print(f"{s['text']:20s}  y={s['y0']:7.2f}  x={s['x0']:7.2f}")

print("\n=== CANDIDATE Y-AXIS TICKS (left area, x < 150) ===")
for s in sorted(spans, key=lambda s: s["y0"]):
    if s["x0"] < 150 and s["y0"] > 200:
        print(f"{s['text']:20s}  y={s['y0']:7.2f}  x={s['x0']:7.2f}")

# Also get page dimensions
print(f"\nPage rect: {page.rect}")
print(f"Page width: {page.rect.width}, height: {page.rect.height}")
