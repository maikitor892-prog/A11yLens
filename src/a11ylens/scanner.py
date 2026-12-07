"""Static HTML accessibility checks.

The scanner deliberately uses conservative heuristics. It does not render HTML,
execute JavaScript, or implement the complete Accessible Name and Description
Computation specification.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re

from .models import Issue

_VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
_FORM_CONTROLS = {"input", "select", "textarea"}
_HEADING_TAGS = {f"h{level}" for level in range(1, 7)}
_NON_TEXT_TAGS = {"script", "style", "template", "noscript"}
_WHITESPACE = re.compile(r"\s+")
_P_CLOSING_TAGS = {
    "address", "article", "aside", "blockquote", "div", "dl", "fieldset",
    "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header",
    "hr", "main", "nav", "ol", "p", "pre", "section", "table", "ul",
}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str | None]
    line: int
    children: list[Node | str] = field(default_factory=list)


class _TreeParser(HTMLParser):
    """Build a small tolerant tree while retaining source line numbers."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, 1)
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()

        # A new block-level element implicitly closes an open paragraph.
        if tag in _P_CLOSING_TAGS:
            for index in range(len(self.stack) - 1, 0, -1):
                if self.stack[index].tag == "p":
                    del self.stack[index:]
                    break

        # HTML implicitly closes these elements when another of the same kind starts.
        if tag in {"li", "dt", "dd", "option", "tr", "th", "td"}:
            for index in range(len(self.stack) - 1, 0, -1):
                if self.stack[index].tag == tag:
                    del self.stack[index:]
                    break

        node = Node(tag, dict(attrs), self.getpos()[0])
        self.stack[-1].children.append(node)
        if tag not in _VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag.lower(), dict(attrs), self.getpos()[0])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if data:
            self.stack[-1].children.append(data)


def _walk(node: Node):
    for child in node.children:
        if isinstance(child, Node):
            yield child
            yield from _walk(child)


def _normalise(value: str | None) -> str:
    return _WHITESPACE.sub(" ", value or "").strip()


def _is_hidden(node: Node) -> bool:
    if "hidden" in node.attrs or _normalise(node.attrs.get("aria-hidden")).lower() == "true":
        return True
    if node.tag == "input" and _normalise(node.attrs.get("type")).lower() == "hidden":
        return True

    # Parse declarations rather than searching substrings (e.g. display:noneish).
    style = node.attrs.get("style") or ""
    for declaration in style.split(";"):
        if ":" not in declaration:
            continue
        property_name, value = declaration.split(":", 1)
        property_name = property_name.strip().lower()
        value = value.split("!important", 1)[0].strip().lower()
        if property_name == "display" and value == "none":
            return True
        if property_name == "visibility" and value in {"hidden", "collapse"}:
            return True
    return False


def _text_content(node: Node) -> str:
    """Get a useful text alternative from descendants and image alt text."""
    if _is_hidden(node):
        return ""
    if node.tag in _NON_TEXT_TAGS:
        return ""

    parts: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
            continue
        if child.tag in _NON_TEXT_TAGS:
            continue
        if _is_hidden(child):
            continue
        if child.tag == "img":
            parts.append(_normalise(child.attrs.get("alt")))
        elif child.tag == "svg":
            title = next((item for item in child.children
                          if isinstance(item, Node) and item.tag == "title"), None)
            if title is not None:
                parts.append(_text_content(title))
            else:
                parts.append(_text_content(child))
        else:
            parts.append(_text_content(child))
    return _normalise(" ".join(parts))


def _accessible_name(
    node: Node,
    id_map: dict[str, Node],
    visited: frozenset[str] = frozenset(),
) -> str:
    """Approximate common HTML/ARIA naming patterns without claiming full spec support."""
    element_id = _normalise(node.attrs.get("id"))
    if element_id and element_id in visited:
        return ""
    next_visited = visited | ({element_id} if element_id else set())

    labelledby = _normalise(node.attrs.get("aria-labelledby")).split()
    if labelledby:
        referenced = [
            _accessible_name(id_map[reference], id_map, frozenset(next_visited))
            if reference in id_map else ""
            for reference in labelledby
        ]
        name = _normalise(" ".join(referenced))
        if name:
            return name

    aria_label = _normalise(node.attrs.get("aria-label"))
    if aria_label:
        return aria_label

    if node.tag == "img":
        return _normalise(node.attrs.get("alt"))

    if node.tag == "input":
        input_type = _normalise(node.attrs.get("type")).lower()
        if input_type in {"button", "submit", "reset"}:
            return _normalise(node.attrs.get("value"))
        if input_type == "image":
            return _normalise(node.attrs.get("alt"))

    text = _text_content(node)
    if text:
        return text
    return _normalise(node.attrs.get("title"))


def _is_hidden_in_tree(node: Node, parents: dict[int, Node]) -> bool:
    current: Node | None = node
    while current is not None:
        if _is_hidden(current):
            return True
        current = parents.get(id(current))
    return False


def _contains(parent: Node, target: Node) -> bool:
    for child in parent.children:
        if child is target:
            return True
        if isinstance(child, Node) and _contains(child, target):
            return True
    return False


def scan_html(source: str, filename: str = "<string>") -> list[Issue]:
    """Scan an HTML string and return detected issues in source order."""
    parser = _TreeParser()
    parser.feed(source)
    parser.close()
    nodes = list(_walk(parser.root))
    parents: dict[int, Node] = {}

    def record_parents(parent: Node) -> None:
        for child in parent.children:
            if isinstance(child, Node):
                parents[id(child)] = parent
                record_parents(child)

    record_parents(parser.root)
    issues: list[Issue] = []

    def add(rule: str, message: str, line: int, severity: str = "error") -> None:
        issues.append(Issue(rule, message, filename, max(1, line), severity))

    html_nodes = [node for node in nodes if node.tag == "html"]
    if not html_nodes or not _normalise(html_nodes[0].attrs.get("lang")):
        add("html-lang", "The html element is missing a non-empty lang attribute.", 1)

    ids: set[str] = set()
    id_map: dict[str, Node] = {}
    seen_ids: set[str] = set()
    for node in nodes:
        element_id = _normalise(node.attrs.get("id"))
        if element_id:
            if element_id in seen_ids:
                add("duplicate-id", f'Duplicate id "{element_id}".', node.line)
            else:
                seen_ids.add(element_id)
                id_map[element_id] = node
                ids.add(element_id)

    for node in nodes:
        hidden = _is_hidden_in_tree(node, parents)

        if node.tag == "img" and not hidden and "alt" not in node.attrs:
            add("image-alt", "Image is missing an alt attribute.", node.line)

        if node.tag == "input" and _normalise(node.attrs.get("type")).lower() == "image":
            if not hidden and "alt" not in node.attrs:
                add("image-alt", "Image submit control is missing an alt attribute.", node.line)
            elif not hidden and not _accessible_name(node, id_map):
                add("interactive-name", "Image submit control has no detectable accessible name.", node.line)

        if node.tag == "area" and "href" in node.attrs and not hidden:
            if not _normalise(node.attrs.get("alt")):
                add("area-alt", "Linked image-map area is missing a non-empty alt attribute.", node.line)

        if node.tag == "iframe" and not hidden:
            if not _normalise(node.attrs.get("title")):
                add("iframe-title", "Iframe is missing a non-empty title attribute.", node.line)

        is_link = node.tag == "a" and "href" in node.attrs
        if (is_link or node.tag == "button") and not hidden and not _accessible_name(node, id_map):
            add("interactive-name", f"<{node.tag}> has no detectable accessible name.", node.line)

        if node.tag == "input":
            input_type = _normalise(node.attrs.get("type")).lower()
            if input_type in {"button", "submit", "reset"} and not hidden:
                if not _accessible_name(node, id_map):
                    add("interactive-name", f'<input type="{input_type}"> has no detectable accessible name.', node.line)

        labelledby = _normalise(node.attrs.get("aria-labelledby")).split()
        missing_references = [reference for reference in labelledby if reference not in ids]
        if missing_references:
            add(
                "aria-labelledby-reference",
                "aria-labelledby references missing id(s): " + ", ".join(missing_references) + ".",
                node.line,
            )

        if node.tag == "label":
            target_id = _normalise(node.attrs.get("for"))
            if target_id and not any(
                control.tag in _FORM_CONTROLS
                and _normalise(control.attrs.get("id")) == target_id
                for control in nodes
            ):
                add("label-reference", f'Label points to missing form control id "{target_id}".', node.line)

        if node.tag in _FORM_CONTROLS and not hidden:
            input_type = _normalise(node.attrs.get("type")).lower()
            if node.tag == "input" and input_type in {
                "hidden", "submit", "button", "reset", "image"
            }:
                continue
            control_id = _normalise(node.attrs.get("id"))
            has_explicit_label = bool(control_id) and any(
                label.tag == "label"
                and _normalise(label.attrs.get("for")) == control_id
                and not _is_hidden_in_tree(label, parents)
                and bool(_accessible_name(label, id_map))
                for label in nodes
            )
            has_wrapping_label = any(
                label.tag == "label"
                and not _is_hidden_in_tree(label, parents)
                and _contains(label, node)
                and bool(_accessible_name(label, id_map))
                for label in nodes
            )
            has_aria = bool(_normalise(node.attrs.get("aria-label"))) or bool(
                _accessible_name(node, id_map)
                and _normalise(node.attrs.get("aria-labelledby"))
            )
            if not (has_explicit_label or has_wrapping_label or has_aria):
                add("form-label", f"<{node.tag}> has no detectable label.", node.line)

    previous_heading_level: int | None = None
    for heading in (node for node in nodes if node.tag in _HEADING_TAGS):
        if _is_hidden_in_tree(heading, parents):
            continue
        level = int(heading.tag[1])
        if previous_heading_level is not None and level > previous_heading_level + 1:
            add(
                "heading-order",
                f"Heading level jumps from h{previous_heading_level} to h{level}.",
                heading.line,
                "warning",
            )
        previous_heading_level = level

    return issues


def scan_file(path: Path) -> list[Issue]:
    """Read and scan a UTF-8 HTML file."""
    try:
        source = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        source = path.read_text(encoding="utf-8", errors="replace")
    return scan_html(source, str(path))


def scan_path(path: Path) -> list[Issue]:
    """Scan a single file or all .html/.htm files below a directory."""
    if path.is_file():
        return scan_file(path)
    files = sorted([*path.rglob("*.html"), *path.rglob("*.htm")])
    issues: list[Issue] = []
    for file in files:
        issues.extend(scan_file(file))
    return issues
