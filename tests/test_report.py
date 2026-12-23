"""HTML reports: self-contained markup, escaping, filters and determinism."""

from __future__ import annotations

import re

import pytest

from csv_surgeon.cli import main
from csv_surgeon.lint import lint
from csv_surgeon.profile import profile
from csv_surgeon.report import render_lint_html, render_profile_html


def run(capsys, argv):
    code = main(argv)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


# --------------------------------------------------------------------------- lint


def test_lint_html_is_one_self_contained_document(messy_csv):
    doc = render_lint_html(lint(str(messy_csv)))
    assert doc.startswith("<!doctype html>")
    assert "<style>" in doc and "<script>" in doc
    assert "<link" not in doc
    assert "http://" not in doc and "https://" not in doc
    assert "csv-surgeon" in doc
    assert "examples" in doc  # the file path is shown


def test_lint_html_lists_every_finding_with_its_severity(messy_csv):
    report = lint(str(messy_csv))
    doc = render_lint_html(report)
    assert doc.count('<li class="finding') == len(report.findings)
    for sev in ("error", "warn", "info"):
        assert doc.count(f'class="finding sev-{sev}"') == len(report.by_severity(sev))
    for finding in report.findings:
        assert finding.code in doc


def test_lint_html_exposes_filter_controls(messy_csv):
    doc = render_lint_html(lint(str(messy_csv)))
    for value in ("all", "error", "warn", "info"):
        assert f'data-filter="{value}"' in doc
    assert 'id="q"' in doc
    assert 'id="fixable"' in doc
    assert 'id="shown"' in doc


def test_lint_html_marks_fixable_findings(messy_csv):
    report = lint(str(messy_csv))
    doc = render_lint_html(report)
    fixable = sum(1 for f in report.findings if f.fixable)
    assert doc.count('data-fixable="1"') == fixable
    assert "FIXABLE" in doc
    assert "next step" in doc


def test_lint_html_clean_file_shows_clean_state(clean_csv):
    doc = render_lint_html(lint(str(clean_csv)))
    assert "Clean file" in doc
    assert "0 findings, 0 instances" in doc
    assert 'data-filter="error"' not in doc


def test_lint_html_escapes_markup_from_the_file(write_csv):
    path = write_csv("markup.csv", b"<b>id</b>;name\n 2; <script>alert(1)</script>\n")
    doc = render_lint_html(lint(str(path)))
    assert "<b>id</b>" not in doc
    assert "<script>alert" not in doc
    assert "&lt;b&gt;id&lt;/b&gt;" in doc


def test_lint_html_escapes_quotes_in_attributes(write_csv):
    path = write_csv("quote.csv", b'a"b;col\n1; "x\n2;y\n')
    doc = render_lint_html(lint(str(path)))
    assert 'data-search="' in doc
    # A raw double quote inside a double-quoted attribute would end it early.
    for match in re.finditer(r'data-search="([^"]*)"', doc):
        assert "&quot;" not in match.group(1)


def test_lint_html_is_deterministic(messy_csv):
    path = str(messy_csv)
    assert render_lint_html(lint(path)) == render_lint_html(lint(path))


def test_lint_html_keeps_example_values(messy_csv):
    doc = render_lint_html(lint(str(messy_csv)))
    assert "Acme Corp" in doc
    assert "columns 5 and 6 are both" in doc


def test_lint_html_counts_match_the_report(messy_csv):
    report = lint(str(messy_csv))
    doc = render_lint_html(report)
    counts = report.counts()
    assert f'<span class="num">{counts["error"]}</span>' in doc
    assert f'<span class="num">{counts["warn"]}</span>' in doc
    assert f'<span class="num">{counts["info"]}</span>' in doc
    assert f'<span class="num">{counts["instances"]}</span>' in doc


# ------------------------------------------------------------------------ profile


def test_profile_html_lists_every_column(messy_csv):
    report = profile(str(messy_csv))
    doc = render_profile_html(report)
    assert doc.count('<article class="col"') == len(report.columns)
    for col in report.columns:
        assert f'id="col-{col.index + 1}"' in doc
    assert "profile report" in doc


def test_profile_html_escapes_column_names(write_csv):
    path = write_csv("cols.csv", b"<img src=x>;ok\n1;2\n3;4\n")
    doc = render_profile_html(profile(str(path)))
    assert "<img src=x>" not in doc
    assert "&lt;img src=x&gt;" in doc


def test_profile_html_shows_nulls_and_near_duplicates(write_csv):
    path = write_csv("dups.csv", b"city\nBerlin\nberlin\nNULL\n")
    doc = render_profile_html(profile(str(path)))
    assert "nulls" in doc
    assert "near-duplicates" in doc
    assert "Berlin" in doc and "berlin" in doc


def test_profile_html_is_self_contained_and_deterministic(messy_csv):
    first = render_profile_html(profile(str(messy_csv)))
    second = render_profile_html(profile(str(messy_csv)))
    assert first == second
    assert "http://" not in first and "https://" not in first
    assert "<link" not in first


# ---------------------------------------------------------------------------- cli


def test_cli_lint_html_writes_report_and_keeps_stdout(capsys, messy_csv, tmp_path):
    out_file = tmp_path / "report.html"
    code, out, err = run(
        capsys, ["lint", str(messy_csv), "--html", str(out_file), "--no-color"]
    )
    assert code == 1
    assert out_file.exists()
    assert "<!doctype html>" in out_file.read_text(encoding="utf-8")
    assert "wrote" in err and "html report" in err
    assert "CS004" in out  # the terminal report is still printed


def test_cli_profile_html_writes_report(capsys, messy_csv, tmp_path):
    out_file = tmp_path / "profile.html"
    code, out, err = run(
        capsys, ["profile", str(messy_csv), "--html", str(out_file), "--no-color"]
    )
    assert code == 0
    assert out_file.exists()
    assert "profile report" in out_file.read_text(encoding="utf-8")
    assert "wrote" in err
    assert "order_id" in out


def test_cli_lint_html_and_json_together(capsys, messy_csv, tmp_path):
    out_file = tmp_path / "report.html"
    code, out, _ = run(capsys, ["lint", str(messy_csv), "--json", "--html", str(out_file)])
    assert code == 1
    assert '"findings"' in out
    assert out_file.exists()


def test_cli_html_into_a_directory_is_a_usage_error(capsys, messy_csv, tmp_path):
    code, _, err = run(capsys, ["lint", str(messy_csv), "--html", str(tmp_path)])
    assert code == 2
    assert "cannot write" in err
    assert "Traceback" not in err


@pytest.mark.parametrize("command", ["lint", "profile"])
def test_html_flag_is_documented(capsys, command):
    with pytest.raises(SystemExit):
        main([command, "--help"])
    assert "--html" in capsys.readouterr().out
