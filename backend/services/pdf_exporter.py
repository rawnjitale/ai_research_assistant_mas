from pathlib import Path

import markdown as md

import config

CSS = """
@page { size: A4; margin: 22mm 20mm; }
body { font-family: 'DejaVu Serif', Georgia, serif; font-size: 10.5pt; line-height: 1.55; color: #1b1f24; }
h1 { font-size: 22pt; margin: 0 0 4pt; } h2 { font-size: 14pt; margin-top: 18pt; border-bottom: 1px solid #ccd; padding-bottom: 3pt; }
h3 { font-size: 11.5pt; } a { color: #0f6b6b; text-decoration: none; word-break: break-all; } em { color: #667; }
"""


def export_pdf(job_id: str, markdown_text: str) -> Path:
    from weasyprint import HTML  # lazy import: needs system libs (installed in Dockerfile)

    html = md.markdown(markdown_text, extensions=["extra", "sane_lists"])
    path = config.REPORTS_DIR / f"{job_id}.pdf"
    HTML(string=f"<style>{CSS}</style>{html}").write_pdf(str(path))
    return path
