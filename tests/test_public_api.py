from a11ylens import Issue, __version__, scan_file, scan_html, scan_path


def test_public_api_exports_scanner_and_issue_model(tmp_path):
    assert __version__ == "0.1.0"
    assert Issue is not None
    assert callable(scan_html)
    assert callable(scan_file)
    assert callable(scan_path)


def test_scan_html_public_api_returns_issue_objects():
    issues = scan_html('<html lang="en"><img src="logo.svg"></html>')

    assert len(issues) == 1
    assert isinstance(issues[0], Issue)
    assert issues[0].rule_id == "image-alt"
    assert issues[0].to_dict()["severity"] == "error"
