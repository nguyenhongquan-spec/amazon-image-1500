---
name: amazon-image-1500
description: Batch prepare Amazon listing photos at exactly 1500 × 1500 pixels without stretching or overwriting originals. Use for Amazon MAIN images from cutouts or clean white-background photos, and for square secondary photos or infographics.
---

# Amazon image 1500

1. Use only the supplied image files or named folder. If the intended slot is unclear, use `secondary` (preserves the entire composition) and state that choice. Use `main` only for a requested MAIN/hero/white-background product image. Split batches if they need different modes.
2. Run the bundled `scripts/amazon_image.py` with the chosen input(s), an explicit separate `--output-dir`, `--mode main|secondary` and `--report`. It uses Python and Pillow; if Pillow is missing, use an approved project environment or a dedicated virtual environment with `scripts/requirements.txt`. Do not install globally or change system settings. Example from the skill folder:
   ```bash
   python scripts/amazon_image.py "./photos" --output-dir "./ready" --mode main --report
   ```
3. For MAIN, use a reviewed transparent cutout or a clean white-background original. The script does not remove complex backgrounds, text, badges, packaging, or objects. If it flags a photo as needing a cutout, request a transparent source or use an approved background-removal workflow if the user asked for one. Compare the cutout against the reference, especially white parts, transparent pieces, fine mesh and printed labels. Do not guess bundle contents, redraw the product, change colors, hide an item, or invent claims. For secondary images, preserve existing layouts and text; do not switch to MAIN merely to make the product larger.
4. Review the manifest and inspect a representative output from each source type, plus flagged images when available. Check exact size, margins, edge integrity, orientation, actual pack count, and readable labels. MAIN also needs a visual review for plain white background, no added text/badges/watermarks and marketplace/category rules. Start with [Amazon product image requirements](https://sellercentral.amazon.com/help/hub/reference/external/G1881). The 1500 px canvas and default 88% framing target are workflow settings, not a guarantee of acceptance.
5. Report counts, output location, and which files need attention. A partial batch is not a complete success. Offer a preview when useful. Do not upload to Seller Central, rename by guessing ASINs, or alter originals.
