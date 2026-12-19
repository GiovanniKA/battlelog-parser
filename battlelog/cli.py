"""battlelog arquivo.txt [outros.txt] [--json | --anonimizar]; sem arquivo, lê a entrada padrão."""

import argparse
import json
import sys
from pathlib import Path

from . import LogInvalido, anonimizar, parse, resumir


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="battlelog", description="Lê Battle Logs do Pokémon TCG Live.")
    ap.add_argument("arquivos", nargs="*", help="logs em texto (sem arquivo, lê a entrada padrão)")
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--json", action="store_true", help="devolve as partidas e o resumo em JSON")
    modo.add_argument("--anonimizar", action="store_true", help="imprime o log com os nomes trocados por Eu e Oponente")
    args = ap.parse_args(argv)

    textos = [(a, Path(a).read_text(encoding="utf-8")) for a in args.arquivos] or [("(entrada)", sys.stdin.read())]
    partidas = []
    for nome, texto in textos:
        try:
            if args.anonimizar:
                print(anonimizar(texto))
            else:
                partidas.append((nome, parse(texto)))
        except LogInvalido as erro:
            print(f"{nome}: {erro}", file=sys.stderr)
            return 1
    if args.anonimizar:
        return 0
    if args.json:
        print(json.dumps({"partidas": [{"arquivo": n, **p.para_dict()} for n, p in partidas],
                          "resumo": resumir([p for _, p in partidas])}, ensure_ascii=False, indent=2))
        return 0
    for nome, p in partidas:
        quem = "sem resultado" if p.resultado is None else f"{p.resultado} ({p.motivo or 'por prizes ou fim normal'})"
        print(f"{nome}: {p.eu} x {p.oponente}, {p.turnos} turnos, {quem}")
    if len(partidas) > 1:
        r = resumir([p for _, p in partidas])
        taxa = "-" if r["taxa_vitoria"] is None else f"{r['taxa_vitoria']:.0%}"
        print(f"\n{r['vitorias']} vitórias e {r['derrotas']} derrotas em {r['partidas']} partidas ({taxa}).")
    return 0
