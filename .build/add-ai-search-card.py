#!/usr/bin/env python3
"""Put blog-ai-search on the blog index, in all four trees.

The sixth registration point, and the one register-city-guide.py never owned: blog.html is
hand-written HTML, so a post can be in all five slug lists, generate four pages, appear in the
sitemap and the feed, and still be unreachable by anybody browsing the blog. That is how a post
goes missing without failing a single check.

Three edits per tree, all inside the "answers" group:

  1. the group count in the <h2>, 4 -> 5
  2. one <article class="article-card"> after the blog-showrooms card, cloned from it so the
     markup cannot drift, with the reveal delay continuing the 0,1,2 cycle
  3. one ItemList entry after position 12, and every BlogPosting position after it renumbered.
     Only ListItems whose item is a BlogPosting are touched; the breadcrumb ListItems above
     them reuse positions 1 and 2 and must not move.

Every string comes out of the answer-content JSON for that tree, never retyped, so the card
cannot disagree with the page it links to.

Idempotent.

    python .build/add-ai-search-card.py
"""
import io
import json
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(_HERE)
CONTENT = os.path.join(_HERE, "answer-content")

POST = "ai-search"
SLUG = "blog-ai-search"
AFTER = "blog-showrooms"          # the last card in the answers group
IMG = "svc-seo-2"
IMG_W, IMG_H = 1080, 1258
PUB = "2026-09-03"
DELAY = ' data-reveal-delay="1"'  # the group runs 0,1,2,0, so the fifth card is 1
BASE = "https://www.marketingpro-agency.com"
TREES = {"en": "", "it": "it", "es": "es", "sq": "sq"}


def card(c, tree):
    """One article card, in the exact shape gen-city-guide.py leaves them in blog.html."""
    up = "../" if tree else ""
    href = f"/{tree}/{SLUG}" if tree else f"/{SLUG}"
    return (
        f'<article class="article-card reveal" data-reveal{DELAY}>\n'
        f'                    <a class="article-card__link" href="{href}">\n'
        f'                      <figure class="article-card__media"><picture>\n'
        f'  <source srcset="{up}assets/img/{IMG}.webp" type="image/webp" />\n'
        f'  <img src="{up}assets/img/{IMG}.jpg" height="{IMG_H}" width="{IMG_W}" '
        f'alt="{c["hero_alt"]}" loading="lazy" decoding="async" />\n'
        f'</picture></figure>\n'
        f'                      <div class="article-card__body">\n'
        f'                        <h3 class="article-card__title">{c["h1"]}</h3>\n'
        f'                        <p class="article-card__excerpt">{c["card_excerpt"]}</p>\n'
        f'                        <p class="article-card__meta">'
        f'<time datetime="{PUB}">{c["date_display"]}</time> &middot; {c["read_time"]}</p>\n'
        f'                      </div>\n'
        f'                    </a>\n'
        f'                  </article>')


def list_item(c, tree, position):
    url = f"{BASE}/{tree}/{SLUG}" if tree else f"{BASE}/{SLUG}"
    return (
        '{\n'
        '            "@type": "ListItem",\n'
        f'            "position": {position},\n'
        '            "item": {\n'
        '              "@type": "BlogPosting",\n'
        f'              "headline": "{c["h1"]}",\n'
        f'              "url": "{url}",\n'
        f'              "image": "{BASE}/assets/img/{IMG}.jpg",\n'
        f'              "datePublished": "{PUB}",\n'
        f'              "inLanguage": "{c["lang"]}",\n'
        '              "author": {\n'
        f'                "@id": "{BASE}/about#author"\n'
        '              },\n'
        '              "publisher": {\n'
        f'                "@id": "{BASE}/#organization"\n'
        '              }\n'
        '            }\n'
        '          },')


# a BlogPosting ListItem's position line, which is what may be renumbered. The breadcrumb
# ListItems do not match, because their item is a string rather than a BlogPosting object.
POS = re.compile(r'("position": )(\d+)(,\n\s+"item": \{\n\s+"@type": "BlogPosting",)')


def patch(lang, tree):
    path = os.path.join(SITE_DIR, tree, "blog.html") if tree \
        else os.path.join(SITE_DIR, "blog.html")
    s = io.open(path, encoding="utf-8", newline="").read()
    if SLUG in s:
        print(f"  {os.path.relpath(path, SITE_DIR):20} already carries the card")
        return

    c = json.load(io.open(os.path.join(CONTENT, f"{POST}-{lang}.json"), encoding="utf-8"))
    href = f"/{tree}/{AFTER}" if tree else f"/{AFTER}"

    # 1. the card, after the one it clones its shape from
    anchor = f'href="{href}"'
    if s.count(anchor) != 1:
        raise SystemExit(f"  ! {path}: {s.count(anchor)} links to {href}, expected 1")
    i = s.index(anchor)
    end = s.index("</article>", i) + len("</article>")
    s = s[:end] + "\n              " + card(c, tree) + s[end:]

    # 2. the group count
    n_before = len(re.findall(r'class="article-card ', s))
    head = re.search(r'(<h2 class="section__title section__title--center">'
                     r'[^<]*<span class="post-group__n">)(\d+)(</span>)', s[s.index('id="answers"'):])
    if not head:
        raise SystemExit(f"  ! {path}: no post-group__n in the answers group")
    off = s.index('id="answers"')
    old = head.group(0)
    s = s[:off] + s[off:].replace(old, head.group(1) + str(int(head.group(2)) + 1) + head.group(3), 1)

    # 3. the ItemList entry, then renumber every BlogPosting position in file order
    url_after = f"{BASE}/{tree}/{AFTER}" if tree else f"{BASE}/{AFTER}"
    j = s.index(f'"url": "{url_after}"')
    close = s.index("\n          },", j) + len("\n          },")
    s = s[:close] + "\n          " + list_item(c, tree, 0) + s[close:]

    n = [0]

    def renumber(m):
        n[0] += 1
        return m.group(1) + str(n[0]) + m.group(3)

    s = POS.sub(renumber, s)

    io.open(path, "w", encoding="utf-8", newline="\n").write(s)
    print(f"  {os.path.relpath(path, SITE_DIR):20} + card, count {head.group(2)} -> "
          f"{int(head.group(2)) + 1}, {n[0]} ItemList entries renumbered "
          f"({n_before + 1} cards on the page)")


if __name__ == "__main__":
    for lang, tree in TREES.items():
        patch(lang, tree)
    print("done")
