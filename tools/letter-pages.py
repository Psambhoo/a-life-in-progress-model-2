#!/usr/bin/env python3
"""Build a short page on this site for each letter: letters/<slug>.html.

Each page shows the letter's stamp, title, description, opening line, reading
time and picture, with a "Read on Substack" button. The whole letter stays on
Substack; these pages are what people share and what search engines find.

To add a letter: add its entry at the TOP of tools/letters.json (newest first),
then run, from the site's folder:

    python3 tools/letter-pages.py

It rewrites every page in letters/ and sitemap.xml. The header (with the lamp)
and the footer are copied from archive.html each time, so a change there
reaches the letter pages on the next run.

Fields in letters.json:
  no, slug (the end of the Substack address), title, stamp_date (YYYY-MM-DD, the
  date on the stamp), published (when it went out, with the time zone),
  description, opening (first sentence, from tools/letter-meta.py), minutes,
  substack (the letter's address), then EITHER sketch ("001" for
  sketches/001.svg) OR photo (the Substack photo address) and photo_alt,
  and caption and caption_small for the words under the picture.
  Optional: topics, a list of {"slug": "growing-up", "name": "Growing up"}, the
  same topics as the letter's archive row. Optional: card, a 1200 x 630 picture for link previews (assets/letters/NNN.jpg).
  Without it, previews use the site's own card, assets/share-card.jpg.
"""
import datetime
import html
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True  # no __pycache__ folder in the site

SITE = "https://psambhoo.github.io/a-life-in-progress-model-2/"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

spec = importlib.util.spec_from_file_location("substack_photo", os.path.join(HERE, "substack-photo.py"))
substack_photo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(substack_photo)


def esc(text):
    return html.escape(text, quote=True)


def stamp(letter):
    day = datetime.date.fromisoformat(letter["stamp_date"])
    return (f'<small class="stamp">No. {letter["no"]}\u3000/\u3000<time datetime="{letter["stamp_date"]}">'
            f'{day.strftime("%d %b %Y").upper()}</time></small>')


def shared_parts():
    """Header and footer from archive.html, with links pointing one folder up."""
    page = open(os.path.join(ROOT, "archive.html"), encoding="utf-8").read()
    header = re.search(r"<header>.*?</header>", page, re.S).group(0)
    footer = re.search(r"<footer>.*?</footer>", page, re.S).group(0)
    header = header.replace(' aria-current="page"', "")

    def up(part):
        return re.sub(r'href="(?!https?:|#|/)([^"]+)"', r'href="../\1"', part)
    return up(header), up(footer)


def picture(letter):
    if "photo" in letter:
        url = letter["photo"]
        art = (f'<img src="{esc(substack_photo.sized(url, 800))}" '
               f'srcset="{esc(substack_photo.srcset(url, substack_photo.HOME_WIDTHS))}" '
               'sizes="(max-width: 750px) min(92vw, 390px), min(40vw, 49vh)" '
               f'alt="{esc(letter["photo_alt"])}" width="1200" height="1600" fetchpriority="high" decoding="async" '
               'style="max-height:65vh;object-fit:contain">')
    else:
        art = (f'<svg aria-hidden="true" viewBox="10 6 480 306" focusable="false"><circle cx="275" cy="162" r="146" fill="#efad32"/>'
               f'<use href="../sketches/{letter["sketch"]}.svg#art"/></svg>')
    kind = "sketch photo" if "photo" in letter else "sketch card"
    return (f'<figure class="{kind}">{art}<figcaption>\u2191\u3000{esc(letter["caption"])}'
            f'<small>{esc(letter["caption_small"])}</small></figcaption></figure>')


def topic_links(letter):
    """The letter's topics, each a link to the archive showing only that topic."""
    if not letter.get("topics"):
        return ""
    items = "".join(f'<li><a href="../archive.html?topic={t["slug"]}">{esc(t["name"])}</a></li>' for t in letter["topics"])
    return f'<ul class="topic-list" aria-label="Topics">{items}</ul>'


def turn(letters, i):
    """Links to the older and newer letter, and back to the archive."""
    links = []
    if i + 1 < len(letters):
        older = letters[i + 1]
        links.append(f'<a rel="prev" href="{older["slug"]}.html">\u2190 Older letter: {esc(older["title"])}</a>')
    links.append('<a href="../archive.html">All letters</a>')
    if i > 0:
        newer = letters[i - 1]
        links.append(f'<a rel="next" href="{newer["slug"]}.html">Newer letter: {esc(newer["title"])} \u2192</a>')
    return '<nav class="turn" aria-label="More letters">' + "".join(links) + "</nav>"


def page(letters, i, header, footer):
    letter = letters[i]
    url = f'{SITE}letters/{letter["slug"]}.html'
    title = f'{letter["title"]} · A Life in Progress'
    card = letter.get("card", "assets/share-card.jpg")
    card_alt = (f'Letter No. {letter["no"]} of A Life in Progress: {letter["title"]}'
                if "card" in letter else
                "A Life in Progress: daily letters by Prasad Sambhoo, with a drawing of a sleeping cat in front of a gold sun.")
    data = {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": letter["title"], "description": letter["description"],
        "datePublished": letter["published"], "url": url, "image": SITE + card,
        "author": {"@type": "Person", "name": "Prasad Sambhoo", "url": SITE + "about.html"},
        "isPartOf": {"@type": "Blog", "name": "A Life in Progress", "url": SITE},
        "sameAs": letter["substack"],
    }
    head = (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<script src="../lamp.js"></script><title>{esc(title)}</title><link rel="canonical" href="{url}">'
        f'<meta name="description" content="{esc(letter["description"])}">\n'
        f'<meta property="og:url" content="{url}"><meta property="og:title" content="{esc(letter["title"])}">'
        f'<meta property="og:description" content="{esc(letter["description"])}"><meta property="og:type" content="article">'
        f'<meta property="article:published_time" content="{letter["published"]}"><meta property="article:author" content="Prasad Sambhoo">\n'
        f'<meta property="og:site_name" content="A Life in Progress"><meta property="og:image" content="{SITE}{card}">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        f'<meta property="og:image:alt" content="{esc(card_alt)}"><meta name="twitter:card" content="summary_large_image">\n'
        '<link rel="alternate" type="application/rss+xml" title="A Life in Progress" href="../rss.xml">'
        '<link rel="icon" href="../icon.svg" type="image/svg+xml"><link rel="icon" href="../icon-32.png" sizes="32x32" type="image/png">'
        '<link rel="apple-touch-icon" href="../apple-touch-icon.png"><meta name="theme-color" content="#faf4df"><link rel="stylesheet" href="../paper.css">\n'
        f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script></head>\n'
    )
    comment = "<!-- Made by tools/letter-pages.py from tools/letters.json. Edit those and run it again instead of editing this file. -->"
    body = (
        '<body><a class="skip" href="#main">Skip to content</a>\n' + header + "\n"
        f'<main tabindex="-1" id="main">{comment}<article class="lead letter"><div>{stamp(letter)}'
        f'<h1>{esc(letter["title"])}</h1><p>{esc(letter["description"])}</p>'
        f'<blockquote class="opening"><p>\u201c{esc(letter["opening"])}\u201d</p></blockquote>'
        f'<small class="time">{letter["minutes"]} min read</small>{topic_links(letter)}'
        f'<a class="read" href="{esc(letter["substack"])}">Read on Substack<span class="vh">: {esc(letter["title"])}</span></a></div>'
        f'{picture(letter)}</article>{turn(letters, i)}</main>\n' + footer + "</body></html>"
    )
    return head + body


def sitemap(letters):
    urls = [SITE, SITE + "archive.html", SITE + "about.html"] + [f'{SITE}letters/{l["slug"]}.html' for l in letters]
    return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")


def main():
    letters = json.load(open(os.path.join(HERE, "letters.json"), encoding="utf-8"))
    header, footer = shared_parts()
    os.makedirs(os.path.join(ROOT, "letters"), exist_ok=True)
    for i, letter in enumerate(letters):
        path = os.path.join(ROOT, "letters", letter["slug"] + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(page(letters, i, header, footer))
        print("wrote letters/" + letter["slug"] + ".html")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap(letters))
    print("wrote sitemap.xml")


if __name__ == "__main__":
    main()
