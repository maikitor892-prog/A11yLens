# Checks and limitations

A11yLens 0.1.0 uses static HTML parsing and simple heuristics. It does not render pages, execute JavaScript, inspect CSS visibility, or calculate the complete accessible name of every element.

## Current checks

| Rule ID | What it reports | Severity |
| --- | --- | --- |
| `html-lang` | Missing or empty `lang` on the first `html` element | Error |
| `image-alt` | An `img` element without an `alt` attribute | Error |
| `interactive-name` | An anchor or button without detectable text or naming attributes | Error |
| `form-label` | A form control without a detectable associated label or ARIA name | Error |
| `duplicate-id` | An ID value used more than once | Error |
| `aria-labelledby-reference` | An `aria-labelledby` value that references an ID not found in the document | Error |
| `label-reference` | A label's `for` attribute points to no form control | Error |
| `heading-order` | A heading level skips one or more levels | Warning |

## Important limitations

- An empty `alt` attribute is accepted because it can be correct for decorative images.
- A present `aria-label` is treated as a name; A11yLens does not judge whether its wording is useful.
- `aria-labelledby` references are checked for existing IDs, but the referenced content is not fully evaluated.
- Label detection is intentionally conservative and does not cover every HTML or ARIA naming pattern.
- Heading order is a useful navigation heuristic, not by itself proof of a WCAG failure.
- Dynamic content, shadow DOM, CSS-generated content, and runtime state are outside the scope of this static scanner.

A11yLens can export findings as SARIF 2.1.0 with source locations, rule IDs, and severity levels. This format can be consumed by compatible code-scanning systems.

A clean report means only that these specific checks did not find an issue. It does not mean that a page is accessible or WCAG-conformant.
