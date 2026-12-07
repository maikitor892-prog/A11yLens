"""Static HTML scanner. This is a heuristic checker, not a WCAG validator."""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from .models import Issue

_VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
_FORM_CONTROLS = {"input", "select", "textarea"}
_HEADING_TAGS = {f"h{level}" for level in range(1, 7)}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str | None]
    line: int
    children: list["Node | str"] = field(default_factory=list)


class _TreeParser(HTMLParser):
    """Build a small tolerant tree so checks can inspect nested text and labels."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, 1)
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag.lower(), dict(attrs), self.getpos()[0])
        self.stack[-1].children.append(node)
        if node.tag not in _VOID_TAGS:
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


def _text_content(node: Node) -> str:
    """Return visible text plus alternative text from descendant images."""
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        else:
            parts.append(_text_content(child))
            if child.tag == "img" and child.attrs.get("alt"):
                parts.append(str(child.attrs["alt"]))
    return " ".join(" ".join(parts).split())


def _has_name(node: Node, ids: set[str]) -> bool:
    aria_label = str(node.attrs.get("aria-label") or "").strip()
    if aria_label:
        return True

    labelledby = str(node.attrs.get("aria-labelledby") or "").split()
    if labelledby and all(reference in ids for reference in labelledby):
        return True

    return bool(_text_content(node).strip())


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
    issues: list[Issue] = []

    def add(rule: str, message: str, line: int, severity: str = "error") -> None:
        issues.append(Issue(rule, message, filename, max(1, line), severity))

    html_nodes = [node for node in nodes if node.tag == "html"]
    if not html_nodes or not str(html_nodes[0].attrs.get("lang") or "").strip():
        add("html-lang", "The html element is missing a non-empty lang attribute.", 1)

    ids = {str(node.attrs["id"]).strip() for node in nodes
           if str(node.attrs.get("id") or "").strip()}
    seen_ids: set[str] = set()

    for node in nodes:
        element_id = str(node.attrs.get("id") or "").strip()
        if element_id:
            if element_id in seen_ids:
                add("duplicate-id", f'Duplicate id "{element_id}".', node.line)
            else:
                seen_ids.add(element_id)

        if node.tag == "img" and "alt" not in node.attrs:
            add("image-alt", "Image is missing an alt attribute.", node.line)

        if node.tag in {"a", "button"} and not _has_name(node, ids):
            add("interactive-name", f"<{node.tag}> has no detectable accessible name.", node.line)

        labelledby = str(node.attrs.get("aria-labelledby") or "").split()
        missing_references = [reference for reference in labelledby if reference not in ids]
        if missing_references:
            add(
                "aria-labelledby-reference",
                "aria-labelledby references missing id(s): " + ", ".join(missing_references) + ".",
                node.line,
            )

        if node.tag == "label":
            target_id = str(node.attrs.get("for") or "").strip()
            if target_id and not any(
                control.tag in _FORM_CONTROLS
                and str(control.attrs.get("id") or "").strip() == target_id
                for control in nodes
            ):
                add("label-reference", f'Label points to missing form control id "{target_id}".', node.line)

        if node.tag in _FORM_CONTROLS:
            input_type = str(node.attrs.get("type") or "").lower()
            if node.tag == "input" and input_type in {"hidden", "submit", "button", "reset"}:
                continue
            control_id = str(node.attrs.get("id") or "").strip()
            has_explicit_label = bool(control_id) and any(
                label.tag == "label" and str(label.attrs.get("for") or "").strip() == control_id
                for label in nodes
            )
            has_wrapping_label = any(
                label.tag == "label" and _contains(label, node)
                for label in nodes
            )
            has_aria = bool(str(node.attrs.get("aria-label") or "").strip())
            labelledby = str(node.attrs.get("aria-labelledby") or "").split()
            has_aria = has_aria or bool(labelledby and all(ref in ids for ref in labelledby))
            if not (has_explicit_label or has_wrapping_label or has_aria):
                add("form-label", f"<{node.tag}> has no detectable label.", node.line)

    previous_heading_level: int | None = None
    for heading in (node for node in nodes if node.tag in _HEADING_TAGS):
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
