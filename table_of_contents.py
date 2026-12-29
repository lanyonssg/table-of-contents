"""Lanyon plugin: {{ table_of_contents }}, a list of links to a page's headings.

When Liquid runs, the headings in a Markdown page aren't HTML yet. So the
variable only leaves a marker, which is replaced once the page is finished.
That way it works in a page, a layout or an include.

The ids that the links point to come from the heading-ids plugin, which
_config.yml requires. It loads first, so it has run by the time _read_headings does.
"""
import re
from html import escape
from html.parser import HTMLParser

HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
MARKER = "<!-- lanyon:table_of_contents -->"
PAGE_KEY = "_table_of_contents"  # where a page's headings are kept until it is finished

_PHP = re.compile(r"<\?.*?(?:\?>|\Z)", re.DOTALL)


def register(lanyon):
    for extension in (".html", ".htm", ".xhtml", ".php"):
        lanyon.file_type(extension, _read_headings)


def register_filters(env):
    env.globals["table_of_contents"] = MARKER


def _read_headings(content, page, site):
    """Runs on the page's own content, so a layout's headings aren't listed."""
    page[PAGE_KEY] = _Headings(content).found


def after_render(site, page, rendered, path):
    if MARKER not in rendered:
        return None
    return rendered.replace(MARKER, to_html(page.get(PAGE_KEY, [])))


def to_html(headings):
    """headings is a list of (level, id, text)."""
    if not headings:
        return ""
    html = ['<nav class="table-of-contents" aria-label="Table of contents">']
    open_levels = []
    for level, id_, text in headings:
        if open_levels and level > open_levels[-1]:
            html.append("\n<ul>\n")
            open_levels.append(level)
        elif open_levels:
            html.append("</li>\n")
            # Close the deeper lists. An h2 after an h3 that had no h2 above it
            # goes in the h3's list, as there is no list further out.
            while len(open_levels) > 1 and level <= open_levels[-2]:
                open_levels.pop()
                html.append("</ul>\n</li>\n")
            open_levels[-1] = level
        else:
            html.append("\n<ul>\n")
            open_levels.append(level)
        html.append(f'<li><a href="#{escape(id_)}">{escape(text)}</a>')
    html.append("</li>\n</ul>\n" * len(open_levels) + "</nav>")
    return "".join(html)


class _Headings(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.found = []
        self._heading = None  # (level, id, [text, ...]) of the heading being read
        self._skip = None  # inside this element, nothing is a heading
        self.feed(_PHP.sub("", html))
        self.close()
        self._finish()

    def handle_starttag(self, tag, attrs):
        if self._skip:
            return
        if tag in ("script", "style", "textarea", "title"):
            self._skip = tag
        elif tag in HEADINGS:
            self._finish()
            id_ = next((value for name, value in attrs if name == "id" and value), None)
            self._heading = (int(tag[1]), id_, [])
        elif tag == "br":
            self.handle_data(" ")

    def handle_endtag(self, tag):
        if tag == self._skip:
            self._skip = None
        elif tag in HEADINGS and not self._skip:
            self._finish()

    def handle_data(self, data):
        if self._heading and not self._skip:
            self._heading[2].append(data)

    def _finish(self):
        if self._heading:
            level, id_, parts = self._heading
            text = " ".join("".join(parts).split())
            if id_ and text:
                self.found.append((level, id_, text))
        self._heading = None
