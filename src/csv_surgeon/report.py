"""Self-contained HTML reports for ``lint`` and ``profile``.

A report is one HTML file with inline CSS and JavaScript: no fonts, no CDN,
no network requests. It opens from a CI artefact bucket or an email attachment.
The output is deterministic (no timestamps, no random ids), so two runs over
the same input produce byte-identical files.
"""

from __future__ import annotations

import html

from . import __version__
from .lint import LintReport, rule_table
from .profile import ProfileReport

_BASE_CSS = """
:root{color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
html,body{margin:0;padding:0}
body{
  background:#0b0f17;color:#e2e8f0;
  font:14px/1.55 var(--sans);
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:ui-monospace,SFMono-Regular,"Cascadia Mono",Consolas,Menlo,monospace;
  --line:#1e293b;--line2:#2a3648;--panel:#111826;--panel2:#0e1522;--muted:#8b9bb4;
  --dim:#64748b;--accent:#22d3ee;--error:#ff6b6b;--warn:#fbbf24;--info:#60a5fa;--ok:#4ade80;
  background-image:radial-gradient(1100px 460px at 10% -12%,rgba(34,211,238,.09),transparent 62%);
}
.page{max-width:1120px;margin:0 auto;padding:34px 28px 46px}
a{color:var(--accent);text-decoration:none}
code{font-family:var(--mono)}
.top{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 14px;margin-bottom:6px}
.brand{font:700 15px/1 var(--mono);color:#f8fafc;letter-spacing:.2px}
.brand .dot{color:var(--accent)}
.brand .tag{color:var(--muted);font-weight:600}
.file{font:600 15px/1.3 var(--mono);color:#e2e8f0;word-break:break-all}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 22px}
.chip{
  display:inline-flex;gap:6px;align-items:baseline;padding:4px 10px;border-radius:999px;
  background:var(--panel);border:1px solid var(--line);color:#cbd5e1;font-size:12.5px;
}
.chip b{color:var(--dim);font-weight:600;text-transform:uppercase;font-size:10.5px;
  letter-spacing:.08em}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;
  margin:0 0 16px}
.card{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--dim);
  border-radius:10px;padding:14px 16px}
.card .num{display:block;font:700 26px/1.1 var(--mono);color:#f8fafc}
.card .lbl{display:block;margin-top:4px;color:var(--muted);font-size:12px;
  letter-spacing:.04em;text-transform:uppercase}
.card.c-error{border-left-color:var(--error)}.card.c-error .num{color:var(--error)}
.card.c-warn{border-left-color:var(--warn)}.card.c-warn .num{color:var(--warn)}
.card.c-info{border-left-color:var(--info)}.card.c-info .num{color:var(--info)}
.card.c-total{border-left-color:var(--accent)}.card.c-total .num{color:var(--accent)}
.card.c-fix{border-left-color:var(--ok)}.card.c-fix .num{color:var(--ok)}
.dist{display:flex;height:10px;border-radius:999px;overflow:hidden;background:#0d1420;
  border:1px solid var(--line);margin:0 0 8px}
.dist .seg{display:block;min-width:0}
.seg.sev-error{background:var(--error)}
.seg.sev-warn{background:var(--warn)}
.seg.sev-info{background:var(--info)}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:22px 0 14px}
.filters{display:flex;gap:6px;flex-wrap:wrap}
.filters button,.fixable{
  font:600 12.5px/1 var(--sans);color:#cbd5e1;background:var(--panel);
  border:1px solid var(--line);border-radius:8px;padding:8px 11px;cursor:pointer;
}
.filters button:hover,.fixable:hover{border-color:var(--line2);background:#162033}
.filters button.on{border-color:var(--accent);color:#fff;background:#0f2430}
.filters button .n{margin-left:7px;color:var(--dim);font-family:var(--mono)}
.filters button.on .n{color:var(--accent)}
.fixable{display:inline-flex;align-items:center;gap:7px}
.fixable input{accent-color:var(--ok);margin:0}
.fixable .n{color:var(--dim);font-family:var(--mono)}
#q{
  flex:1 1 220px;min-width:180px;font:13px/1.2 var(--sans);color:#e2e8f0;
  background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:9px 12px;
}
#q::placeholder{color:var(--dim)}
#q:focus{outline:none;border-color:var(--accent)}
.count-note{color:var(--muted);font-size:12.5px;margin:0 0 10px}
.hint{
  display:flex;flex-wrap:wrap;gap:8px;align-items:baseline;background:#0d1a20;
  border:1px solid #17323b;border-radius:10px;padding:11px 14px;margin:0 0 14px;
  color:#cbd5e1;font-size:12.5px;
}
.hint b{color:var(--ok);font-weight:600;text-transform:uppercase;font-size:10.5px;
  letter-spacing:.09em}
.hint code{font-family:var(--mono);color:#e2e8f0}
ol.findings{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:9px}
.finding{
  background:var(--panel2);border:1px solid var(--line);border-left:3px solid var(--dim);
  border-radius:10px;padding:12px 15px;
}
.finding.sev-error{border-left-color:var(--error)}
.finding.sev-warn{border-left-color:var(--warn)}
.finding.sev-info{border-left-color:var(--info)}
.finding .head{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}
.badge{
  font:700 10.5px/1 var(--sans);letter-spacing:.09em;padding:4px 7px;border-radius:5px;
  border:1px solid currentColor;
}
.badge.sev-error{color:var(--error)}
.badge.sev-warn{color:var(--warn)}
.badge.sev-info{color:var(--info)}
.finding .code{font:700 13px/1 var(--mono);color:var(--accent)}
.finding .msg{flex:1 1 280px;min-width:200px;color:#e2e8f0;font-family:var(--mono);
  font-size:12.8px}
.finding .n{color:var(--muted);font:600 12px/1 var(--mono);white-space:nowrap}
.finding .fix{
  color:var(--ok);font:600 10.5px/1 var(--sans);letter-spacing:.08em;
  border:1px solid rgba(74,222,128,.4);border-radius:5px;padding:4px 6px;
}
.finding details{margin:9px 0 0}
.finding summary{cursor:pointer;color:var(--muted);font-size:12px;outline:none}
.finding summary:hover{color:#cbd5e1}
.finding ul{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column;
  gap:5px}
.finding li{display:flex;gap:10px;align-items:baseline;font:12.5px/1.5 var(--mono);
  color:#cbd5e1}
.finding li .ln{flex:0 0 72px;color:var(--dim)}
.finding li code{color:#cbd5e1;word-break:break-word}
.empty{
  border:1px dashed var(--line2);border-radius:10px;padding:26px;text-align:center;
  color:var(--muted)
}
.clean{
  display:flex;align-items:center;gap:14px;background:var(--panel);
  border:1px solid rgba(74,222,128,.35);border-radius:12px;padding:22px 24px;
  margin:8px 0 22px;
}
.clean .mark{font:700 22px/1 var(--mono);color:var(--ok)}
.clean .t{font-size:16px;color:#f8fafc;font-weight:600}
.clean .s{color:var(--muted);font-size:13px}
.notes{margin:16px 0 0;padding:0;list-style:none}
.notes li{color:var(--muted);font-size:12.5px;padding:3px 0}
.notes li:before{content:"note  ";color:var(--dim);font-family:var(--mono)}
details.rules{margin:26px 0 0;border-top:1px solid var(--line);padding-top:16px}
details.rules summary{cursor:pointer;color:var(--muted);font-size:12.5px}
details.rules summary:hover{color:#cbd5e1}
table.grid{width:100%;border-collapse:collapse;margin-top:12px;font-size:12.8px}
table.grid th{text-align:left;color:var(--dim);font:600 10.5px/1.2 var(--sans);
  letter-spacing:.09em;text-transform:uppercase;padding:8px 10px;
  border-bottom:1px solid var(--line)}
table.grid td{padding:9px 10px;border-bottom:1px solid #162033;vertical-align:top}
table.grid tr:last-child td{border-bottom:none}
table.grid td.k{color:var(--muted);white-space:nowrap}
table.grid code{color:#cbd5e1;white-space:pre-wrap;word-break:break-word}
footer{margin-top:30px;padding-top:14px;border-top:1px solid var(--line);color:var(--dim);
  font:12px/1.5 var(--mono);display:flex;flex-wrap:wrap;gap:6px 16px}
"""

_TYPE_COLOURS = {
    "int": "var(--accent)",
    "float": "var(--accent)",
    "currency": "var(--accent)",
    "percent": "var(--accent)",
    "date": "var(--warn)",
    "datetime": "var(--warn)",
    "bool": "var(--info)",
    "text": "#cbd5e1",
    "empty": "var(--dim)",
}


def _e(value: object) -> str:
    """Escape text for HTML (element content and attribute values)."""
    return html.escape(str(value), quote=True)


def _severity_breakdown(counts: dict[str, int]) -> str:
    """A proportional stacked bar of error/warn/info, one flex segment each."""
    total = counts["error"] + counts["warn"] + counts["info"]
    if total <= 0:
        return ""
    segs = []
    for sev in ("error", "warn", "info"):
        n = counts[sev]
        if n:
            share = f"{n / total:.4f}"
            segs.append(f'<span class="seg sev-{sev}" style="flex:{share} 0 0"></span>')
    aria = f'{counts["error"]} errors, {counts["warn"]} warnings, {counts["info"]} info'
    return f'<div class="dist" role="img" aria-label="{_e(aria)}">' + "".join(segs) + "</div>"


def _header_meta(items: list[tuple[str, str]]) -> str:
    chips = "".join(
        f'<span class="chip"><b>{_e(k)}</b> {_e(v)}</span>' for k, v in items
    )
    return f'<div class="meta">{chips}</div>'


def _page(title: str, body: list[str], footer: str, extra_css: str = "") -> str:
    return "\n".join(
        [
            "<!doctype html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            "<title>" + _e(title) + "</title>",
            "<style>" + _BASE_CSS + extra_css + "</style>",
            "</head>",
            "<body>",
            '<div class="page">',
            *body,
            "<footer>" + footer + "</footer>",
            "</div>",
            "</body>",
            "</html>",
            "",
        ]
    )


def _footer(kind: str) -> str:
    return (
        f"<span>csv-surgeon {_e(__version__)}</span><span>{_e(kind)} report</span>"
        "<span>self-contained: no network requests</span>"
    )


# --------------------------------------------------------------------------- lint


def _finding_html(finding, index: int) -> str:
    """One finding card: badge, code, message, count and its examples."""
    parts: list[str] = []
    if finding.count > 1:
        count_label = f"{finding.count} instances"
    else:
        count_label = "1 instance"
    head = [
        f'<span class="badge sev-{finding.severity}">{finding.severity.upper()}</span>',
        f'<span class="code">{_e(finding.code)}</span>',
        f'<span class="msg">{_e(finding.message)}</span>',
        f'<span class="n">{_e(count_label)}</span>',
    ]
    if finding.fixable:
        head.append('<span class="fix">FIXABLE</span>')
    parts.append('<div class="head">' + "".join(head) + "</div>")
    examples = list(finding.examples)
    if examples:
        open_attr = " open" if len(examples) <= 2 else ""
        suffix = "" if len(examples) == 1 else "s"
        label = f"{len(examples)} example{suffix}"
        rows = "".join(
            f'<li><span class="ln">line {_e(ln)}</span><code>{_e(text)}</code></li>'
            for ln, text in examples
        )
        parts.append(
            f'<details class="examples"{open_attr}><summary>{_e(label)}</summary>'
            f"<ul>{rows}</ul></details>"
        )
    search = " ".join(
        part
        for part in (
            finding.code,
            finding.severity,
            finding.message,
            finding.column_name,
            str(finding.line or ""),
        )
        if part
    )
    fix_attr = "1" if finding.fixable else "0"
    css = f"finding sev-{finding.severity}"
    return (
        f'<li class="{css}" data-severity="{finding.severity}" data-fixable="{fix_attr}"'
        f' data-search="{_e(search.lower())}" id="f{index}">' + "".join(parts) + "</li>"
    )


def _rule_appendix() -> str:
    rules = rule_table()
    rows = "".join(
        f'<tr><td class="k"><code>{r.code}</code></td><td class="k">{_e(r.severity)}</td>'
        f'<td class="k">{"yes" if r.fixable else "no"}</td><td>{_e(r.description)}</td></tr>'
        for r in rules
    )
    return (
        f'<details class="rules"><summary>Rule reference ({len(rules)} rules)</summary>'
        '<table class="grid"><thead><tr><th>code</th><th>severity</th><th>fixable</th>'
        f"<th>check</th></tr></thead><tbody>{rows}</tbody></table></details>"
    )


_FILTER_JS = (
    "(function(){"
    "var items=[].slice.call(document.querySelectorAll('.finding'));"
    "var btns=[].slice.call(document.querySelectorAll('[data-filter]'));"
    "var q=document.getElementById('q'),fix=document.getElementById('fixable');"
    "var shown=document.getElementById('shown'),empty=document.getElementById('empty');"
    "var sev='all';"
    "function apply(){"
    "var term=(q&&q.value?q.value:'').trim().toLowerCase();"
    "var onlyFix=!!(fix&&fix.checked);var n=0;"
    "items.forEach(function(el){"
    "var ok=(sev==='all'||el.getAttribute('data-severity')===sev)"
    "&&(!onlyFix||el.getAttribute('data-fixable')==='1')"
    "&&(!term||el.getAttribute('data-search').indexOf(term)!==-1);"
    "el.hidden=!ok;if(ok){n++;}"
    "});"
    "if(shown){shown.textContent=String(n);}"
    "if(empty){empty.hidden=(n!==0||items.length===0);}"
    "}"
    "btns.forEach(function(b){b.addEventListener('click',function(){"
    "sev=b.getAttribute('data-filter');"
    "btns.forEach(function(x){"
    "x.classList.toggle('on',x===b);"
    "x.setAttribute('aria-pressed',x===b?'true':'false');"
    "});"
    "apply();"
    "});});"
    "if(q){q.addEventListener('input',apply);}"
    "if(fix){fix.addEventListener('change',apply);}"
    "apply();"
    "})();"
)


def render_lint_html(report: LintReport) -> str:
    """Render a :class:`~csv_surgeon.lint.LintReport` as one HTML document."""
    counts = report.counts()
    enc = report.info.encoding_guess
    body: list[str] = []
    body.append(
        '<header class="top"><div class="brand">csv-surgeon <span class="dot">::</span> '
        '<span class="tag">lint report</span></div>'
        f'<div class="file">{_e(report.path)}</div></header>'
    )
    body.append(
        _header_meta(
            [
                ("rows", str(report.rows)),
                ("columns", str(report.columns)),
                ("encoding", enc.label if enc else report.info.encoding),
                ("delimiter", report.info.delimiter),
                ("newlines", report.info.newline_style),
            ]
        )
    )
    fixable = sum(1 for f in report.findings if f.fixable)
    cards = [
        ("c-error", counts["error"], "errors"),
        ("c-warn", counts["warn"], "warnings"),
        ("c-info", counts["info"], "info"),
        ("c-total", counts["instances"], "instances"),
        ("c-fix", fixable, "fixable findings"),
    ]
    body.append(
        '<section class="cards">'
        + "".join(
            f'<div class="card {css}"><span class="num">{num}</span>'
            f'<span class="lbl">{_e(label)}</span></div>'
            for css, num, label in cards
        )
        + "</section>"
    )
    if not report.findings:
        body.append(
            '<div class="clean"><span class="mark">OK</span><div>'
            '<div class="t">Clean file</div>'
            f'<div class="s">0 findings, 0 instances across {report.rows} rows and '
            f'{report.columns} columns</div></div></div>'
        )
        for note in report.notes:
            body.append(f'<ul class="notes"><li>{_e(note)}</li></ul>')
        return _page("csv-surgeon lint - " + report.path, body, _footer("lint"))

    body.append(_severity_breakdown(counts))
    total = len(report.findings)
    body.append(
        '<section class="toolbar">'
        '<div class="filters" role="group" aria-label="Filter by severity">'
        '<button type="button" data-filter="all" class="on" aria-pressed="true">'
        f'All<span class="n">{total}</span></button>'
        '<button type="button" data-filter="error" aria-pressed="false">'
        f'Error<span class="n">{counts["error"]}</span></button>'
        '<button type="button" data-filter="warn" aria-pressed="false">'
        f'Warn<span class="n">{counts["warn"]}</span></button>'
        '<button type="button" data-filter="info" aria-pressed="false">'
        f'Info<span class="n">{counts["info"]}</span></button>'
        "</div>"
        '<label class="fixable"><input type="checkbox" id="fixable">Fixable only'
        f'<span class="n">{fixable}</span></label>'
        '<input type="search" id="q" placeholder="Filter by rule, column or text" '
        'aria-label="Filter findings by text">'
        "</section>"
        f'<p class="count-note">showing <b id="shown">{total}</b> of {total} findings</p>'
    )
    body.append(
        '<ol class="findings" id="results">'
        + "".join(_finding_html(f, i) for i, f in enumerate(report.findings))
        + "</ol>"
    )
    if fixable:
        body.append(
            f'<p class="hint"><b>next step</b><span>Apply the {fixable} safe fix(es) with</span>'
            f"<code>csv-surgeon repair {_e(report.path)} --fix all --out clean.csv</code></p>"
        )
    body.append('<p class="empty" id="empty" hidden>No findings match the current filter.</p>')
    if report.notes:
        body.append(
            '<ul class="notes">' + "".join(f"<li>{_e(n)}</li>" for n in report.notes) + "</ul>"
        )
    body.append(_rule_appendix())
    body.append("<script>" + _FILTER_JS + "</script>")
    return _page("csv-surgeon lint - " + report.path, body, _footer("lint"))


# ------------------------------------------------------------------------ profile

_PROFILE_CSS = """
.overview{background:var(--panel);border:1px solid var(--line);border-radius:12px;
  padding:4px 6px;margin:0 0 22px}
.overview table.grid td,.overview table.grid th{padding:8px 10px}
.overview td.num{font-family:var(--mono);color:var(--muted);white-space:nowrap}
.overview td a{font-family:var(--mono)}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(430px,1fr));gap:14px}
.col{background:var(--panel2);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.chead{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.idx{font:700 11px/1 var(--mono);color:var(--dim);border:1px solid var(--line2);
  border-radius:5px;padding:3px 6px}
.chead h3{margin:0;font:700 15px/1.2 var(--mono);color:#f8fafc}
.type{font:600 12px/1 var(--mono)}
.cm{color:var(--muted);font:12px/1 var(--mono)}
.bars{display:flex;flex-direction:column;gap:4px}
.barrow{display:flex;align-items:center;gap:9px;font:12px/1.6 var(--mono);color:#cbd5e1}
.barrow .k{flex:0 0 116px;color:#cbd5e1;overflow:hidden;text-overflow:ellipsis;
  white-space:nowrap}
.barrow .track{flex:1 1 auto;height:7px;background:#0d1420;border-radius:999px;overflow:hidden}
.barrow .track i{display:block;height:100%;border-radius:999px;min-width:2px}
.barrow .v{flex:0 0 34px;text-align:right;color:var(--muted)}
.sub{margin:12px 0 6px;color:var(--dim);font:600 10.5px/1 var(--sans);letter-spacing:.09em;
  text-transform:uppercase}
.sub.warn{color:var(--warn)}
.facts{display:flex;flex-direction:column;gap:5px;margin:11px 0 0;
  font:12.5px/1.5 var(--mono);color:#cbd5e1}
.fact .k{display:inline-block;width:76px;color:var(--dim)}
.fact .to{color:var(--dim)}
.pill{display:inline-block;background:var(--panel);border:1px solid var(--line);
  border-radius:6px;padding:1px 7px;margin-right:4px;font-size:11.5px}
.pill b{color:var(--muted)}
.nd{list-style:none;margin:0;padding:0;font:12.5px/1.7 var(--mono)}
.nd .vs{color:var(--warn)}
@media (max-width:760px){.cols{grid-template-columns:1fr}.barrow .k{flex-basis:92px}}
"""


def _type_chip(kind: str) -> str:
    colour = _TYPE_COLOURS.get(kind, "#cbd5e1")
    return f'<span class="type" style="color:{colour}">{_e(kind)}</span>'


def _pct(value: int, peak: int) -> str:
    """Percentage of ``peak``, used as a CSS width for a bar."""
    return f"{(100.0 * value / peak) if peak else 0.0:.1f}%"


def _clip(text: str, limit: int = 40) -> str:
    flat = text.replace("\n", "\\n").replace("\r", "\\r")
    return flat if len(flat) <= limit else flat[: limit - 1] + "\u2026"


def _barrow(label: str, width: str, colour: str, value: str, tag: str = "span") -> str:
    return (
        f'<div class="barrow"><{tag} class="k">{label}</{tag}>'
        f'<span class="track"><i style="width:{width};background:{colour}"></i></span>'
        f'<span class="v">{value}</span></div>'
    )


def _column_card(col) -> str:
    """One profile card: header, type mix, facts, top values, near-duplicates."""
    distinct = str(col.distinct) + ("+" if col.distinct_capped else "")
    parts: list[str] = [
        '<div class="chead">'
        f'<span class="idx">{col.index + 1}</span>'
        f'<h3>{_e(col.name or "(blank)")}</h3>'
        f'{_type_chip(col.dominant_type)}'
        f'<span class="cm">{_e(distinct)} distinct</span></div>'
    ]

    peak = max(col.types.values()) if col.types else 1
    mix = "".join(
        _barrow(
            _e(kind),
            _pct(n, peak),
            _TYPE_COLOURS.get(kind, "#cbd5e1"),
            str(n),
        )
        for kind, n in sorted(col.types.items(), key=lambda kv: (-kv[1], kv[0]))
    )
    parts.append(f'<div class="bars">{mix}</div>')

    facts: list[str] = []
    if col.min_value or col.max_value:
        facts.append(
            '<div class="fact"><span class="k">range</span>'
            f"<code>{_e(_clip(col.min_value))}</code>"
            f' <span class="to">to</span> <code>{_e(_clip(col.max_value))}</code></div>'
        )
    if col.nulls:
        nulls = " ".join(
            f'<span class="pill">{_e(k)} <b>{v}</b></span>'
            for k, v in sorted(col.nulls.items())
        )
        facts.append(f'<div class="fact"><span class="k">nulls</span>{nulls}</div>')
    if col.longest[0]:
        facts.append(
            f'<div class="fact"><span class="k">longest</span>{col.longest[0]} chars'
            f" <code>{_e(col.longest[1])}</code></div>"
        )
    if facts:
        parts.append('<div class="facts">' + "".join(facts) + "</div>")

    top = col.top()
    if top:
        peak_count = max(n for _, n in top) or 1
        rows = "".join(
            _barrow(_e(_clip(v, 26)), _pct(n, peak_count), "#22d3ee", f"x{n}", tag="code")
            for v, n in top
        )
        parts.append(f'<div class="sub">top</div><div class="bars">{rows}</div>')

    pairs = "".join(
        f'<li><code>{_e(spellings[0])}</code> <span class="vs">vs</span> '
        f"<code>{_e(spellings[1])}</code></li>"
        for _, spellings in col.near_duplicates[:3]
        if len(spellings) > 1
    )
    if pairs:
        parts.append(
            f'<div class="sub warn">near-duplicates</div><ul class="nd">{pairs}</ul>'
        )

    return f'<article class="col" id="col-{col.index + 1}">' + "".join(parts) + "</article>"


def render_profile_html(report: ProfileReport) -> str:
    """Render a :class:`~csv_surgeon.profile.ProfileReport` as one HTML document."""
    enc = report.info.encoding_guess
    body: list[str] = []
    body.append(
        '<header class="top"><div class="brand">csv-surgeon <span class="dot">::</span> '
        '<span class="tag">profile report</span></div>'
        f'<div class="file">{_e(report.path)}</div></header>'
    )
    body.append(
        _header_meta(
            [
                ("rows", str(report.rows)),
                ("columns", str(len(report.header))),
                ("encoding", enc.label if enc else report.info.encoding),
                ("delimiter", report.info.delimiter),
            ]
        )
    )
    rows = []
    for col in report.columns:
        nulls = sum(col.nulls.values())
        distinct = str(col.distinct) + ("+" if col.distinct_capped else "")
        rows.append(
            f'<tr><td class="num">{col.index + 1}</td>'
            f'<td><a href="#col-{col.index + 1}">{_e(col.name or "(blank)")}</a></td>'
            f"<td>{_type_chip(col.dominant_type)}</td>"
            f'<td class="num">{_e(distinct)}</td>'
            f'<td class="num">{nulls if nulls else "-"}</td>'
            f'<td class="k"><code>{_e(_clip(col.min_value, 22))}</code> .. '
            f'<code>{_e(_clip(col.max_value, 22))}</code></td></tr>'
        )
    body.append(
        '<section class="overview"><table class="grid"><thead><tr><th>#</th><th>column</th>'
        "<th>type</th><th>distinct</th><th>nulls</th><th>range</th></tr></thead>"
        "<tbody>" + "".join(rows) + "</tbody></table></section>"
    )
    body.append(
        '<section class="cols">'
        + "".join(_column_card(c) for c in report.columns)
        + "</section>"
    )
    if report.notes:
        body.append(
            '<ul class="notes">' + "".join(f"<li>{_e(n)}</li>" for n in report.notes) + "</ul>"
        )
    return _page(
        "csv-surgeon profile - " + report.path, body, _footer("profile"), _PROFILE_CSS
    )
