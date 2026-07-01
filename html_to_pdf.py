#!/usr/bin/env python3
"""Convert a local HTML file to PDF using Playwright (Chromium)."""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def _measure_single_menu_page(page) -> tuple[int, int]:
    metrics = page.evaluate(
        """() => {
            const firstPage = document.querySelector('.page');
            const target = firstPage || document.body;
            const rect = target.getBoundingClientRect();
            return {
                width: Math.ceil(rect.width),
                height: Math.ceil(rect.height)
            };
        }"""
    )

    # Keep a small safety pad around content to avoid edge clipping.
    pad_px = 24
    return int(metrics["width"]) + pad_px, int(metrics["height"]) + pad_px


def convert_html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    html_path = html_path.resolve()
    pdf_path = pdf_path.resolve()

    if not html_path.exists():
        raise FileNotFoundError(f"Input HTML file not found: {html_path}")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.as_uri(), wait_until="networkidle")

        # Respect logical menu pages in output without modifying source HTML.
        page.add_style_tag(
                content="""
                @media print {
                    .page {
                        break-after: page !important;
                        page-break-after: always !important;
                        margin: 0 auto !important;
                    }
                    .page:last-child {
                        break-after: auto !important;
                        page-break-after: auto !important;
                    }
                    body {
                        padding: 0 !important;
                        background: #fff !important;
                    }
                }
                """
        )

        pdf_width_px, pdf_height_px = _measure_single_menu_page(page)
        page.pdf(
            path=str(pdf_path),
                        width=f"{pdf_width_px}px",
                        height=f"{pdf_height_px}px",
            print_background=True,
                        margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert local HTML file to PDF")
    parser.add_argument("input_html", type=Path, help="Path to input HTML file")
    parser.add_argument("output_pdf", type=Path, help="Path to output PDF file")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    convert_html_to_pdf(args.input_html, args.output_pdf)
    print(f"Created PDF: {args.output_pdf.resolve()}")


if __name__ == "__main__":
    main()
