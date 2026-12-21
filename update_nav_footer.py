"""
update_nav_footer.py
====================
Writes the shared "Contact" nav link and the shared footer into every
base-level HTML page. The pages have no templating, so this script is the one
place to edit the footer: change the tables below and re-run.

Only the pages in BASE_PAGES are touched, and in each page only the
<div class="nav-links"> and <footer> blocks. rwebhtml/ and aweb/ are not touched.
Safe to re-run: it replaces the footer and never adds a second Contact link.

Usage:
    python update_nav_footer.py      # preview while DRY_RUN = True
    Set DRY_RUN = False to write the files.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
DRY_RUN = True

# Pages that carry the shared nav and footer.
# Left out: index_old.html, uat_science.html (empty), googleded*.html (verification file).
BASE_PAGES = [
    "index.html",
    "about.html",
    "surveydesign.html",
    "data.html",
    "caveats.html",
    "code.html",
    "science.html",
    "education.html",
    "uat_model.html",
    "uat_resources.html",
    "contact.html",
]

# Added as the last (right-most) nav item.
CONTACT_NAV_LINK = '<a href="contact.html">Contact</a>'

# Footer columns: (heading, [(link text, href), ...])
# Judgment calls:
#   - code.html is not linked: its content is still a copy of the About page.
#   - uat_science.html is not linked: the file is empty.
#   - Publications goes to the SciX library of team publications,
#     the same link science.html uses.
FOOTER_COLUMNS = [
    ("About", [
        ("About ALFALFA", "about.html"),
        ("Survey Design", "surveydesign.html"),
        ("Contact", "contact.html"),
    ]),
    ("Using the Data", [
        ("Data Products &amp; Documentation", "data.html"),
        ("Caveats", "caveats.html"),
        ("How to Cite ALFALFA", "index.html#citeALFALFA"),
        ("ALFALFA Legacy GitHub", "https://github.com/ALFALFAsurvey/ALFALFA_Legacy"),
    ]),
    ("Science &amp; Education", [
        ("Key Science Results", "science.html"),
        ("Publications", "https://scixplorer.org/public-libraries/3ZQifdHSRYeOYc6cm7btRQ"),
        ("Undergraduate Education", "education.html"),
        ("UAT Model and Outcomes", "uat_model.html"),
        ("Educational Resources", "uat_resources.html"),
    ]),
    ("Archives", [
        ("Archives Overview", "index.html#archive"),
        ("Original ALFALFA Website", "rwebhtml/index.html"),
        ("NAIC-Hosted Website", "aweb/index.html"),
    ]),
]

# Logos shown beside the credit text, in display order: (image path, alt text)
# NAIC:    trimmed from images/naiclogo.webp by crop_naic_logo.py.
# Cornell: used with Cornell's permission (confirmed 2026-12-21).
# NSF:     official file from https://www.nsf.gov/policies/brand, resized only.
#          NSF policy asks award recipients to show it when acknowledging support.
FOOTER_LOGOS = [
    ("images/naic_logo.png", "National Astronomy and Ionosphere Center seal"),
    ("images/Cornell_University_No_White_Background_Logo.svg", "Cornell University seal"),
    ("images/nsf_logo.png", "U.S. National Science Foundation logo"),
]

# The full "Acknowledgement Text" from index.html (#citeALFALFA), without its quotation
# marks. If the wording changes there, change it here too.
FOOTER_CREDIT = (
    "ALFALFA observations were obtained with the Arecibo Observatory. At the time "
    "the data were taken, the Arecibo Observatory was part of the National Astronomy "
    "and Ionosphere Center (NAIC), operated by Cornell University under a cooperative "
    "agreement with the National Science Foundation (NSF). These data products are "
    "the work of the entire ALFALFA collaboration who have contributed to the many "
    "aspects of the survey over the years. Their research was supported by grants "
    "from a variety of agencies, including the NSF and the Brinson Foundation."
)

# Unchanged from the previous footer.
FOOTER_COPYRIGHT = "© ALFALFA Survey Legacy • Arecibo Observatory (1963–2020)"

NAV_LINKS_PATTERN = re.compile(r'(<div class="nav-links">.*?)(\n[ \t]*</div>)', re.DOTALL)
FOOTER_PATTERN = re.compile(r"<footer>.*?</footer>", re.DOTALL)


def build_footer() -> str:
    """Build the footer HTML from the tables above."""
    lines = [
        "<footer>",
        '  <div class="footer-inner">',
        '    <nav class="footer-links" aria-label="Footer">',
    ]
    for heading, links in FOOTER_COLUMNS:
        lines.append('      <div class="footer-column">')
        lines.append(f'        <p class="footer-heading">{heading}</p>')
        lines.append("        <ul>")
        for link_text, href in links:
            lines.append(f'          <li><a href="{href}">{link_text}</a></li>')
        lines.append("        </ul>")
        lines.append("      </div>")
    lines.append("    </nav>")
    lines.append('    <div class="footer-credit">')
    lines.append('      <div class="footer-logos">')
    for image_path, alt_text in FOOTER_LOGOS:
        lines.append(f'        <img src="{image_path}" alt="{alt_text}">')
    lines.append("      </div>")
    lines.append(f"      <p>{FOOTER_CREDIT}</p>")
    lines.append("    </div>")
    lines.append(f'    <p class="footer-copyright">{FOOTER_COPYRIGHT}</p>')
    lines.append("  </div>")
    lines.append("</footer>")
    return "\n".join(lines)


def add_contact_link(page_html: str) -> str:
    """Append the Contact link to the top nav unless it is already there."""
    nav_match = NAV_LINKS_PATTERN.search(page_html)
    if nav_match is None:
        raise ValueError("no nav-links block found")
    if CONTACT_NAV_LINK in nav_match.group(1):
        return page_html
    # Reuse the indentation of the last existing link.
    last_link_line = nav_match.group(1).splitlines()[-1]
    indentation = last_link_line[: len(last_link_line) - len(last_link_line.lstrip())]
    insert_at = nav_match.end(1)
    return page_html[:insert_at] + f"\n{indentation}{CONTACT_NAV_LINK}" + page_html[insert_at:]


def replace_footer(page_html: str, footer_html: str) -> str:
    """Swap in the shared footer; stop if the page does not have exactly one."""
    footer_count = len(FOOTER_PATTERN.findall(page_html))
    if footer_count != 1:
        raise ValueError(f"expected 1 footer, found {footer_count}")
    return FOOTER_PATTERN.sub(lambda _match: footer_html, page_html)


def main() -> None:
    footer_html = build_footer()
    for page_name in BASE_PAGES:
        page_path = REPO_ROOT / page_name
        # Bytes in and out, so existing line endings are preserved.
        original_html = page_path.read_bytes().decode("utf-8")
        try:
            updated_html = replace_footer(add_contact_link(original_html), footer_html)
        except ValueError as problem:
            raise SystemExit(f"{page_name}: {problem}")
        if updated_html == original_html:
            print(f"unchanged     {page_name}")
            continue
        if DRY_RUN:
            print(f"would update  {page_name}")
        else:
            page_path.write_bytes(updated_html.encode("utf-8"))
            print(f"updated       {page_name}")


if __name__ == "__main__":
    main()
