"""Build the LinkedIn carousel PDF from the 10 slide PNGs.

Each PNG is placed onto its own 1200x1200 page with no resampling,
so text remains crisp. Output is a single multi-page PDF.
"""
from PIL import Image
from pathlib import Path

SLIDES_DIR = Path(__file__).parent
OUTPUT     = SLIDES_DIR / "linkedin_carousel.pdf"
PAGE_PX    = 1200  # square page, matches the PNGs

files = sorted(SLIDES_DIR.glob("[0-9][0-9]_*.png"))
if not files:
    raise FileNotFoundError("No PNG slides found in this folder")

print(f"Found {len(files)} slides:")
pages = []
for f in files:
    print(f"  {f.name}")
    img = Image.open(f).convert("RGB")

    # Fit into the square page preserving aspect ratio (no upscaling artifacts)
    w, h = img.size
    scale = min(PAGE_PX / w, PAGE_PX / h)
    new_w, new_h = int(w * scale), int(h * scale)
    if (new_w, new_h) != (w, h):
        img = img.resize((new_w, new_h), Image.LANCZOS)

    page = Image.new("RGB", (PAGE_PX, PAGE_PX), color=(11, 15, 20))  # match bg
    page.paste(img, ((PAGE_PX - new_w) // 2, (PAGE_PX - new_h) // 2))
    pages.append(page)

pages[0].save(
    OUTPUT,
    save_all=True,
    append_images=pages[1:],
    resolution=300.0,
    quality=95,
)
print(f"\nPDF created: {OUTPUT}  ({len(pages)} pages, {PAGE_PX}x{PAGE_PX} @ 300dpi)")
