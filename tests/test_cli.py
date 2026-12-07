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
