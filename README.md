# table-of-contents

Provides a table of contents for a page, summarizing a page's headers, in a
[Lanyon](https://github.com/lanyonssg/lanyon) site. To use it, add it to your
site's `_config.yml`:

```yaml
plugins:
  - https://github.com/lanyonssg/table-of-contents.git
```

Then put this where the table of contents should go:

```liquid
{{ table_of_contents }}
```

It works in a page, a layout or an include, before or after the headings. In
Markdown, give it a line of its own with a blank line before and after.

The links need headings to have an `id`, so this plugin requires
[heading-ids](https://github.com/lanyonssg/heading-ids). Lanyon loads that for
you.

## What is listed

Every `h1` to `h6` in the page's own content, nested by level. Headings that
come from the layout, such as a page title or a sidebar, are left out. A page
without headings gets nothing.

`{% if table_of_contents %}` is always true, because Lanyon fills in the table
once the page is finished. To hide an element around it on pages without
headings, use the CSS `:empty` selector.

## Styling

The HTML is a list inside a `nav`:

```html
<nav class="table-of-contents" aria-label="Table of contents">
<ul>
<li><a href="#setup">Setup</a>
<ul>
<li><a href="#requirements">Requirements</a></li>
</ul>
</li>
</ul>
</nav>
```

For example, to list only two levels:

```css
.table-of-contents ul ul ul { display: none; }
```

## Tests

```
python3 -m unittest discover tests
```
