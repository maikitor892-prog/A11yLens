import json

from a11ylens.cli import main


def test_json_output_is_valid(tmp_path):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en"><img src="x.png"></html>', encoding="utf-8")
    output = tmp_path / "report.json"

    result = main([str(html), "--format", "json", "--output", str(output)])

    assert result == 1
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data[0]["rule_id"] == "image-alt"


def test_clean_file_returns_zero(tmp_path):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en"><h1>Hello</h1></html>', encoding="utf-8")

    assert main([str(html), "--quiet"]) == 0


def test_missing_path_returns_two(tmp_path):
    assert main([str(tmp_path / "missing.html")]) == 2



def test_sarif_output_has_schema_and_locations(tmp_path):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en"><img src="missing-alt.png"></html>', encoding="utf-8")
    output = tmp_path / "report.sarif"

    result = main([str(html), "--format", "sarif", "--output", str(output)])

    report = json.loads(output.read_text(encoding="utf-8"))
    assert result == 1
    assert report["version"] == "2.1.0"
    assert report["runs"][0]["tool"]["driver"]["name"] == "A11yLens"
    assert report["runs"][0]["results"][0]["ruleId"] == "image-alt"
    assert report["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"]["startLine"] == 1


def test_sarif_clean_file_returns_zero(tmp_path):
    html = tmp_path / "clean.html"
    html.write_text('<html lang="en"><h1>Hello</h1></html>', encoding="utf-8")

    assert main([str(html), "--format", "sarif", "--quiet"]) == 0


def test_text_output_includes_rule_and_location(tmp_path, capsys):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en">\\n<img src="x.png">\\n</html>', encoding="utf-8")

    result = main([str(html)])

    output = capsys.readouterr().out
    assert result == 1
    assert "image-alt" in output
    assert ":2:" in output


def test_quiet_mode_suppresses_output(tmp_path, capsys):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en"><img src="x.png"></html>', encoding="utf-8")

    result = main([str(html), "--quiet"])

    assert result == 1
    assert capsys.readouterr().out == ""


def test_warning_only_report_returns_zero(tmp_path):
    html = tmp_path / "page.html"
    html.write_text(
        '<html lang="en"><h1>Title</h1><h3>Section</h3></html>',
        encoding="utf-8",
    )

    assert main([str(html), "--quiet"]) == 0


def test_sarif_clean_report_contains_empty_results(tmp_path):
    html = tmp_path / "clean.html"
    html.write_text('<html lang="en"><h1>Hello</h1></html>', encoding="utf-8")
    output = tmp_path / "report.sarif"

    result = main([str(html), "--format", "sarif", "--output", str(output)])

    report = json.loads(output.read_text(encoding="utf-8"))
    assert result == 0
    assert report["runs"][0]["results"] == []


def test_report_write_error_returns_two(tmp_path, capsys):
    html = tmp_path / "page.html"
    html.write_text('<html lang="en"><h1>Hello</h1></html>', encoding="utf-8")

    result = main([str(html), "--output", str(tmp_path)])

    assert result == 2
    assert "could not write report" in capsys.readouterr().err
