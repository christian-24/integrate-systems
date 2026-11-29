#!/usr/bin/env python3
"""Tekst zbudowanego podglądu strony (bez kodu): python3 tekst.py [pl|de|it|en].

Czyta podgląd z panelu (zakładka Strona), czyli wersję po ostatnim scaleniu. Pierwszy wiersz: data budowania.
Opinie klientów czytają tylko ten tekst, bez plików strony (oszczędność tokenów).
"""
import datetime
import html.parser
import os
import re
import sys

ROOT = "/home/panel/IntegrateSystems/uruchomienia/strona/oprogramowani-onepager/wynik"
lang = (sys.argv[1] if len(sys.argv) > 1 else "pl").lower()
path = os.path.join(ROOT, "index.html" if lang == "pl" else os.path.join(lang, "index.html"))


class Text(html.parser.HTMLParser):
    BLOCK = {"h1", "h2", "h3", "h4", "p", "li", "button", "a", "div", "section", "summary", "td", "th", "label", "br"}

    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg", "template"):
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("h1", "h2", "h3"):
            self.out.append("#" * int(tag[1]) + " ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "template") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


p = Text()
with open(path, encoding="utf-8") as f:
    p.feed(f.read())
text = re.sub(r"[ \t\xa0]+", " ", "".join(p.out))
text = re.sub(r"\n\s*\n+", "\n", text).strip()
built = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M")
print("wersja strony z: %s (%s)\n" % (built, lang.upper()))
print(text)
