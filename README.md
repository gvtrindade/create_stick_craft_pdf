# Stick Craft PDF Generator

A Python script that creates printable A4 PDF templates for stick craft projects. Takes two images and arranges them in a layout suitable for folding onto sticks (like bookmarks or decorative sticks).

## Features

- Auto-crops whitespace from images
- Supports PNG (with transparency) and JPEG formats
- Rotates images 90 degrees and creates mirrored versions
- Positions images in quadrants with fold lines
- High-resolution output (3x DPI scaling)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python create_stick_craft_pdf.py <image1> <image2> [output_pdf]
```

### Arguments

- `image1` - Path to first image
- `image2` - Path to second image  
- `output_pdf` - Output PDF filename (optional, defaults to `craft_template.pdf`)

### Example

```bash
python create_stick_craft_pdf.py photo1.jpg photo2.png my_craft.pdf
```

## Output

The generated PDF contains:
- Two images per page, each with a normal and mirrored copy
- Dotted center lines indicating fold positions
- Images oriented for printing, folding, and gluing onto sticks

## Requirements

- Python 3.x
- Pillow
- ReportLab
