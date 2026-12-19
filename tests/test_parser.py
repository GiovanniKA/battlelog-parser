import unittest
from pathlib import Path

from battlelog import parse

AMOSTRAS = Path(__file__).parent / "amostras"


class TestAmostraDesistencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = (AMOSTRAS / "2026-11-11_vs-kangaskhan-crustle_vitoria_desistencia.txt").read_text(encoding="utf-8")
        cls.p = parse(texto)

    def test_partida(self):
        p = self.p
        self.assertEqual(p.comecou, "Oponente12")
        self.assertEqual((p.resultado, p.motivo), ("vitoria", "Opponent conceded."))
        self.assertEqual(p.turnos, 6)
        self.assertEqual(p.prizes, {"GiovanniKA": 0, "Oponente12": 1})
        self.assertEqual(p.mulligans, {"GiovanniKA": 1, "Oponente12": 0})
        self.assertIsNone(p.mao_inicial)
        self.assertEqual(p.pokemon_oponente, ["Mega Kangaskhan ex", "Dwebble"])

    def test_jogadas_sem_energia_do_azurill(self):
        self.assertEqual(self.p.jogadas, [
            (0, "Azurill"),
            (2, "Dwebble"), (2, "Growing Grass Energy"), (2, "Team Rocket's Petrel"), (2, "Hero's Cape"),
            (4, "Lillie's Determination"), (4, "Crustle"), (4, "Ultra Ball"), (4, "Dwebble"),
            (6, "Pokégear 3.0"), (6, "Boss's Orders"),
        ])

    def test_cartas_vistas(self):
        for carta in ("Eri", "Spiky Energy", "Boss's Orders", "Jumbo Ice Cream"):
            self.assertIn(carta, self.p.cartas_vistas)


class TestAmostraAlakazam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = (AMOSTRAS / "2026-11-11_vs-alakazam_derrota.txt").read_text(encoding="utf-8")
        cls.p = parse(texto)

    def test_jogadores(self):
        self.assertEqual(self.p.eu, "GiovanniKA")
        self.assertEqual(self.p.oponente, "Oponente1")

    def test_quem_comecou(self):
        self.assertEqual(self.p.comecou, "Oponente1")

    def test_resultado(self):
        self.assertEqual(self.p.vencedor, "Oponente1")
        self.assertEqual(self.p.resultado, "derrota")
        self.assertEqual(self.p.motivo, "Knocked Out with no Benched Pokémon.")

    def test_turnos(self):
        self.assertEqual(self.p.turnos, 5)

    def test_prizes(self):
        self.assertEqual(self.p.prizes, {"GiovanniKA": 0, "Oponente1": 2})

    def test_mao_inicial(self):
        self.assertEqual(self.p.mao_inicial, [
            "Dwebble", "Jumbo Ice Cream", "Spiky Energy", "Jumbo Ice Cream",
            "Boss's Orders", "Mist Energy", "Dwebble",
        ])

    def test_jogadas(self):
        # (turno, carta) — turno 0 = Setup. O Crustle da Ascension veio do deck, não conta.
        self.assertEqual(self.p.jogadas, [
            (0, "Dwebble"),
            (2, "Dwebble"),
            (2, "Mist Energy"),
            (4, "Growing Grass Energy"),
            (4, "Boss's Orders"),
        ])

    def test_pokemon_oponente(self):
        self.assertEqual(self.p.pokemon_oponente, [
            "Fan Rotom", "Dunsparce", "Abra", "Kadabra", "Dudunsparce", "Pikipek", "Alakazam",
        ])


class TestAmostraZacianMulligan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = (AMOSTRAS / "2026-11-11_vs-zacian_derrota_mulligan.txt").read_text(encoding="utf-8")
        cls.p = parse(texto)

    def test_basico(self):
        self.assertEqual(self.p.eu, "GiovanniKA")
        self.assertEqual(self.p.oponente, "Oponente9")
        self.assertEqual(self.p.comecou, "GiovanniKA")
        self.assertEqual(self.p.resultado, "derrota")
        self.assertEqual(self.p.turnos, 2)
        self.assertEqual(self.p.prizes, {"GiovanniKA": 0, "Oponente9": 1})

    def test_mulligans(self):
        self.assertEqual(self.p.mulligans, {"GiovanniKA": 1, "Oponente9": 1})

    def test_mao_inicial_desconhecida_apos_mulligan(self):
        # O log mostra a mão descartada no mulligan, mas não a nova.
        self.assertIsNone(self.p.mao_inicial)

    def test_jogadas(self):
        self.assertEqual(self.p.jogadas, [(0, "Azurill")])

    def test_pokemon_oponente_com_apostrofo_no_nome(self):
        self.assertEqual(self.p.pokemon_oponente, ["Hop's Zacian ex", "Hop's Snorlax", "Beldum"])


class TestAmostraKangaskhanTalonflame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = (AMOSTRAS / "2026-11-11_vs-kangaskhan-talonflame_derrota.txt").read_text(encoding="utf-8")
        cls.p = parse(texto)

    def test_partida(self):
        p = self.p
        self.assertEqual((p.eu, p.oponente, p.comecou), ("GiovanniKA", "Oponente11", "GiovanniKA"))
        self.assertEqual(p.resultado, "derrota")
        self.assertEqual(p.turnos, 2)
        self.assertEqual(p.prizes, {"GiovanniKA": 0, "Oponente11": 1})
        self.assertEqual(p.mulligans, {"GiovanniKA": 0, "Oponente11": 0})
        self.assertEqual(len(p.mao_inicial), 7)
        self.assertEqual(p.jogadas, [(0, "Dwebble")])
        # O Mega Kangaskhan ex descartado pelo Ultra Ball não entra em duplicidade.
        self.assertEqual(p.pokemon_oponente, ["Mega Kangaskhan ex", "Talonflame ex"])


class TestAmostraIronThornsVitoria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        texto = (AMOSTRAS / "2026-11-11_vs-iron-thorns_vitoria.txt").read_text(encoding="utf-8")
        cls.p = parse(texto)

    def test_resultado(self):
        p = self.p
        self.assertEqual(p.resultado, "vitoria")
        self.assertEqual(p.motivo, "No Benched Pokémon for backup.")
        self.assertEqual(p.turnos, 14)
        self.assertEqual(p.prizes, {"GiovanniKA": 4, "Oponente6": 0})
        self.assertEqual(p.pokemon_oponente, ["Iron Thorns ex"])

    def test_meus_prizes_tem_nome(self):
        self.assertEqual(self.p.meus_prizes,
                         ["Team Rocket's Petrel", "Hilda", "Growing Grass Energy", "Mega Kangaskhan ex"])

    def test_jogadas(self):
        # Inclui as duas Pokégear que não acharam nada; exclui a habilidade do Team Rocket's Factory
        # e as Energias movidas pelo Handheld Fan.
        self.assertEqual(self.p.jogadas, [
            (0, "Mega Kangaskhan ex"),
            (2, "Buddy-Buddy Poffin"), (2, "Growing Grass Energy"), (2, "Team Rocket's Petrel"), (2, "Hero's Cape"),
            (4, "Mist Energy"), (4, "Lillie's Determination"), (4, "Crustle"),
            (6, "Tasty Rice Ball"), (6, "Tasty Rice Ball"), (6, "Lillie's Determination"), (6, "Crustle"),
            (6, "Spiky Energy"),
            (8, "Festival Grounds"), (8, "Team Rocket's Petrel"),
            (10, "Hilda"), (10, "Growing Grass Energy"),
            (12, "Spiky Energy"), (12, "Team Rocket's Petrel"), (12, "Team Rocket's Factory"),
            (14, "Pokégear 3.0"), (14, "Pokégear 3.0"), (14, "Lillie's Determination"), (14, "Spiky Energy"),
            (14, "Switch"),
        ])

    def test_cartas_vistas_inclui_compras_buscas_e_prizes(self):
        vistas = self.p.cartas_vistas
        for carta in ("Zinnia's Trust", "Hero's Cape", "Dwebble", "Team Rocket's Factory", "Hilda"):
            self.assertIn(carta, vistas)
        self.assertNotIn("Iron Thorns ex", vistas)


class TestAmostraFlareonKoDuplo(unittest.TestCase):
    def test_ko_duplo_e_3_prizes(self):
        p = parse((AMOSTRAS / "2026-11-11_vs-kangaskhan-flareon_derrota.txt").read_text(encoding="utf-8"))
        self.assertEqual((p.resultado, p.turnos), ("derrota", 11))
        self.assertEqual(p.prizes, {"GiovanniKA": 1, "Oponente13": 5})
        self.assertEqual(p.meus_prizes, ["Jumbo Ice Cream"])
        self.assertIn("Flareon ex", p.pokemon_oponente)
        self.assertEqual(p.jogadas[-1], (10, "Boss's Orders"))


class TestAmostraDragapultZinnia(unittest.TestCase):
    def test_zinnia_jogada_e_prizes(self):
        p = parse((AMOSTRAS / "2026-11-11_vs-dragapult-dusknoir_vitoria_desistencia.txt").read_text(encoding="utf-8"))
        self.assertEqual((p.resultado, p.motivo), ("vitoria", "Opponent conceded."))
        self.assertEqual(p.prizes, {"GiovanniKA": 3, "Oponente10": 2})
        self.assertEqual(p.meus_prizes, ["Boss's Orders", "Mist Energy", "Mega Kangaskhan ex"])
        self.assertIn((10, "Zinnia's Trust"), p.jogadas)


class TestAmostraMalamarVitoriaPorPrizes(unittest.TestCase):
    def test_vitoria_por_prizes_e_busca_direto_ao_banco(self):
        p = parse((AMOSTRAS / "2026-11-12_vs-malamar-toxtricity_vitoria.txt").read_text(encoding="utf-8"))
        self.assertEqual((p.resultado, p.motivo), ("vitoria", "All Prize cards taken."))
        self.assertEqual(p.prizes, {"GiovanniKA": 6, "Oponente2": 1})
        self.assertEqual(len(p.meus_prizes), 6)
        self.assertIn("Fezandipiti ex", p.pokemon_oponente)
        self.assertIn((8, "Zinnia's Trust"), p.jogadas)


class TestAmostrasDe16deNovembro(unittest.TestCase):
    def test_golisopod_vitoria_por_desistencia(self):
        p = parse((AMOSTRAS / "2026-11-16_vs-golisopod-dudunsparce_vitoria_desistencia.txt").read_text(encoding="utf-8"))
        self.assertEqual((p.resultado, p.motivo, p.turnos), ("vitoria", "Opponent conceded.", 23))
        self.assertEqual(p.prizes, {"GiovanniKA": 3, "Oponente3": 4})
        self.assertIn("Mega Golisopod ex", p.pokemon_oponente)
        self.assertIn((2, "Pokégear 3.0"), p.jogadas)

    def test_rayquaza_derrota_por_prizes(self):
        p = parse((AMOSTRAS / "2026-11-16_vs-mega-rayquaza_derrota.txt").read_text(encoding="utf-8"))
        self.assertEqual((p.resultado, p.turnos), ("derrota", 13))
        self.assertEqual(p.motivo, "Opponent Knocked Out all your Pokémon in play and took all their Prize cards.")
        self.assertEqual(p.prizes, {"GiovanniKA": 0, "Oponente4": 6})
        self.assertIn("Mega Rayquaza ex", p.pokemon_oponente)


class TestCasosSinteticos(unittest.TestCase):
    def test_habilidade_jogada_como_played_nao_conta_como_carta(self):
        # O log mostra a habilidade do Dudunsparce como "played Dudunsparce."
        log = (
            "Setup\nEu drew 7 cards for the opening hand.\n- 7 drawn cards.\n   • Dunsparce\n"
            "Ele drew 7 cards for the opening hand.\n- 7 drawn cards.\n"
            "Eu played Dunsparce to the Active Spot.\n\n"
            "Eu's Turn\nEu drew Dudunsparce.\n"
            "Eu evolved Dunsparce to Dudunsparce in the Active Spot.\n"
            "Eu played Dudunsparce.\n- Eu drew 3 cards.\n"
        )
        p = parse(log)
        self.assertEqual(p.jogadas, [(0, "Dunsparce"), (1, "Dudunsparce")])

    def test_apostrofo_curvo(self):
        log = (
            "Setup\nEu drew 7 cards for the opening hand.\n- 7 drawn cards.\n   • Abra\n"
            "Ele drew 7 cards for the opening hand.\n- 7 drawn cards.\n\n"
            "Ele’s Turn\nEle’s Fan Rotom used Fan Call.\n"
        )
        p = parse(log)
        self.assertEqual(p.turnos, 1)
        self.assertEqual(p.pokemon_oponente, ["Fan Rotom"])

    def test_compra_extra_por_mulligan_do_oponente(self):
        log = (
            "Setup\nEu drew 7 cards for the opening hand.\n- 7 drawn cards.\n   • Abra\n"
            "Ele drew 7 cards for the opening hand.\n- 7 drawn cards.\n"
            "Ele took a mulligan.\n- Cards revealed from Mulligan 1\n   • Switch\n"
            "Eu drew 1 more card because Ele took at least 1 mulligan.\n- Eu drew Hilda.\n"
        )
        p = parse(log)
        self.assertEqual(p.cartas_vistas, {"Abra", "Hilda"})


if __name__ == "__main__":
    unittest.main()
