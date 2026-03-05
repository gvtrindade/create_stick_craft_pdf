#!/usr/bin/env python3
"""
Image to PDF Craft Template Generator
Creates an A4 PDF with two images rotated, mirrored, and positioned for folding onto sticks
"""

from PIL import Image, ImageChops
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
import sys
import os

def prepare_image(img_path):
    """
    Opens an image, converts to appropriate mode, and auto-crops whitespace.
    """
    img = Image.open(img_path)
    ext = os.path.splitext(img_path)[1].lower()

    if ext == ".png":
        if img.mode != "RGBA":
            img = img.convert("RGBA")
    else:
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background
        else:
            img = img.convert("RGB")
    
    # Auto-crop whitespace or transparent borders
    img = auto_crop(img)
    
    return img

def auto_crop(img, padding=5):
    """Auto-crop with optional padding."""
    if img.mode == "RGBA":
        bbox = img.getbbox()
    else:
        bg = Image.new(img.mode, img.size, (255, 255, 255))
        diff = ImageChops.difference(img, bg)
        bbox = diff.getbbox()
    
    if bbox:
        # Expand bbox by padding (with bounds checking)
        x0, y0, x1, y1 = bbox
        width, height = img.size
        bbox = (
            max(0, x0 - padding),
            max(0, y0 - padding),
            min(width, x1 + padding),
            min(height, y1 + padding)
        )
        return img.crop(bbox)
    return img

def process_image(img, scale, dpi_scale=1.0):
    """
    Rotate 90 degrees, optionally upscale for higher DPI, and return
    both normal and mirrored versions. `scale` still controls display
    size in PDF points; `dpi_scale` controls embedded pixel resolution.
    """
    img_rotated = img.rotate(90, expand=True)

    iw, ih = img_rotated.size
    # Use dpi_scale to embed at higher resolution than the display scale
    pixel_size = (int(iw * scale * dpi_scale), int(ih * scale * dpi_scale))
    img_resized = img_rotated.resize(pixel_size, Image.Resampling.LANCZOS)
    img_mirrored = img_resized.transpose(Image.FLIP_LEFT_RIGHT)

    return img_resized, img_mirrored

def draw_image_on_canvas(c, img, tmp_path, x, y, width, height):
    """
    Saves image to a temp file and draws it on the canvas.
    Uses mask='auto' for PNG files so transparency is respected.
    """
    is_png = tmp_path.lower().endswith(".png")
    img.save(tmp_path)
    if is_png:
        c.drawImage(tmp_path, x, y, width=width, height=height, mask="auto")
    else:
        c.drawImage(tmp_path, x, y, width=width, height=height)
    os.remove(tmp_path)

def create_craft_pdf(image1_path, image2_path, output_pdf="craft_template.pdf"):
    """
    Creates a PDF with two images prepared for stick craft project.

    Args:
        image1_path: Path to first image
        image2_path: Path to second image
        output_pdf: Output PDF filename
    """

    page_width, page_height = A4  # 595.27 x 841.89 points

    quarter_width = page_width / 2
    quarter_height = page_height / 2

    c = canvas.Canvas(output_pdf, pagesize=A4)

    # Draw dotted center lines
    c.setDash(3, 3)
    c.setStrokeColorRGB(0.5, 0.5, 0.5)
    c.setLineWidth(0.5)
    c.line(0, page_height / 2, page_width, page_height / 2)   # horizontal
    c.line(page_width / 2, 0, page_width / 2, page_height)    # vertical

    images = [image1_path, image2_path]

    for idx, img_path in enumerate(images):
        if not os.path.exists(img_path):
            print(f"Warning: Image {img_path} not found, skipping...")
            continue

        ext = os.path.splitext(img_path)[1].lower()
        is_png = ext == ".png"

        img = prepare_image(img_path)

        # Rotate first to get correct post-rotation dimensions
        img_rotated = img.rotate(90, expand=True)
        img_width, img_height = img_rotated.size

        # Scale to fit within quarter with minimal margin
        # Use smaller horizontal margin to bring images closer to center line
        margin_horizontal = 1 * mm  # Minimal margin near center lines
        margin_vertical = 5 * mm    # Small margin top/bottom
        max_width = quarter_width - margin_horizontal
        max_height = quarter_height - (2 * margin_vertical)

        scale = min(max_width / img_width, max_height / img_height)
        new_width = img_width * scale
        new_height = img_height * scale

        # Process (rotate + resize + mirror)
        img_resized, img_mirrored = process_image(img, scale, 3.0)

        # Determine positions per quarter
        # Position images close to center lines (right edge for left quarters, left edge for right quarters)
        if idx == 0:
            # Top-left: normal (pushed right toward center line)
            x_normal = quarter_width - new_width - margin_horizontal
            y_normal = page_height / 2 + (quarter_height - new_height) / 2
            # Top-right: mirrored (pushed left toward center line)
            x_mirror = page_width / 2 + margin_horizontal
            y_mirror = page_height / 2 + (quarter_height - new_height) / 2
        else:
            # Bottom-left: normal (pushed right toward center line)
            x_normal = quarter_width - new_width - margin_horizontal
            y_normal = (quarter_height - new_height) / 2
            # Bottom-right: mirrored (pushed left toward center line)
            x_mirror = page_width / 2 + margin_horizontal
            y_mirror = (quarter_height - new_height) / 2

        # Use PNG temp files to preserve transparency when applicable
        tmp_ext = ".png" if is_png else ".jpg"
        draw_image_on_canvas(c, img_resized, f"temp_normal_{idx}{tmp_ext}", x_normal, y_normal, new_width, new_height)
        draw_image_on_canvas(c, img_mirrored, f"temp_mirror_{idx}{tmp_ext}", x_mirror, y_mirror, new_width, new_height)

    # Footer instructions
    c.setDash()  # Reset dash
    c.setFont("Helvetica", 8)
    c.setFillColorRGB(0.3, 0.3, 0.3)

    c.save()
    print(f"PDF created successfully: {output_pdf}")

def main():
    if len(sys.argv) < 3:
        print("Usage: python create_stick_craft_pdf.py <image1_path> <image2_path> [output_pdf]")
        print()
        print("Example: python create_stick_craft_pdf.py photo1.jpg photo2.png my_craft.pdf")
        sys.exit(1)

    image1 = sys.argv[1]
    image2 = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) > 3 else "craft_template.pdf"

    create_craft_pdf(image1, image2, output)

if __name__ == "__main__":
    main()