"""Prepare Amazon listing images without altering the originals."""
from __future__ import annotations

import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import warnings

from PIL import Image, ImageChops, ImageCms, ImageOps

SIZE = 1500
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".gif"}
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
ICC = SRGB.tobytes()
warnings.simplefilter("error", Image.DecompressionBombWarning)


def read_pixels(path: Path, notes: list[str]) -> Image.Image:
    with Image.open(path) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("Animated or multi-page image; supply one still image.")
        img = ImageOps.exif_transpose(source)
        alpha = img.convert("RGBA").getchannel("A")
        base = img if img.mode in ("RGB", "CMYK", "LAB", "L") else (
            img.convert("L") if img.mode == "LA" else img.convert("RGB")
        )
        profile = img.info.get("icc_profile")
        if profile:
            try:
                base = ImageCms.profileToProfile(
                    base, ImageCms.ImageCmsProfile(BytesIO(profile)), SRGB, outputMode="RGB"
                )
            except (OSError, ValueError, TypeError, ImageCms.PyCMSError) as exc:
                raise ValueError("Invalid or incompatible color profile; re-export as sRGB.") from exc
        else:
            if img.mode in ("CMYK", "LAB"):
                notes.append("No source color profile; confirm colors against the original.")
            if base.mode == "LAB":
                base = ImageCms.profileToProfile(
                    base, ImageCms.createProfile("LAB"), SRGB, outputMode="RGB"
                )
            else:
                base = base.convert("RGB")
        base.putalpha(alpha)
        return base


def white_bbox(img: Image.Image) -> tuple[int, int, int, int]:
    # Tolerate small near-white variations for framing only; do not erase pixels.
    r, g, b, _ = img.split()
    minimum = ImageChops.darker(ImageChops.darker(r, g), b)
    w, h = img.size
    edges = (
        minimum.crop((0, 0, w, 1)), minimum.crop((0, h - 1, w, h)),
        minimum.crop((0, 0, 1, h)), minimum.crop((w - 1, 0, w, h)),
    )
    if min(edge.getextrema()[0] for edge in edges) < 250:
        raise ValueError("Nonwhite edge or cropped product; supply a reviewed transparent cutout or clean white source.")
    bbox = minimum.point([255 if v < 250 else 0 for v in range(256)]).getbbox()
    if bbox is None:
        raise ValueError("No foreground found; use a reviewed cutout for very light products.")
    return bbox


def compose(img: Image.Image, mode: str, fill: float, notes: list[str]):
    source_size = img.size
    alpha = img.getchannel("A")
    minimum, maximum = alpha.getextrema()
    if maximum == 0:
        raise ValueError("Fully transparent image.")
    if mode == "main":
        bbox = alpha.getbbox() if minimum < 255 else white_bbox(img)
        if minimum < 255 and (
            bbox[0] == 0 or bbox[1] == 0 or bbox[2] == img.width or bbox[3] == img.height
        ):
            notes.append("Cutout touches the original edge; check that the product is not clipped.")
        if minimum == 255:
            notes.append("Review white background and outline; brightness-based framing can miss white product edges.")
            # Keep a guard band when locating dark pixels in an opaque photo.
            g = max(2, round(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * .03))
            bbox = (max(0, bbox[0] - g), max(0, bbox[1] - g),
                    min(img.width, bbox[2] + g), min(img.height, bbox[3] + g))
        img = img.crop(bbox)
        target = round(SIZE * fill / 100)
    else:
        target = SIZE
    ratio = target / max(img.size)
    if ratio > 1:
        notes.append(f"Upscaled {ratio:.2f}×; inspect detail at 100%.")
    scaled_size = tuple(max(1, round(side * ratio)) for side in img.size)
    scaled = img.resize(scaled_size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (SIZE, SIZE), "white")
    canvas.paste(scaled, ((SIZE - scaled.width) // 2, (SIZE - scaled.height) // 2), scaled.getchannel("A"))
    return canvas, source_size, scaled_size


def write_new(path: Path, data: bytes) -> None:
    # Exclusive creation prevents replacing a source, symlink or previous output.
    with path.open("xb") as handle:
        handle.write(data)


def output_name(source: Path, ext: str) -> str:
    return f"{source.stem}_1500.{ext}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="Images or folders")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mode", choices=("main", "secondary"), default="secondary")
    parser.add_argument("--format", choices=("jpg", "png"), default="jpg")
    parser.add_argument("--fill", type=float, default=88, help="MAIN only, target long side of crop as a percentage (85–95)")
    parser.add_argument("--report", action="store_true", help="Write amazon-image-report.json")
    parser.add_argument("--recursive", action="store_true", help="Include subfolders")
    args = parser.parse_args()
    if not 85 <= args.fill <= 95:
        parser.error("--fill must be between 85 and 95")
    output = args.output_dir.resolve()
    if args.report and os.path.lexists(output / "amazon-image-report.json"):
        parser.error("Report already exists. Choose a fresh output directory.")
    images: set[Path] = set()
    errors: list[dict] = []
    for raw in args.inputs:
        path = raw.resolve()
        if path == output or path.is_relative_to(output):
            parser.error("Keep the output directory separate from the input files/folders.")
        if path.is_file() and path.suffix.lower() in EXTENSIONS:
            images.add(path)
        elif path.is_dir():
            entries = path.rglob("*") if args.recursive else path.iterdir()
            images.update(p.resolve() for p in entries if not p.is_symlink() and p.is_file()
                          and p.suffix.lower() in EXTENSIONS and not p.resolve().is_relative_to(output))
        else:
            errors.append({"source": str(path), "status": "skipped", "reason": "Missing or unsupported input."})
    if not images and not errors:
        parser.error("No supported images found.")
    output.mkdir(parents=True, exist_ok=True)
    reserved = set()
    results = []
    expected_format = "JPEG" if args.format == "jpg" else "PNG"
    opts = {"quality": 95, "subsampling": 0, "optimize": True} if args.format == "jpg" else {}
    for source in sorted(images, key=lambda p: (str(p).casefold(), str(p))):
        notes: list[str] = []
        row = {"source": str(source), "warnings": notes}
        try:
            canvas, source_size, scaled_size = compose(read_pixels(source, notes), args.mode, args.fill, notes)
            dest = output / output_name(source, args.format)
            duplicate = 2
            while dest.name.casefold() in reserved or os.path.lexists(dest):
                dest = output / f"{source.stem}_1500_{duplicate}.{args.format}"
                duplicate += 1
            payload = BytesIO()
            canvas.save(payload, expected_format, icc_profile=ICC, **opts)
            payload.seek(0)
            with Image.open(payload) as check:
                if check.size != (SIZE, SIZE) or check.format != expected_format or check.mode != "RGB":
                    raise ValueError("Unexpected output dimensions, format or color mode.")
                check.verify()
            write_new(dest, payload.getvalue())
            reserved.add(dest.name.casefold())
            row.update(status="exported", output=str(dest), input_size=list(source_size),
                       output_size=[SIZE, SIZE], placed_size=list(scaled_size))
        except (OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
            row.update(status="skipped", reason=str(exc))
        results.append(row)
    results.extend(errors)
    summary = {"mode": args.mode, "format": args.format, "results": results,
               "exported": sum(r["status"] == "exported" for r in results),
               "skipped": sum(r["status"] == "skipped" for r in results)}
    report = json.dumps(summary, indent=2, ensure_ascii=True) + "\n"
    if args.report:
        write_new(output / "amazon-image-report.json", report.encode("utf-8"))
    print(report, end="")
    return 1 if summary["skipped"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
