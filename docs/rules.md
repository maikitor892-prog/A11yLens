# Checks and limitations

A11yLens uses static HTML parsing and heuristic checks. It does not render pages,
execute JavaScript, inspect computed CSS, or implement the complete Accessible
Name and Description Computation specification.

## Current checks

| Rule ID | What it reports | Severity |
| --- | --- | --- |
| `html-lang` | Missing or empty `lang` on the first `html` element | Error |
| `image-alt` | A visible `img` or image submit control without an `alt` attribute | Error |
| `area-alt` | A linked image-map `area` without non-empty alternative text | Error |
| `iframe-title` | A visible `iframe` without a non-empty `title` attribute | Error |
| `interactive-name` | A visible link or button without a detectable name; common input button types and image submit controls are also checked | Error |
| `form-label` | A visible input, select, or textarea without a detectable label | Error |
| `duplicate-id` | An ID value used more than once | Error |
| `aria-labelledby-reference` | An `aria-labelledby` value that references an ID not found in the document | Error |
| `label-reference` | A label's `for` attribute points to no form control | Error |
| `heading-order` | A visible heading skips one or more levels | Warning |

## Name and label heuristics

The scanner recognises several common naming patterns:

- Text inside links and buttons, including alternative text from descendant images.
- Non-empty `aria-label` and resolvable `aria-labelledby` references.
- The `title` attribute as a fallback for links and buttons.
- `value` text on submit, reset, and button input controls.
- Explicit `label[for]` and wrapping `label` elements for form controls.
- Hidden descendants are excluded from ordinary descendant text extraction.

These checks are intentionally approximate. For example, the scanner does not
fully evaluate CSS visibility, accessible-name precedence in every ARIA edge
case, labelable custom elements, or every browser-specific HTML parsing rule.

## Important limitations

- An empty `alt` attribute is accepted for ordinary images because it can be correct for decorative images. Linked image-map areas require non-empty `alt` text, and image submit controls require a detectable name.
- A present `aria-label` is treated as a name; A11yLens does not judge whether its wording is useful.
- `aria-labelledby` references are checked for existing IDs and common referenced text, but the complete ARIA naming algorithm is not implemented.
- Hidden-state detection recognises the `hidden` attribute, `aria-hidden="true"`,
  hidden input types, and inline `display:none` / `visibility:hidden` declarations.
  It follows these markers through ancestors, but cannot determine computed CSS visibility.
- Hidden images are excluded from missing-alt findings when the scanner can detect their hidden state.
- Label detection is intentionally conservative and does not cover every HTML or ARIA naming pattern.
- Heading order is a navigation heuristic, not by itself proof of a WCAG failure.
- Dynamic content inside embedded frames, shadow DOM, CSS-generated content, and runtime state are outside the scope of this static scanner. The iframe rule checks only the embedding element's title attribute.
- Malformed HTML is parsed tolerantly, but the parser is not a full browser HTML parser. It handles a limited set of implicit paragraph closures.

A11yLens can export findings as SARIF 2.1.0 with source locations, rule IDs,
and severity levels. This format can be consumed by compatible code-scanning
systems.

A clean report means only that these specific checks did not find an issue.
It does not mean that a page is accessible or WCAG-conformant. Always combine
static checks with manual review, keyboard testing, and assistive-technology
testing.
