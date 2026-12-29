#!/usr/bin/env python3
"""Build only the generated, non-indexable Inner Pathway staging site."""
import argparse
import re
import shutil
from pathlib import Path

BANNER = '<div role="status" style="background:#65263d;color:white;text-align:center;padding:10px 16px;font:600 15px/1.4 Arial,sans-serif">PREVIEW WEBSITE - Draft for review - Not approved for publication</div>'
PAGES = ("index.html", "privacy.html", "legal.html", "404.html")

def build(source, out, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit("Expected full staging source commit")
    source, out = source.resolve(), out.resolve()
    if out == source or out.is_relative_to(source) or source.is_relative_to(out):
        raise SystemExit("Output must be outside the source tree")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("Output directory must be empty")
    out.mkdir(parents=True, exist_ok=True)
    for name in PAGES:
        text = (source / name).read_text(encoding="utf-8")
        if name != "404.html" and text.count('<meta name="robots" content="index,follow">') != 1:
            raise SystemExit(f"{name}: expected source robots metadata")
        if text.count("<body>") != 1 or BANNER in text:
            raise SystemExit(f"{name}: expected an unmodified source body")
        text = text.replace('https://innerpathway.co.uk/', 'https://staging.innerpathway.co.uk/')
        text = text.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex,nofollow,noarchive">')
        text = text.replace("<body>", "<body>" + BANNER)
        if "noindex" not in text or "https://innerpathway.co.uk/" in text:
            raise SystemExit(f"{name}: preview protection missing")
        (out / name).write_text(text, encoding="utf-8")
    shutil.copytree(source / "assets", out / "assets")
    for name in (".nojekyll", "The-FLOAT-Framework.pdf"):
        shutil.copy2(source / name, out / name)
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (out / "CNAME").write_text("staging.innerpathway.co.uk\n", encoding="utf-8")
    (out / "README.md").write_text(
        "# Generated Inner Pathway preview\n\nDo not edit. Source: brierfieldlabs/inner-pathway-website staging branch.\n"
        f"Source commit: {commit}\nNever publish this repository to the live domain.\n", encoding="utf-8")
    print(f"Built staging-only preview for {commit}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--commit", required=True)
    args = p.parse_args()
    build(args.source, args.output, args.commit)
