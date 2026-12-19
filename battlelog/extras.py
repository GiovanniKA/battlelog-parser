"""Funções em cima do parser: anonimizar um log e resumir várias partidas."""

import re

from .parser import Partida, parse


def anonimizar(texto: str) -> str:
    """Troca os dois nomes de jogador por "Eu" e "Oponente", para compartilhar o log sem expor ninguém."""
    p = parse(texto)
    for nome, novo in sorted([(p.eu, "Eu"), (p.oponente, "Oponente")], key=lambda x: len(x[0]), reverse=True):
        for variante in {nome, nome.replace("'", "’")}:
            texto = re.sub(rf"(?<![\w]){re.escape(variante)}(?![\w])", novo, texto)
    return texto


def resumir(partidas: list[Partida]) -> dict:
    """Totais de uma lista de partidas. As sem resultado (log cortado) ficam de fora da taxa de vitória."""
    vitorias = sum(p.resultado == "vitoria" for p in partidas)
    derrotas = sum(p.resultado == "derrota" for p in partidas)
    decididas = vitorias + derrotas
    return {
        "partidas": len(partidas),
        "vitorias": vitorias,
        "derrotas": derrotas,
        "sem_resultado": len(partidas) - decididas,
        "taxa_vitoria": round(vitorias / decididas, 3) if decididas else None,
        "turnos_medios": round(sum(p.turnos for p in partidas) / len(partidas), 1) if partidas else None,
        "meus_mulligans": sum(p.mulligans[p.eu] for p in partidas),
        "desistencias_do_oponente": sum(p.motivo == "Opponent conceded." for p in partidas),
    }
