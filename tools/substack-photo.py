#!/usr/bin/env python3
"""Smaller, sharp copies of a Substack photo for the site.

A photo straight from a phone is about 3000 x 4000 pixels, far more than a
reader's screen needs. Substack's image service can send a resized copy: put
w_800,c_limit after the "$s_!....!," part of the address and it sends a copy
800 pixels wide (c_limit means "never enlarge"). f_auto picks a modern format
(AVIF or WebP) for each reader's browser.

Copy the photo's address from Substack (right-click the photo, Copy Image
Address), then run:

    python3 tools/substack-photo.py "https://substackcdn.com/image/fetch/..."

It prints the <img> attributes for the home page and for the archive sticker.
Keep your own alt text, width/height in the photo's shape (3:4 for an upright
phone photo, for example 1200 and 1600), and the page's other attributes.
"""
import re
import sys

HOME_WIDTHS = [400, 800, 1200, 1600]
STICKER_WIDTHS = [200, 400, 600]


def sized(url, width):
    # The settings sit between "$s_!....!," and the next "/". Drop any size
    # Substack already put there, then ask for this width.
    head, rest = url.split("/image/fetch/", 1)
    settings, original = rest.split("/", 1)
    parts = [p for p in settings.split(",") if not re.match(r"(w|h|c)_", p)]
    parts.insert(1, "w_%d" % width)
    parts.insert(2, "c_limit")
    return head + "/image/fetch/" + ",".join(parts) + "/" + original


def srcset(url, widths):
    return ", ".join(f"{sized(url, w)} {w}w" for w in widths)


def main():
    if len(sys.argv) != 2 or "substackcdn.com/image/fetch/" not in sys.argv[1]:
        sys.exit('Usage: python3 tools/substack-photo.py "https://substackcdn.com/image/fetch/..."')
    url = sys.argv[1]
    print("Home page photo:\n")
    print(f'src="{sized(url, 800)}" srcset="{srcset(url, HOME_WIDTHS)}" '
          'sizes="(max-width: 750px) min(92vw, 390px), min(44vw, 49vh)" fetchpriority="high" decoding="async"\n')
    print("Archive sticker:\n")
    print(f'src="{sized(url, 400)}" srcset="{srcset(url, STICKER_WIDTHS)}" '
          'sizes="(max-width: 750px) 140px, max(176px, 11vw)" loading="lazy" decoding="async"')


if __name__ == "__main__":
    main()
