# Belongie Lab Website

Source for [belongielab.org](https://belongielab.org) — the research group website of Prof. Serge Belongie at the University of Copenhagen.

A Python-based static site generator that renders HTML from Jinja2 templates, with data stored in JSON (members) and BibTeX (publications).

## Quick Start

```bash
pip install jinja2
python build.py
```

The generated site is written to `output/`. Open `output/index.html` to preview locally, or serve it:

```bash
python -m http.server 8000 --directory output
```

### Subpath Hosting

If the site is hosted under a subpath (e.g. `example.com/lab/`), pass the base URL:

```bash
python build.py --base-url /lab
```

## Project Structure

```
.
├── build.py                  # Site generator
├── data/
│   ├── members.json          # Team members and alumni
│   ├── publications.bib      # Publications in BibTeX format
│   └── research.json         # Research area descriptions
├── templates/
│   ├── base.html             # Shared layout (nav, footer)
│   ├── index.html            # Home page
│   ├── team.html             # Team page
│   ├── publications.html     # Publications page
│   ├── research.html         # Research areas page
│   └── join.html             # Join the lab page
├── static/
│   ├── css/style.css         # Stylesheet
│   ├── js/main.js            # Nav scroll, animations
│   └── images/               # Team photos and research images
└── output/                   # Generated site (git-ignored)
```

## Updating Content

### Add or remove a team member

Edit `data/members.json`. Members are grouped by role: `faculty`, `postdocs`, `phd_students`, `research_assistants`, `visiting_researchers`, `master_students`. Each entry has:

```json
{
  "name": "First Last",
  "photo": "filename.jpg",
  "website": "https://..."
}
```

Faculty entries can also include `role` and `email`. Place the photo in `static/images/team/`.

When someone leaves, move them to the appropriate `alumni` section (`diku_so3`, `cornell_se3`, or `ucsd_so3`):

```json
{
  "name": "First Last",
  "year": 2025,
  "next": "Destination",
  "website": "https://..."
}
```

### Add a publication

Append a BibTeX entry to `data/publications.bib`:

```bibtex
@inproceedings{AuthorYear,
  title = {Paper Title},
  author = {First Author, Second Author},
  year = {2025},
  booktitle = {Conference Name},
  url = {https://arxiv.org/abs/...}
}
```

Use `@article` for journal papers. The `url` field generates the link on the publications page. Publications are automatically grouped by year.

### Edit research areas

Edit `data/research.json`. Each entry has `title`, `image`, `description`, and an optional `link`. Images go in `static/images/research/`.

### After any change

Rebuild:

```bash
python build.py
```

## Dependencies

- Python 3.7+
- [Jinja2](https://jinja.palletsprojects.com/) (`pip install jinja2`)

No other dependencies. The BibTeX parser is built into `build.py`.
