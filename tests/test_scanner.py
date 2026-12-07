from a11ylens.scanner import _normalise, scan_html, scan_path


def rule_ids(html: str) -> list[str]:
    return [issue.rule_id for issue in scan_html(html)]


def test_missing_image_alt_is_reported():
    assert "image-alt" in rule_ids('<html lang="en"><img src="photo.png"></html>')


def test_empty_alt_is_allowed_for_decorative_image():
    assert "image-alt" not in rule_ids('<html lang="en"><img src="divider.png" alt=""></html>')


def test_image_alt_names_link():
    assert "interactive-name" not in rule_ids(
        '<html lang="en"><a href="/"><img src="logo.png" alt="Home"></a></html>'
    )


def test_button_without_name_is_reported():
    assert "interactive-name" in rule_ids('<html lang="en"><button></button></html>')


def test_aria_label_names_button():
    assert "interactive-name" not in rule_ids(
        '<html lang="en"><button aria-label="Close"></button></html>'
    )


def test_form_control_requires_label():
    assert "form-label" in rule_ids('<html lang="en"><input id="email"></html>')


def test_explicit_label_is_accepted():
    assert "form-label" not in rule_ids(
        '<html lang="en"><label for="email">Email</label><input id="email">'
    )


def test_wrapping_label_is_accepted():
    assert "form-label" not in rule_ids(
        '<html lang="en"><label>Email <input></label></html>'
    )


def test_duplicate_id_reports_second_occurrence_line():
    issues = scan_html('<html lang="en">\n<div id="x"></div>\n<p id="x"></p>\n</html>')
    duplicate = next(issue for issue in issues if issue.rule_id == "duplicate-id")
    assert duplicate.line == 3


def test_missing_language_is_reported():
    assert "html-lang" in rule_ids("<html><body>Hello</body></html>")


def test_heading_jump_is_warning():
    issues = scan_html('<html lang="en"><h1>Title</h1><h3>Section</h3></html>')
    heading = next(issue for issue in issues if issue.rule_id == "heading-order")
    assert heading.severity == "warning"


def test_normal_heading_sequence_is_accepted():
    assert "heading-order" not in rule_ids(
        '<html lang="en"><h1>Title</h1><h2>Section</h2><h3>Detail</h3></html>'
    )


def test_aria_labelledby_with_existing_id_is_accepted():
    issues = scan_html(
        '<html lang="en"><span id="close">Close</span>'
        '<button aria-labelledby="close"></button></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]
    assert "aria-labelledby-reference" not in [issue.rule_id for issue in issues]


def test_aria_labelledby_missing_id_is_reported():
    issues = scan_html('<html lang="en"><button aria-labelledby="missing"></button></html>')
    assert "interactive-name" in [issue.rule_id for issue in issues]
    assert "aria-labelledby-reference" in [issue.rule_id for issue in issues]


def test_label_with_missing_target_is_reported():
    issues = scan_html('<html lang="en"><label for="unknown">Email</label></html>')
    assert "label-reference" in [issue.rule_id for issue in issues]


def test_hidden_descendant_does_not_name_button():
    issues = scan_html(
        '<html lang="en"><button><span hidden>Close</span></button></html>'
    )
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_title_fallback_names_link():
    issues = scan_html('<html lang="en"><a href="/" title="Home"></a></html>')
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_aria_labelledby_resolves_referenced_text():
    issues = scan_html(
        '<html lang="en"><span id="label">Save changes</span>'
        '<button aria-labelledby="label"></button></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_aria_labelledby_supports_multiple_references():
    issues = scan_html(
        '<html lang="en"><span id="first">Save</span>'
        '<span id="second">changes</span>'
        '<button aria-labelledby="first second"></button></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_aria_labelledby_cycle_does_not_crash_or_create_name():
    issues = scan_html(
        '<html lang="en"><span id="label" aria-labelledby="button"></span>'
        '<button id="button" aria-labelledby="label"></button></html>'
    )
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_empty_explicit_label_is_not_accepted():
    issues = scan_html(
        '<html lang="en"><label for="email"></label><input id="email">'
    )
    assert "form-label" in [issue.rule_id for issue in issues]


def test_aria_labelledby_can_label_form_control():
    issues = scan_html(
        '<html lang="en"><span id="email-label">Email</span>'
        '<input aria-labelledby="email-label"></html>'
    )
    assert "form-label" not in [issue.rule_id for issue in issues]


def test_input_submit_uses_value_as_accessible_name():
    issues = scan_html(
        '<html lang="en"><input type="submit" value="Send"></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_input_submit_without_value_is_reported():
    issues = scan_html('<html lang="en"><input type="submit">')
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_image_input_requires_alt():
    issues = scan_html('<html lang="en"><input type="image" src="send.png">')
    assert "image-alt" in [issue.rule_id for issue in issues]


def test_hidden_heading_is_ignored_for_heading_order():
    issues = scan_html(
        '<html lang="en"><h1>Title</h1><h3 hidden>Hidden</h3><h2>Section</h2></html>'
    )
    assert "heading-order" not in [issue.rule_id for issue in issues]


def test_hidden_button_is_not_reported():
    issues = scan_html('<html lang="en"><button hidden></button></html>')
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_scan_path_recurses_into_html_and_htm_files(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()
    (tmp_path / "index.html").write_text(
        '<html lang="en"><img src="one.png"></html>', encoding="utf-8"
    )
    (nested / "page.htm").write_text(
        '<html lang="en"><button></button></html>', encoding="utf-8"
    )
    (nested / "ignored.txt").write_text("not HTML", encoding="utf-8")

    issues = scan_path(tmp_path)

    assert {issue.rule_id for issue in issues} == {"image-alt", "interactive-name"}
    assert len({issue.file for issue in issues}) == 2


def test_scan_path_returns_no_findings_for_empty_directory(tmp_path):
    assert scan_path(tmp_path) == []


def test_hidden_ancestor_button_is_not_reported():
    issues = scan_html(
        '<html lang="en"><div aria-hidden="true"><button></button></div></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_anchor_without_href_is_not_treated_as_link():
    issues = scan_html('<html lang="en"><a></a></html>')
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_empty_href_anchor_is_still_checked_as_link():
    issues = scan_html('<html lang="en"><a href=""></a></html>')
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_hidden_image_does_not_need_accessible_alt():
    issues = scan_html(
        '<html lang="en"><div hidden><img src="decorative.png"></div></html>'
    )
    assert "image-alt" not in [issue.rule_id for issue in issues]


def test_image_hidden_by_inline_style_is_ignored():
    issues = scan_html(
        '<html lang="en"><img src="hidden.png" style="color:red; display: none !important"></html>'
    )
    assert "image-alt" not in [issue.rule_id for issue in issues]


def test_style_substring_is_not_mistaken_for_hidden_state():
    issues = scan_html(
        '<html lang="en"><img src="visible.png" style="display:noneish"></html>'
    )
    assert "image-alt" in [issue.rule_id for issue in issues]


def test_block_element_implicitly_closes_paragraph():
    issues = scan_html(
        '<html lang="en"><p>Text<div><img src="missing-alt.png"></div></html>'
    )
    image = next(issue for issue in issues if issue.rule_id == "image-alt")
    assert image.line == 1


def test_whitespace_is_collapsed_in_accessible_names():
    issues = scan_html(
        '<html lang="en"><button>Save   changes</button></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_line_numbers_are_preserved_for_multiline_html():
    issues = scan_html(
        '<html lang="en">\n\n<img src="missing-alt.png">\n</html>'
    )
    image = next(issue for issue in issues if issue.rule_id == "image-alt")
    assert image.line == 3


def test_script_and_style_text_do_not_name_a_button():
    issues = scan_html(
        '<html lang="en"><button><script>doSomething()</script>'
        '<style>.hidden { display:none }</style></button></html>'
    )
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_svg_title_can_name_a_button():
    issues = scan_html(
        '<html lang="en"><button><svg><title>Close</title></svg></button></html>'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_hidden_input_is_not_reported_as_unlabelled():
    issues = scan_html('<html lang="en"><input type="hidden" name="token"></html>')
    assert "form-label" not in [issue.rule_id for issue in issues]


def test_image_submit_control_with_empty_alt_is_reported():
    issues = scan_html(
        '<html lang="en"><input type="image" src="send.png" alt=""></html>'
    )
    assert "interactive-name" in [issue.rule_id for issue in issues]


def test_image_submit_control_with_aria_label_is_accepted():
    issues = scan_html(
        '<html lang="en"><input type="image" src="send.png" alt="" aria-label="Send form">'
    )
    assert "interactive-name" not in [issue.rule_id for issue in issues]


def test_linked_area_requires_non_empty_alt():
    issues = scan_html(
        '<html lang="en"><map name="products"><area href="/item" alt=""></map></html>'
    )
    assert "area-alt" in [issue.rule_id for issue in issues]


def test_linked_area_with_alt_is_accepted():
    issues = scan_html(
        '<html lang="en"><map name="products"><area href="/item" alt="Product"></map></html>'
    )
    assert "area-alt" not in [issue.rule_id for issue in issues]


def test_iframe_requires_non_empty_title():
    issues = scan_html('<html lang="en"><iframe src="/embed"></iframe></html>')
    assert "iframe-title" in [issue.rule_id for issue in issues]


def test_iframe_with_title_is_accepted():
    issues = scan_html(
        '<html lang="en"><iframe src="/embed" title="Product video"></iframe></html>'
    )
    assert "iframe-title" not in [issue.rule_id for issue in issues]


def test_normalise_collapses_whitespace():
    assert _normalise("  Save  \\n  changes  ") == "Save changes"
