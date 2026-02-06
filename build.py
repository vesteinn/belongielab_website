#!/usr/bin/env python3
"""
Belongie Lab Website Builder
Renders HTML from Jinja2 templates using JSON data and BibTeX publications.

Usage:
    python build.py                          # base_url = ""  (root-hosted)
    python build.py --base-url /web/output   # subpath-hosted
"""
import argparse
import json
import os
import re
import shutil
from pathlib import Path
from collections import defaultdict

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    print("Installing jinja2...")
    import subprocess
    subprocess.check_call(["pip", "install", "jinja2"])
    from jinja2 import Environment, FileSystemLoader

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
OUTPUT_DIR = BASE_DIR / "output"


def parse_bibtex(bib_path):
    """Parse a BibTeX file into a list of publication dicts."""
    with open(bib_path, "r", encoding="utf-8") as f:
        content = f.read()

    entries = []
    # Split on entry boundaries
    pattern = r'@(\w+)\{([^,]+),\s*(.*?)\n\}'
    for match in re.finditer(pattern, content, re.DOTALL):
        entry_type = match.group(1).lower()
        key = match.group(2).strip()
        body = match.group(3)

        entry = {
            "type": entry_type,
            "key": key,
            "raw": match.group(0),
        }

        # Parse fields
        field_pattern = r'(\w+)\s*=\s*\{(.*?)\}(?:,|\s*$)'
        for field_match in re.finditer(field_pattern, body, re.DOTALL):
            field_name = field_match.group(1).lower().strip()
            field_value = field_match.group(2).strip()
            entry[field_name] = field_value

        # Derive venue from booktitle or journal
        if "booktitle" in entry:
            entry["venue"] = entry["booktitle"]
        elif "journal" in entry:
            entry["venue"] = entry["journal"]
        else:
            entry["venue"] = ""

        entries.append(entry)

    return entries


def load_members():
    """Load member data from JSON."""
    with open(DATA_DIR / "members.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_research():
    """Load research area data from JSON."""
    with open(DATA_DIR / "research.json", "r", encoding="utf-8") as f:
        return json.load(f)


def group_publications_by_year(pubs):
    """Group publications by year, sorted descending."""
    by_year = defaultdict(list)
    for pub in pubs:
        year = pub.get("year", "0000")
        by_year[year].append(pub)
    return dict(sorted(by_year.items(), key=lambda x: x[0], reverse=True))


def build(base_url=""):
    """Build the static site.

    Args:
        base_url: URL prefix for all links/assets, e.g. "/web/output".
                  No trailing slash. Empty string means root-hosted.
    """
    base_url = base_url.rstrip("/")

    # Clean output
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True)

    # Set up Jinja2
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,
    )

    # Load data
    members = load_members()
    research = load_research()
    publications = parse_bibtex(DATA_DIR / "publications.bib")
    pubs_by_year = group_publications_by_year(publications)

    total_members = (
        len(members.get("faculty", []))
        + len(members.get("postdocs", []))
        + len(members.get("phd_students", []))
        + len(members.get("research_assistants", []))
        + len(members.get("visiting_researchers", []))
        + len(members.get("master_students", []))
    )

    # Common context — `base` is available in every template
    context = {
        "base": base_url,
        "members": members,
        "research": research,
        "publications": publications,
        "pubs_by_year": pubs_by_year,
        "total_members": total_members,
        "total_publications": len(publications),
    }

    # Render pages
    pages = [
        ("index.html", "index.html"),
        ("team.html", "team.html"),
        ("publications.html", "publications.html"),
        ("research.html", "research.html"),
        ("join.html", "join.html"),
    ]

    for template_name, output_name in pages:
        template = env.get_template(template_name)
        html = template.render(**context, current_page=output_name)
        output_path = OUTPUT_DIR / output_name
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  Built {output_name}")

    # Copy static assets
    if STATIC_DIR.exists():
        shutil.copytree(STATIC_DIR, OUTPUT_DIR / "static")
        print("  Copied static assets")

    print(f"\nSite built successfully: {len(pages)} pages, {len(publications)} publications")
    if base_url:
        print(f"Base URL: {base_url}")
    print(f"Output: {OUTPUT_DIR}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build Belongie Lab website")
    parser.add_argument("--base-url", default="", help="URL prefix, e.g. /web/output")
    args = parser.parse_args()
    build(base_url=args.base_url)
