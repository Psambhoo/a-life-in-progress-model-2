#!/usr/bin/env python3
"""Reading time and opening line for a new letter's archive row.

Copy the letter's text from Substack into a plain text file, then run:

    python3 tools/letter-meta.py letter.txt

It prints two lines of HTML to paste into the new row in archive.html.
Reading time = words / 230 per minute, rounded, never less than 1 minute.
The opening line is the letter's first sentence, exactly as you wrote it.
"""
import html
import re
import sys

WORDS_PER_MINUTE = 230


def reading_minutes(text):
    words = len(text.split())
    return max(1, int(words / WORDS_PER_MINUTE + 0.5)), words


def opening_sentence(text):
    first_paragraph = text.strip().split("\n")[0].strip()
    # A sentence ends at . ! or ? followed by a space and a capital letter
    # (so "6 a.m. every day" is not cut in the middle).
    parts = re.split(r'(?<=[.!?])["”’)]*\s+(?=[A-Z“"])', first_paragraph, maxsplit=1)
    return parts[0]


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tools/letter-meta.py letter.txt")
    with open(sys.argv[1], encoding="utf-8") as f:
        text = f.read()
    minutes, words = reading_minutes(text)
    opening = html.escape(opening_sentence(text), quote=False)
    print(f"{words} words, about {minutes} min to read. Paste them, in this order, right after the row's description line:\n")
    print(f'<small class="time">{minutes} min read</small>')
    print(f'<p class="opening">“{opening}”</p>')


if __name__ == "__main__":
    main()
