"""Build the static portfolio and package each assignment for download."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

SITE = Path(__file__).resolve().parent
ASSIGNMENTS = SITE.parent / "assignments"
ARCHIVE_PREFIX = "haoran-yu-cpai"
TOKEN = re.compile(r'\[([^\]\n]+)\]\((https?://[^\s)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`')

@dataclass
class Project:
    slug: str
    folder: str
    category: str
    title: str
    description: str
    cover: str = ""
    alt: str = ""
    primary: tuple = ()
    extras: tuple = ()

PROJECTS = [
    Project("essay", "01-essay", "A01: Text", "Survival Beyond Human Values",
            "A response to Vernor Vinge: surviving the Singularity may mean redefining identity and value, not preserving humanity as it is.",
            primary=("Read the AI conversation", "https://singularity-dialogue-20260902.ryan005.chatgpt.site/"),
            extras=(("Essay TXT", "essay.txt"),)),
    Project("code", "02-code", "A02: Code", "Nicole · Riichi Club",
            "A browser riichi mahjong club built with coding agents and published on GitHub Pages.",
            "cover.jpg", "The Riichi Club start screen: a pink-haired character beside the character picker and a Start button.",
            ("Play Nicole · Riichi Club", "https://ryanyu0410.github.io/zzz-moj/"),
            (("Source on GitHub", "https://github.com/RyanYu0410/zzz-moj"),)),
    Project("image", "03-image", "A03: Image", "Can AI Make Art?",
            "Fragments form an image. Viewers give it meaning.",
            "can-ai-make-art.jpg", "A robot assembles a painting from floating image fragments while a small audience watches.",
            extras=(("Image JPG", "can-ai-make-art.jpg"),)),
    Project("video", "04-video", "A04: Video", "The Line We Drew · The Missing Moment",
            "Two short generated films.",
            "the-line-we-drew.jpg", "Title card for The Line We Drew: a white layered vessel split by a dark line.",
            ("Watch The Missing Moment", "https://drive.google.com/file/d/1fd2l9Hk3DrJjf9JgldranXhD0WOoXbtp/view?usp=sharing"),
            (("The Missing Moment still", "the-missing-moment.jpg"),)),
    Project("final", "05-final", "Final", "The Night Library",
            "A small browser game in three chapters.",
            "cover.jpg", "The Night Library title card: two figures in a candlelit library hall.",
            ("Play The Night Library", "https://ryanyu0410.github.io/harry-draco-game/"),
            (("Source on GitHub", "https://github.com/RyanYu0410/harry-draco-game"),)),
]

def inline(text):
    result = []
    offset = 0
    for token in TOKEN.finditer(text):
        result.append(escape(text[offset:token.start()]))
        label, href, bold, code = token.groups()
        if href:
            result.append(f'<a href="{escape(href, quote=True)}">{escape(label)}</a>')
        elif bold:
            result.append(f'<strong>{escape(bold)}</strong>')
        else:
            result.append(f'<code>{escape(code)}</code>')
        offset = token.end()
    result.append(escape(text[offset:]))
    return "".join(result)

def markdown(text):
    parts = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.splitlines()
        if all(line.startswith("- ") for line in lines):
            parts.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif len(lines) == 1 and re.match(r"^#{1,3} ", lines[0]):
            label = re.sub(r"^#{1,3} ", "", lines[0])
            parts.append(f"<h3>{inline(label)}</h3>")
        else:
            parts.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(parts)

def shell(title, content, project=None):
    nav = dock(project)
    copy_script = '<script src="copy.js" defer></script>' if project else ""
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<script src="theme.js"></script>
{copy_script}
<link rel="stylesheet" href="styles.css">
<div class="grain" aria-hidden="true"></div>
<header class="dock">
{nav}
<div class="tools"><button type="button" id="about" title="About this portfolio" aria-label="About this portfolio" aria-haspopup="dialog" aria-controls="guide">ⓘ</button><button type="button" id="theme" aria-label="Switch to dark mode" title="Switch to dark mode">☾</button></div>
</header>
<main>{content}</main>
<dialog id="guide" aria-labelledby="guide-title">
<header class="guide-header">
<h2 id="guide-title">About this portfolio</h2>
<form method="dialog"><button autofocus aria-label="Close" title="Close">×</button></form>
</header>
<div class="guide-body">
<p>Semester work by Haoran Yu for DDA500 Creative Practice with AI: an essay, a coded project, an image, two films and a final game. Each page shows the work, how AI was used, and the assignment brief.</p>
<p>Built from the <a href="https://github.com/languel/portfolio-cpai">portfolio-cpai template</a>.</p>
</div>
</dialog>
</html>
"""

def media(project, name):
    if name.startswith("https://"):
        return name
    return f"../{ASSIGNMENTS.name}/{project.folder}/{name}"

def dock(current):
    home = ' aria-current="page"' if current is None else ""
    links = [f'<a class="dock-item" href="index.html"{home}>Home</a>']
    for project in PROJECTS:
        selected = ' aria-current="page"' if current and project.slug == current.slug else ""
        label = project.category.split(":")[0]
        links.append(f'<a class="dock-item" href="{project.slug}.html" title="{escape(project.category, quote=True)}"{selected}>{escape(label)}</a>')
    return '<nav class="dock-nav" aria-label="Projects">' + "".join(links) + "</nav>"

def art(project):
    if project.slug == "essay":
        paragraphs = (ASSIGNMENTS / project.folder / "essay.txt").read_text().strip().split("\n\n")[1:]
        return '<article class="prose" aria-label="Essay">' + "".join(f"<p>{escape(p)}</p>" for p in paragraphs) + "</article>"
    return f'<figure class="art"><img src="{media(project, project.cover)}" alt="{escape(project.alt, quote=True)}"></figure>'

def card(project):
    cover = f'<img src="{media(project, project.cover)}" alt="" loading="lazy">' if project.cover else '<div class="cover-type" aria-hidden="true">“Our responsibility is not to control the future, but to remain open to one we cannot fully understand.”</div>'
    return f"""<a class="card card--{project.slug}" href="{project.slug}.html">{cover}<div class="card-overlay">
<span class="card-role">{escape(project.category)}</span><h2 class="card-title">{escape(project.title)}</h2><p class="card-outcome">{escape(project.description)}</p></div></a>"""

def package(name, projects):
    archive = SITE / "deliverables" / f"{ARCHIVE_PREFIX}-{name}.zip"
    archive.parent.mkdir(exist_ok=True)
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=5) as bundle:
        for project in projects:
            folder = ASSIGNMENTS / project.folder
            for source in sorted(folder.rglob("*")):
                relative = source.relative_to(folder)
                if source.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
                    bundle.write(source, source.relative_to(ASSIGNMENTS))
    return archive.relative_to(SITE).as_posix()

def copy_heading(title, source):
    return f"""<div class="copy-heading">
<h2>{title}</h2>
<button class="copy-button" type="button" aria-label="Copy {title.lower()} as Markdown" title="Copy {title.lower()} as Markdown" hidden>⧉</button>
<textarea class="copy-source" readonly hidden>{escape(source)}</textarea>
<span class="copy-status" role="status"></span>
</div>"""

def detail(project, archive):
    folder = ASSIGNMENTS / project.folder
    brief = (folder / "BRIEF.md").read_text()
    brief_body = brief.split("\n\n", 1)[1]
    process = (folder / "PROCESS.md").read_text()
    launch = ""
    if project.primary:
        label, target = project.primary
        launch = f'<a class="launch" href="{media(project, target)}">{label}<span aria-hidden="true">↗</span></a>'
    downloads = [("Deliverables ZIP", archive)] + [(label, media(project, target)) for label, target in project.extras]
    download_items = "".join(f'<li><a class="download" href="{target}"{"" if target.startswith("https://") else " download"}>{label}</a></li>' for label, target in downloads)
    return f"""
<section class="hero"><a class="back" href="index.html">← Back</a><h1>{project.title}</h1><p class="meta">{project.category}</p><p class="summary">{project.description}</p></section>
<div class="detail">
<div>{art(project)}{launch}
<section class="downloads" aria-labelledby="downloads-title"><h2 id="downloads-title">Downloads</h2><ul>{download_items}</ul></section>
<section class="process">{copy_heading("Process", process)}{markdown(process)}</section></div>
<aside class="brief" aria-label="Assignment brief">{copy_heading("Assignment brief", brief)}{markdown(brief_body)}</aside>
</div>
"""

archive = package("deliverables", PROJECTS)
cards = "\n".join(card(project) for project in PROJECTS)
landing = f"""
<section class="home-hero"><p class="lede">Creative Practice with AI</p><p class="eyebrow">DDA500 · semester portfolio</p><h1 class="display">Haoran Yu</h1></section>
<section id="works" class="grid" aria-label="Assignments and final project">{cards}</section>
<footer class="gallery-footer"><a class="download" href="{archive}" download>Download deliverables archive</a></footer>
"""
(SITE / "index.html").write_text(shell("Haoran Yu — Creative Practice with AI", landing), encoding="utf-8")
for item in PROJECTS:
    assignment = "final" if item.slug == "final" else "a" + item.folder.split("-", 1)[0]
    archive = package(assignment, [item])
    (SITE / f"{item.slug}.html").write_text(shell(f"{item.title} — Creative Practice with AI", detail(item, archive), item), encoding="utf-8")
