#!/usr/bin/env python3
"""Render the approved Markdown-driven wiki as static HTML and an optional offline preview."""
import argparse
import base64
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
TOPICS = [dict(t, group=g["group"]) for g in GROUPS for t in g["topics"]]
SLUGS = {t["slug"] for t in TOPICS}
for t in TOPICS:
    t["title"] = (ROOT / "topics" / (t["slug"] + ".md")).read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")

CAPTIONS = {
    "mobile-broadcaster.png": ("Actual mobile broadcaster — portrait rehearsal with a simulated camera",420,920),
    "mobile-controls.png": ("Actual mobile broadcaster — orientation, quality and camera controls",420,920),
    "studio.png": ("Studio overview — application demo",1780,1120),
    "voice-isolation.png": ("Voice isolation and processing power",1080,860),
    "production-tone.png": ("Production tone and inline help",1080,860),
    "mixing.png": ("Independent Main and extra recording track assignments",1080,860),
    "video-pad.png": ("Video Pad during a demo clip",1780,1120),
    "playlists.png": ("The separate Playlists workspace",1780,1120),
    "metadata.png": ("Icecast Metadata controls",1052,610),
    "rtmp-settings.png": ("Actual Studio settings — RTMP server URL and masked dummy key",770,690),
    "rtmp-servers.png": ("Actual Broadcast destinations — two independently controlled RTMP profiles (demo values)",1052,430),
    "destinations.png": ("Independent broadcasting destination profiles",1052,610),
    "recording-settings.png": ("Recording and replay options",1080,860),
    "production-copy.png": ("Loudness-normalized publishing copy settings",1080,860),
    "appearance.png": ("Personalizing the studio",1080,860),
}
def esc(s):
    return html.escape(str(s), quote=True)

def image_src(filename, preview, screenshots):
    if filename not in CAPTIONS:
        raise ValueError("Unknown screenshot: " + filename)
    if preview:
        return "data:image/png;base64," + base64.b64encode((screenshots / filename).read_bytes()).decode("ascii")
    return "screenshots/" + filename

def render(t, preview, screenshots):
    slug = t["slug"]
    md = ROOT / "topics" / (slug + ".md")
    result = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--shift-heading-level-by=1",
         "--id-prefix=" + slug + "--", "--no-highlight", str(md)],
        check=True, capture_output=True, text=True).stdout

    def link(match):
        dest, anchor = match.group(1), match.group(2)
        if dest not in SLUGS:
            raise ValueError("Missing topic: " + dest)
        return 'href="#' + dest + ("--" + anchor if anchor else "") + '"'
    result = re.sub(r'href="([a-z][a-z0-9-]+)\.md(?:#([a-z0-9-]+))?"', link, result)

    def pic(match):
        filename = match.group(1)
        alt = match.group(2)
        caption, width, height = CAPTIONS[filename]
        src = image_src(filename, preview, screenshots)
        loading = 'fetchpriority="high"' if filename == "studio.png" and slug == "welcome" else 'loading="lazy"'
        return (f'<figure><img src="{src}" alt="{alt}" width="{width}" height="{height}" {loading}>'
                f'<figcaption>{esc(caption)}</figcaption></figure>')
    result = re.sub(r'<p><img\s+src="\.\./screenshots/([^"]+)"\s+alt="([^"]+)"\s*/></p>', pic, result)
    result = result.replace("<th>", '<th scope="col">')
    result = re.sub(r'<p><strong>Tip:</strong>', '<p class="tip"><strong>Tip:</strong>', result)
    if slug == "welcome":
        result = result.replace("<p><strong>Cast your creativity.", '<p class="welcome-lead"><strong>Cast your creativity.', 1)
        # Keep the guide-path structure in Markdown, present it as useful topic cards in HTML.
        result = re.sub(r'(<h3 id="welcome--what-would-you-like-to-create">[\s\S]*?</h3>)\s*<ul>',
                        r'\1\n<ul class="welcome-paths">', result, count=1)
    index = TOPICS.index(t)
    links = []
    if index > 0:
        prev = TOPICS[index-1]
        links.append(f'<a href="#{prev["slug"]}">← {esc(prev["title"])}</a>')
    else:
        links.append('<span></span>')
    if index < len(TOPICS)-1:
        nxt = TOPICS[index+1]
        links.append(f'<a href="#{nxt["slug"]}">{esc(nxt["title"])} →</a>')
    source = '' if preview else f'<a class="source-link" href="topics/{slug}.md">Markdown source</a>'
    return (f'<article class="topic" id="{slug}" data-topic="{slug}" data-group="{esc(t["group"])}" '
            f'data-description="{esc(t["description"])}" data-keywords="{esc(t["keywords"])}" tabindex="-1">'
            f'<p class="eyebrow">{esc(t["group"])}</p>{result}'
            f'<footer class="article-footer">{source}<div class="previous-next">{"".join(links)}</div></footer></article>')

def make(preview=False, screenshots=None, icon=None):
    if preview:
        if screenshots is None or icon is None:
            raise ValueError("Preview requires screenshot directory and application icon")
        style = "<style>" + (ROOT/"wiki.css").read_text(encoding="utf-8") + "</style>"
        script = "<script>" + (ROOT/"wiki.js").read_text(encoding="utf-8") + "</script>"
        icon_src = "data:image/svg+xml;base64," + base64.b64encode(icon.read_bytes()).decode("ascii")
    else:
        style = '<link rel="stylesheet" href="wiki.css?v=mobile-20261229">'
        script = '<script src="wiki.js?v=20261227" defer></script>'
        icon_src = "ubuncast.svg"
    sidebar = []
    for group in GROUPS:
        sidebar.append('<p class="group-title">'+esc(group["group"])+'</p><ul>')
        for entry in group["topics"]:
            title = next(t["title"] for t in TOPICS if t["slug"] == entry["slug"])
            sidebar.append(f'<li><a data-nav-topic="{entry["slug"]}" href="#{entry["slug"]}">{esc(title)}</a></li>')
        sidebar.append("</ul>")
    sidebar.append('<div class="read-all"><a href="#all" data-nav-topic="all">Read all topics</a></div>')
    html_topics = "\n".join(render(t,preview,screenshots) for t in TOPICS)
    description = "Plain-English UbunCast tutorials, production tips, accessibility, and independent broadcasting."
    meta = '' if preview else f'<meta property="og:type" content="website"><meta property="og:title" content="UbunCast Wiki — Cast your creativity"><meta property="og:description" content="{description}"><meta property="og:url" content="https://ubuncast.org/wiki/"><meta property="og:image" content="https://ubuncast.org/wiki/screenshots/studio.png"><meta property="og:image:alt" content="UbunCast Studio with its source mixer and program preview"><meta name="twitter:card" content="summary_large_image"><link rel="canonical" href="https://ubuncast.org/wiki/">'
    review = '<p>Unpublished review demo · Desktop 0.0.2-alpha / Relay 0.5.1</p>' if preview else '<p>Desktop 0.0.2-alpha · Relay 0.5.1 · Documentation for the current alpha milestone.</p>'
    return f'''<!doctype html>
<html lang="en" data-theme="dark" data-accent="pink">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>UbunCast Wiki — Cast your creativity</title>
<meta name="description" content="{description}">{meta}
<link rel="icon" href="{icon_src}">
{style}
</head>
<body>
<a class="skip" href="#main">Skip to tutorial content</a>
<header class="masthead"><div class="shell header-row">
  <a class="brand" href="#welcome"><img src="{icon_src}" width="42" height="42" alt=""><div><h1>UbunCast Wiki</h1><small>Learn. Create. Broadcast.</small></div></a>
  <nav class="header-links" aria-label="Product links"><a href="https://ubuncast.org/">UbunCast website</a><a href="https://ubuncast.org/performance/">Performance</a><a href="https://github.com/snick512/UbunCast">GitHub</a></nav>
  <div class="toolbar" id="appearance-controls" hidden>
    <label class="theme-select" for="theme">Theme <select id="theme"><option value="dark">Dark</option><option value="light">Light</option></select></label>
    <label class="theme-select" for="accent">Accent <select id="accent"><option value="pink">Pink</option><option value="green">Green</option><option value="purple">Purple</option><option value="blue">Blue</option><option value="red">Red</option><option value="orange">Orange</option></select></label>
  </div>
</div></header>
<div class="search-row" id="search-row" hidden><div class="shell search-inner">
  <button id="topic-menu" class="reveal-menu" type="button" aria-expanded="false" aria-controls="sidebar">Browse topics</button>
  <form id="search-form" class="search-form" role="search">
    <label for="wiki-search">Search the wiki</label><input id="wiki-search" type="search" placeholder="Try captions, microphone or Icecast" autocomplete="off">
    <button type="submit" class="primary">Search</button><button type="button" id="clear-search">Clear</button>
  </form>
</div></div>
<div class="shell wiki-layout">
  <aside id="sidebar" class="sidebar"><nav aria-label="Wiki topics"><h2>Browse topics</h2>{"".join(sidebar)}</nav></aside>
  <main id="main" class="content" tabindex="-1">
    <noscript><p class="noscript-note">JavaScript is disabled. All tutorials are available below and the topic links work normally; use your browser's Find command to search.</p></noscript>
    <div id="all"></div>
    <section id="search-results" class="search-results" aria-labelledby="search-heading" hidden><h2 id="search-heading" tabindex="-1">Search results</h2><p id="result-status" class="search-status" role="status" aria-live="polite"></p><ul id="result-list"></ul></section>
    {html_topics}
  </main>
  <nav id="contents" class="contents" aria-label="In this article" hidden><h2>In this article</h2><ul id="contents-list"></ul></nav>
</div>
<footer class="footer"><div class="shell footer-inner"><div>{review}<p>Directed by Ty Clifford, built with AI. · <a href="https://github.com/snick512/UbunCastWiki/blob/main/LICENSE.txt">MIT License</a></p></div><a href="#welcome">Return to wiki home</a></div></footer>
{script}
</body></html>
'''

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--screenshots", type=Path, default=ROOT / "screenshots")
    parser.add_argument("--icon", type=Path, default=ROOT / "ubuncast.svg")
    args=parser.parse_args()
    (ROOT/"index.html").write_text(make(),encoding="utf-8")
    if args.preview:
        args.preview.parent.mkdir(parents=True,exist_ok=True)
        args.preview.write_text(make(True,args.screenshots,args.icon),encoding="utf-8")
    print(f"Rendered {len(TOPICS)} Markdown topics to index.html" + (" and offline preview" if args.preview else ""))
if __name__ == "__main__":
    main()

