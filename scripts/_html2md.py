"""A small HTML to Markdown converter for the importers (standard library only)."""
from html.parser import HTMLParser
import re


class _H2M(HTMLParser):
    BLOCK = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "figure", "figcaption", "pre", "div", "section"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.href, self.list, self.pre, self.skip = [], [], [], 0, 0

    def w(self, s):
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "head"):
            self.skip += 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.w("\n\n" + "#" * max(2, int(tag[1])) + " ")
        elif tag == "p":
            self.w("\n\n")
        elif tag == "br":
            self.w("  \n")
        elif tag in ("strong", "b"):
            self.w("**")
        elif tag in ("em", "i"):
            self.w("*")
        elif tag == "a":
            self.href.append(a.get("href") or "")
            self.w("[")
        elif tag == "img":
            self.w(f"\n\n![{a.get('alt') or ''}]({a.get('src') or ''})\n\n")
        elif tag == "blockquote":
            self.w("\n\n> ")
        elif tag in ("ul", "ol"):
            self.list.append([tag, 0])
        elif tag == "li":
            kind = self.list[-1] if self.list else ["ul", 0]
            kind[1] += 1
            self.w("\n" + ("- " if kind[0] == "ul" else f"{kind[1]}. "))
        elif tag == "pre":
            self.pre += 1
            self.w("\n\n```\n")
        elif tag == "code" and not self.pre:
            self.w("`")
        elif tag == "figcaption":
            self.w("\n\n*")
        elif tag == "hr":
            self.w("\n\n---\n\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head"):
            self.skip = max(0, self.skip - 1)
        elif tag in ("strong", "b"):
            self.w("**")
        elif tag in ("em", "i"):
            self.w("*")
        elif tag == "a":
            self.w(f"]({self.href.pop() if self.href else ''})")
        elif tag in ("ul", "ol"):
            if self.list:
                self.list.pop()
            self.w("\n")
        elif tag == "pre":
            self.pre -= 1
            self.w("\n```\n\n")
        elif tag == "code" and not self.pre:
            self.w("`")
        elif tag == "figcaption":
            self.w("*\n\n")
        elif tag in self.BLOCK:
            self.w("\n\n")

    def handle_data(self, data):
        if self.skip:
            return
        self.w(data if self.pre else re.sub(r"\s+", " ", data))


def html_to_md(html):
    p = _H2M()
    p.feed(html)
    md = "".join(p.out)
    md = md.replace("****", "")
    md = re.sub(r"\[\]\([^)]*\)", "", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"
