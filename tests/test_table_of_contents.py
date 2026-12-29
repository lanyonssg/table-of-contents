import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import table_of_contents as toc  # noqa: E402


def outline(*levels):
    """The nested lists for headings of these levels, without line breaks and links."""
    html = toc.to_html([(level, "x", str(level)) for level in levels])
    return re.sub(r"\n|</?a[^>]*>|</?nav[^>]*>", "", html)


class TableOfContentsTest(unittest.TestCase):
    def build(self, content, layout="{}"):
        page = {}
        toc._read_headings(content, page, {})
        return toc.after_render({}, page, layout.replace("{}", content), Path("a.md"))

    def test_nesting(self):
        self.assertEqual(outline(2, 3, 3, 2), "<ul><li>2<ul><li>3</li><li>3</li></ul></li><li>2</li></ul>")

    def test_skipped_levels(self):
        self.assertEqual(outline(1, 4, 2), "<ul><li>1<ul><li>4</li><li>2</li></ul></li></ul>")
        self.assertEqual(outline(3, 2, 3), "<ul><li>3</li><li>2<ul><li>3</li></ul></li></ul>")
        self.assertEqual(outline(1, 2, 3, 1), "<ul><li>1<ul><li>2<ul><li>3</li></ul></li></ul></li><li>1</li></ul>")

    def test_in_page(self):
        self.assertEqual(
            self.build(toc.MARKER + '<h2 id="q-a">Q&amp;A <em>now</em></h2>'),
            '<nav class="table-of-contents" aria-label="Table of contents">\n<ul>\n'
            '<li><a href="#q-a">Q&amp;A now</a></li>\n</ul>\n</nav>'
            '<h2 id="q-a">Q&amp;A <em>now</em></h2>',
        )

    def test_layout_headings_are_not_listed(self):
        for layout in (toc.MARKER + '<h1 id="t">T</h1>{}', '<h1 id="t">T</h1>{}' + toc.MARKER):
            result = self.build('<h2 id="a">A</h2>', layout)
            self.assertIn('href="#a"', result)
            self.assertNotIn('href="#t"', result)

    def test_no_headings(self):
        self.assertEqual(self.build(f"<p>{toc.MARKER}</p>"), "<p></p>")
        self.assertIsNone(self.build("<p></p>"))

    def test_not_headings(self):
        self.assertEqual(self.build(
            toc.MARKER + '<!--<h2 id="a">A</h2>--><script>"<h2 id=a>A</h2>"</script>'
        ).count("<li>"), 0)


if __name__ == "__main__":
    unittest.main()
