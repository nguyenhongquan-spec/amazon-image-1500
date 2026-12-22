# Amazon Image 1500 for Codex

**Turn a folder of product photos into 1500 × 1500 Amazon listing images, without stretching the product or cropping out what is in the box.**

Squaring images by hand is slow. Stretching changes how a product looks; cropping can cut off a label or accessory. This Codex skill uses separate workflows for main and secondary images, keeps your originals untouched, and tells you which files need a closer look.

| Mode | What it does |
| --- | --- |
| **Main** | Centers a reviewed transparent cutout or clean white-background product photo on white. The default framing target is 88% along the longest side of the crop. |
| **Secondary** | Keeps the full lifestyle photo or infographic and adds white padding where needed. It does not crop the artwork or text. |

Outputs are **sRGB JPEG or PNG**. The optional JSON report lists exported files, skipped files and warnings such as upscaling. Processing runs locally with Python and Pillow. No API key, Node.js or Seller Central account is required.

## Install in Codex

Clone the repo or select **Code → Download ZIP**. Copy `skills/amazon-image-1500` into your project’s `.agents/skills/` folder, or into `~/.agents/skills/` for your user account. If the skill does not appear, open a new Codex session.

> $amazon-image-1500 Prepare the images in ./photos as 1500 × 1500 Amazon MAIN images. Save them to ./ready. Preserve color, proportions and pack count. List the files that need manual review.

## Run without Codex

Use Python 3.10 or later. From the repository root on Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\skills\amazon-image-1500\scripts\requirements.txt
.\.venv\Scripts\python.exe .\skills\amazon-image-1500\scripts\amazon_image.py .\photos --output-dir .\ready --mode main --report
```

On macOS or Linux, use `python3 -m venv .venv`, call `./.venv/bin/python`, and use `/` in paths. Use `--mode secondary` for secondary images, `--format png` for lossless output, or `--recursive` to include subfolders. Use a fresh output folder for each run with `--report`.

## Review before uploading

This is not a background remover or an Amazon approval checker. Use a reviewed cutout for tricky backgrounds, white product edges, fine mesh or transparent parts. Check the product, pack count, labels and edges against the original, then check [Amazon’s image requirements](https://sellercentral.amazon.com/help/hub/reference/external/G1881) for your marketplace and category. The tool never uploads to Seller Central.
