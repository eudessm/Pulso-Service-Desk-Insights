"""Accessible, dependency-free HTML report renderer."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any


def _fmt_hours(value: Any) -> str:
    return "—" if value is None else f"{value:g} h"


def _fmt_percent(value: Any) -> str:
    return "—" if value is None else f"{value:.1f}%"


def _breakdown(title: str, description: str, rows: list[dict[str, Any]], *, accent: str) -> str:
    if not rows:
        return f'<section class="breakdown"><h3>{escape(title)}</h3><p>Sem dados.</p></section>'
    maximum = max(int(row["count"]) for row in rows) or 1
    items = []
    for row in rows:
        name = escape(str(row["name"]))
        count = int(row["count"])
        width = max(3, round((count / maximum) * 100))
        items.append(
            '<li class="bar-row">'
            f'<div class="bar-meta"><span>{name}</span><strong>{count}</strong></div>'
            f'<div class="bar-track" role="img" aria-label="{name}: {count} chamados">'
            f'<span class="bar-fill {accent}" style="width:{width}%"></span></div>'
            '</li>'
        )
    return (
        '<section class="breakdown">'
        f'<p class="eyebrow">RECORTE</p><h3>{escape(title)}</h3>'
        f'<p class="section-note">{escape(description)}</p>'
        f'<ol class="bar-list">{"".join(items)}</ol></section>'
    )


def render_report(metrics: dict[str, Any]) -> str:
    """Return a complete standalone HTML document."""
    percent = metrics["sla_compliance_percent"]
    percent_class = "good" if percent is not None and percent >= 90 else "watch"
    resolution = _fmt_hours(metrics["median_resolution_hours"])
    generated = escape(str(metrics["generated_at"]))
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>Pulso — leitura da operação</title>
  <style>
    :root {{
      --paper: #f4f0e8; --ink: #211d2b; --muted: #716c78; --line: #d7d0c7;
      --plum: #56366f; --lime: #c9e65a; --coral: #d96750; --white: #fffdf9;
      --serif: Georgia, 'Times New Roman', serif;
      --sans: Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif;
      --mono: 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: var(--sans); line-height: 1.5; }}
    a {{ color: inherit; }}
    .skip {{ position: absolute; left: -999px; top: 1rem; background: var(--ink); color: white; padding: .7rem 1rem; z-index: 3; }}
    .skip:focus {{ left: 1rem; }}
    .masthead {{ border-bottom: 1px solid var(--line); padding: 1rem clamp(1.1rem, 5vw, 5rem); display: flex; align-items: center; justify-content: space-between; gap: 1rem; }}
    .brand {{ display: flex; align-items: center; gap: .7rem; font-weight: 800; letter-spacing: -.04em; }}
    .brand-mark {{ width: 1.65rem; aspect-ratio: 1; background: var(--plum); color: var(--lime); display: grid; place-items: center; border-radius: 50%; font-family: var(--serif); font-style: italic; }}
    .edition, .eyebrow, .stamp, .metric-label {{ font-family: var(--mono); text-transform: uppercase; letter-spacing: .08em; font-size: .7rem; }}
    .edition {{ color: var(--muted); text-align: right; }}
    main {{ max-width: 1160px; padding: clamp(2.4rem, 6vw, 5.5rem) clamp(1.1rem, 5vw, 2.6rem) 5rem; margin: auto; }}
    .intro {{ display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(220px, .7fr); gap: 2rem; align-items: end; padding-bottom: 2.5rem; border-bottom: 1px solid var(--ink); }}
    .eyebrow {{ color: var(--plum); font-weight: 800; }}
    h1 {{ font-family: var(--serif); font-weight: 400; font-size: clamp(3.2rem, 8vw, 7.2rem); line-height: .9; letter-spacing: -.065em; margin: .65rem 0 1.2rem; max-width: 760px; }}
    .lede {{ color: var(--muted); max-width: 570px; margin: 0; font-size: 1.05rem; }}
    .summary-note {{ border-left: 4px solid var(--lime); padding: .4rem 0 .4rem 1rem; color: var(--muted); font-size: .9rem; }}
    .summary-note strong {{ display: block; color: var(--ink); font: 1.4rem var(--serif); margin-top: .25rem; }}
    .metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); border-bottom: 1px solid var(--ink); margin-bottom: 3.8rem; }}
    .metric {{ padding: 1.35rem 1.1rem 1.4rem 0; min-width: 0; }}
    .metric + .metric {{ border-left: 1px solid var(--line); padding-left: 1.1rem; }}
    .metric-value {{ display: block; font: clamp(2.4rem, 5vw, 4.1rem)/1 var(--serif); letter-spacing: -.06em; margin: .55rem 0 .4rem; }}
    .metric-label {{ color: var(--muted); }}
    .metric-note {{ color: var(--muted); font-size: .78rem; }}
    .good {{ color: #3d6530; }} .watch {{ color: var(--coral); }}
    .section-heading {{ display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; margin-bottom: 1.3rem; }}
    h2 {{ font: 400 clamp(2rem, 4vw, 3rem)/1.05 var(--serif); letter-spacing: -.04em; margin: 0; }}
    .stamp {{ color: var(--muted); }}
    .analysis-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1px; background: var(--line); border: 1px solid var(--line); }}
    .breakdown {{ background: var(--white); padding: clamp(1.2rem, 3vw, 2rem); min-width: 0; }}
    .breakdown h3 {{ font: 1.75rem var(--serif); margin: .25rem 0 .2rem; }}
    .section-note {{ color: var(--muted); font-size: .85rem; margin: 0 0 1.4rem; }}
    .bar-list {{ padding: 0; margin: 0; list-style: none; display: grid; gap: 1rem; }}
    .bar-meta {{ display: flex; justify-content: space-between; gap: 1rem; font-size: .9rem; margin-bottom: .35rem; }}
    .bar-meta strong {{ font-family: var(--mono); font-size: .8rem; }}
    .bar-track {{ height: .58rem; background: #eae5de; overflow: hidden; }}
    .bar-fill {{ height: 100%; display: block; background: var(--plum); }}
    .bar-fill.lime {{ background: #8ea52f; }}
    .footnote {{ margin-top: 2rem; border-top: 1px solid var(--line); padding-top: 1rem; color: var(--muted); font-size: .8rem; display: flex; justify-content: space-between; gap: 1rem; }}
    @media (max-width: 760px) {{ .intro {{ grid-template-columns: 1fr; }} .summary-note {{ max-width: 370px; }} .metrics {{ grid-template-columns: 1fr 1fr; }} .metric:nth-child(3) {{ border-left: 0; padding-left: 0; border-top: 1px solid var(--line); }} .metric:nth-child(4) {{ border-top: 1px solid var(--line); }} .analysis-grid {{ grid-template-columns: 1fr; }} .footnote {{ flex-direction: column; }} }}
    @media (max-width: 420px) {{ .masthead {{ align-items: flex-start; }} .edition {{ max-width: 9rem; }} h1 {{ font-size: 3.3rem; }} .metric-value {{ font-size: 2.65rem; }} }}
    @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ scroll-behavior: auto !important; transition: none !important; }} }}
  </style>
</head>
<body>
  <a class="skip" href="#conteudo">Pular para o relatório</a>
  <header class="masthead">
    <div class="brand"><span class="brand-mark" aria-hidden="true">p</span><span>PULSO <span style="font-weight:400;color:var(--muted)">/ service desk</span></span></div>
    <div class="edition">RELATÓRIO OPERACIONAL<br>GERADO LOCALMENTE</div>
  </header>
  <main id="conteudo">
    <section class="intro" aria-labelledby="page-title">
      <div><p class="eyebrow">LEITURA DA OPERAÇÃO · 01</p><h1 id="page-title">O que os chamados estão dizendo.</h1><p class="lede">Uma leitura rápida de volume, fila e cumprimento de prazo a partir do arquivo de chamados selecionado.</p></div>
      <aside class="summary-note"><span class="stamp">CORTE DO RELATÓRIO</span><strong>{generated}</strong><span>Datas sem fuso no CSV são interpretadas como UTC.</span></aside>
    </section>
    <section class="metrics" aria-label="Indicadores principais">
      <div class="metric"><span class="metric-label">Chamados no recorte</span><strong class="metric-value">{int(metrics['total'])}</strong><span class="metric-note">volume analisado</span></div>
      <div class="metric"><span class="metric-label">Fila em aberto</span><strong class="metric-value">{int(metrics['open'])}</strong><span class="metric-note">{int(metrics['overdue_open'])} fora do SLA neste corte</span></div>
      <div class="metric"><span class="metric-label">Dentro do SLA</span><strong class="metric-value {percent_class}">{_fmt_percent(percent)}</strong><span class="metric-note">entre chamados resolvidos</span></div>
      <div class="metric"><span class="metric-label">Mediana de resolução</span><strong class="metric-value">{resolution}</strong><span class="metric-note">chamados resolvidos</span></div>
    </section>
    <section aria-labelledby="breakdowns-title">
      <div class="section-heading"><h2 id="breakdowns-title">Onde a demanda se concentra</h2><span class="stamp">DISTRIBUIÇÃO · CONTAGEM</span></div>
      <div class="analysis-grid">
        {_breakdown('Por categoria', 'Assuntos que mais chegam à equipe.', metrics['categories'], accent='')}
        {_breakdown('Por prioridade', 'Classificação registrada na abertura.', metrics['priorities'], accent='lime')}
        {_breakdown('Por equipe', 'Distribuição dos chamados no arquivo.', metrics['teams'], accent='')}
        {_breakdown('Por canal', 'Como as solicitações foram recebidas.', metrics['channels'], accent='lime')}
      </div>
    </section>
    <footer class="footnote"><span>PULSO · ANÁLISE LOCAL DE CHAMADOS</span><span>O arquivo de origem não é enviado a nenhum serviço externo.</span></footer>
  </main>
</body>
</html>'''


def write_report(metrics: dict[str, Any], output_path: str | Path) -> Path:
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_report(metrics), encoding="utf-8")
    return target
