import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from battlelog import LogInvalido, anonimizar, parse, resumir
from battlelog.cli import main

AMOSTRAS = sorted((Path(__file__).parent / "amostras").glob("*.txt"))


def ler(arquivo):
    return arquivo.read_text(encoding="utf-8")


class Anonimizar(unittest.TestCase):
    def test_nomes_somem_e_a_analise_continua_igual(self):
        for arquivo in AMOSTRAS:
            original = parse(ler(arquivo))
            anon_texto = anonimizar(ler(arquivo))
            self.assertNotIn(original.eu, anon_texto)
            self.assertNotIn(original.oponente, anon_texto)
            anon = parse(anon_texto)
            self.assertEqual((anon.eu, anon.oponente), ("Eu", "Oponente"))
            self.assertEqual(anon.jogadas, original.jogadas)
            self.assertEqual(anon.cartas_vistas, original.cartas_vistas)
            self.assertEqual((anon.turnos, anon.resultado, anon.motivo), (original.turnos, original.resultado, original.motivo))

    def test_nome_que_e_parte_de_outro(self):
        texto = ler(AMOSTRAS[0]).replace(parse(ler(AMOSTRAS[0])).oponente, "Ash").replace("GiovanniKA", "Ash Ketchum")
        anon = parse(anonimizar(texto))
        self.assertEqual((anon.eu, anon.oponente), ("Eu", "Oponente"))


class Resumo(unittest.TestCase):
    def test_amostras(self):
        r = resumir([parse(ler(a)) for a in AMOSTRAS])
        self.assertEqual(r["partidas"], 10)
        self.assertEqual(r["vitorias"] + r["derrotas"], 10)
        self.assertEqual(r["taxa_vitoria"], round(r["vitorias"] / 10, 3))

    def test_lista_vazia(self):
        r = resumir([])
        self.assertEqual((r["partidas"], r["taxa_vitoria"], r["turnos_medios"]), (0, None, None))


class ParaDict(unittest.TestCase):
    def test_serializa_em_json(self):
        d = parse(ler(AMOSTRAS[0])).para_dict()
        self.assertNotIn("log", d)
        self.assertEqual(json.loads(json.dumps(d)), d)
        self.assertEqual(d["cartas_vistas"], sorted(d["cartas_vistas"]))


class Comando(unittest.TestCase):
    def rodar(self, *args):
        saida, erro = io.StringIO(), io.StringIO()
        with redirect_stdout(saida), redirect_stderr(erro):
            codigo = main([str(a) for a in args])
        return codigo, saida.getvalue(), erro.getvalue()

    def test_varios_arquivos_com_resumo(self):
        codigo, saida, _ = self.rodar(*AMOSTRAS)
        self.assertEqual(codigo, 0)
        self.assertIn("em 10 partidas", saida)

    def test_json(self):
        codigo, saida, _ = self.rodar("--json", *AMOSTRAS[:2])
        dados = json.loads(saida)
        self.assertEqual((codigo, len(dados["partidas"]), dados["resumo"]["partidas"]), (0, 2, 2))

    def test_anonimizar(self):
        codigo, saida, _ = self.rodar("--anonimizar", AMOSTRAS[0])
        self.assertEqual(codigo, 0)
        self.assertIn("Oponente drew 7 cards", saida)

    def test_log_invalido(self):
        arquivo = Path(__file__).parent / "invalido.tmp"
        arquivo.write_text("isto não é um log")
        try:
            codigo, _, erro = self.rodar(arquivo)
        finally:
            arquivo.unlink()
        self.assertEqual(codigo, 1)
        self.assertIn("Não encontrei", erro)
        with self.assertRaises(LogInvalido):
            parse("nada")


if __name__ == "__main__":
    unittest.main()
