"""Command-line interface for Pulso."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from .analyzer import DataValidationError, analyze_tickets, load_tickets
from .report import write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pulso",
        description="Gera uma leitura local de indicadores de service desk a partir de CSV.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze = subparsers.add_parser("analyze", help="validar chamados e gerar relatório HTML")
    analyze.add_argument("csv_file", type=Path, help="arquivo CSV de chamados")
    analyze.add_argument("--output", type=Path, default=Path("build"), help="pasta de saída (padrão: build)")
    analyze.add_argument("--as-of", help="data/hora ISO 8601 para calcular atrasos de chamados abertos")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        as_of = datetime.fromisoformat(args.as_of.replace("Z", "+00:00")) if args.as_of else None
        tickets = load_tickets(args.csv_file)
        metrics = analyze_tickets(tickets, as_of=as_of)
        args.output.mkdir(parents=True, exist_ok=True)
        report_path = write_report(metrics, args.output / "index.html")
        summary_path = args.output / "summary.json"
        summary_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (DataValidationError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Erro de arquivo: {exc}", file=sys.stderr)
        return 2

    print(f"Analisados {metrics['total']} chamados: {metrics['resolved']} resolvidos, {metrics['open']} em aberto.")
    print(f"Relatório: {report_path.resolve()}")
    print(f"Resumo JSON: {summary_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
