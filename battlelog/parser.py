"""Parser do Battle Log do Pokémon TCG Live (texto colado do jogo, em inglês)."""

import re
from dataclasses import asdict, dataclass, field

ABERTURA = re.compile(r"^(.+) drew 7 cards for the opening hand\.$")
MULLIGAN = re.compile(r"^(.+) took a mulligan\.$")
PRIMEIRO = re.compile(r"^(.+) decided to go (first|second)\.$")
# Cabeçalho de turno. Logs mais antigos do Live numeram: "Turn # 1 - Fulano's Turn".
TURNO = re.compile(r"^(?:Turn # \d+ - )?(.+)'s Turn$")
PRIZE = re.compile(r"^(.+) took (a|\d+) Prize cards?\.$")
POKEMON_NO_CAMPO = re.compile(r"^(.+?) to the (?:Active Spot|Bench)\.$")
EVOLUCAO = re.compile(r"^.+? to (.+?) (?:on the Bench|in the Active Spot)\.$")
POSSESSIVO = re.compile(r"^(.+?) (?:used |is now in the Active Spot\.)")
ADICIONADA = re.compile(r"^(.+) was added to (.+)'s hand\.$")
COMPRA_NOMEADA = re.compile(r"^drew (?!a card\.)(?!\d+ cards)(?!\d+ more card)(.+?)\.$")
# Busca que põe o Pokémon direto em jogo (ex.: Toxel "Call for Family"): "drew X and played it to the Bench."
BUSCA_PARA_CAMPO = re.compile(r"^drew (.+) and played it to the (?:Bench|Active Spot)\.$")


class LogInvalido(ValueError):
    """O texto não parece um Battle Log completo."""


@dataclass
class Partida:
    eu: str | None = None
    oponente: str | None = None
    comecou: str | None = None
    vencedor: str | None = None
    motivo: str | None = None
    turnos: int = 0
    prizes: dict[str, int] = field(default_factory=dict)
    mulligans: dict[str, int] = field(default_factory=dict)
    mao_inicial: list[str] | None = None
    jogadas: list[tuple[int, str]] = field(default_factory=list)  # (turno, carta) que saíram da minha mão; turno 0 = Setup
    pokemon_oponente: list[str] = field(default_factory=list)
    meus_prizes: list[str] = field(default_factory=list)  # o log nomeia os prizes que eu pego (os do oponente, não)
    cartas_vistas: set[str] = field(default_factory=set)  # nomes de cartas minhas que apareceram no log
    log: str = ""  # texto original

    @property
    def resultado(self):
        if self.vencedor is None:
            return None
        return "vitoria" if self.vencedor == self.eu else "derrota"

    def para_dict(self) -> dict:
        """Dados prontos para JSON: sem o texto original, com conjuntos e tuplas viradas em listas."""
        d = asdict(self)
        d.pop("log")
        d["cartas_vistas"] = sorted(self.cartas_vistas)
        d["jogadas"] = [list(j) for j in self.jogadas]
        d["resultado"] = self.resultado
        return d


def _bullets(linha):
    return [c.strip() for c in linha.strip()[1:].split(",") if c.strip()]


def parse(texto: str) -> Partida:
    linhas = texto.replace("’", "'").splitlines()
    p = Partida(log=texto)

    # 1ª passada: quem sou eu (a única mão inicial listada) e quem é o oponente.
    jogadores = []
    for i, linha in enumerate(linhas):
        m = ABERTURA.match(linha)
        if m:
            jogadores.append(m[1])
            if i + 2 < len(linhas) and linhas[i + 2].strip().startswith("•"):
                p.eu = m[1]
                p.mao_inicial = _bullets(linhas[i + 2])
                p.cartas_vistas.update(p.mao_inicial)
    if p.eu is None or len(jogadores) != 2:
        raise LogInvalido("Não encontrei a mão inicial listada de um dos jogadores.")
    p.oponente = next(j for j in jogadores if j != p.eu)
    p.prizes = {p.eu: 0, p.oponente: 0}
    p.mulligans = {p.eu: 0, p.oponente: 0}

    turno = 0
    meus_em_jogo = set()  # Pokémon e Estádios: "played X." com X em jogo é habilidade, não carta da mão
    prizes_a_nomear = 0
    lista_e_minha = False  # a próxima linha "   • ..." mostra cartas minhas (compra, busca, mulligan)
    ultimo_mulligan = None

    def ver_pokemon_oponente(nome):
        if nome not in p.pokemon_oponente:
            p.pokemon_oponente.append(nome)

    for linha in linhas:
        if linha.strip().startswith("•"):
            if lista_e_minha:
                p.cartas_vistas.update(_bullets(linha))
            continue
        if not linha.strip():
            continue
        sub = linha.startswith("- ")
        texto_linha = linha[2:] if sub else linha
        lista_e_minha = (
            texto_linha.startswith(f"{p.eu} drew ")
            or (texto_linha.startswith("Cards revealed from Mulligan") and ultimo_mulligan == p.eu)
        )

        if prizes_a_nomear and (m := ADICIONADA.match(linha)) and m[2] == p.eu:
            p.meus_prizes.append(m[1])
            p.cartas_vistas.add(m[1])
            prizes_a_nomear -= 1
            continue
        prizes_a_nomear = 0

        if m := TURNO.match(linha):
            turno += 1
            p.turnos = turno
            continue
        if m := PRIMEIRO.match(linha):
            p.comecou = m[1] if m[2] == "first" else next(j for j in jogadores if j != m[1])
            continue
        if m := MULLIGAN.match(linha):
            p.mulligans[m[1]] += 1
            ultimo_mulligan = m[1]
            if m[1] == p.eu:
                p.mao_inicial = None  # o log não mostra a nova mão
            continue
        if m := PRIZE.match(linha):
            qtd = 1 if m[2] == "a" else int(m[2])
            p.prizes[m[1]] += qtd
            if m[1] == p.eu:
                prizes_a_nomear = qtd
            continue
        if linha.endswith(" wins."):
            # "<motivo> <jogador> wins." — compara com os nomes conhecidos (nomes podem ter espaços)
            for j in jogadores:
                if linha.endswith(f" {j} wins.") or linha == f"{j} wins.":
                    p.vencedor = j
                    p.motivo = linha[: -len(f"{j} wins.")].strip() or None
            continue

        # O nome mais longo primeiro: evita confundir "Ash" com "Ash Ketchum".
        for jogador in sorted((p.eu, p.oponente), key=len, reverse=True):
            if texto_linha.startswith(jogador + " "):
                ator, acao = jogador, texto_linha[len(jogador) + 1:]
                break
            if texto_linha.startswith(jogador + "'s "):
                ator, acao = jogador, None
                if jogador == p.oponente and (m := POSSESSIVO.match(texto_linha[len(jogador) + 3:])):
                    ver_pokemon_oponente(m[1])
                break
        else:
            continue
        if acao is None:
            continue

        if m := BUSCA_PARA_CAMPO.match(acao):
            if ator == p.eu:
                p.cartas_vistas.add(m[1])
                meus_em_jogo.add(m[1])
            else:
                ver_pokemon_oponente(m[1])
            continue
        if ator == p.eu and (m := COMPRA_NOMEADA.match(acao)):
            p.cartas_vistas.add(m[1])
            continue

        carta = None
        if acao.startswith("played "):
            resto = acao[len("played "):]
            if m := POKEMON_NO_CAMPO.match(resto):
                carta = m[1]
                (meus_em_jogo.add if ator == p.eu else ver_pokemon_oponente)(carta)
            elif resto.endswith(" to the Stadium spot."):
                carta = resto[: -len(" to the Stadium spot.")]
                if ator == p.eu:
                    meus_em_jogo.add(carta)
            else:
                carta = resto.removesuffix(".")
                if ator == p.eu and carta in meus_em_jogo:
                    carta = None  # habilidade mostrada como "played"
        elif acao.startswith("attached "):
            carta = acao[len("attached "):].split(" to ")[0]
            if sub and ator == p.eu:
                p.cartas_vistas.add(carta)  # veio do deck (ex.: Azurill) ou foi movida (Handheld Fan)
        elif acao.startswith("evolved ") and (m := EVOLUCAO.match(acao)):
            carta = m[1]
            (meus_em_jogo.add if ator == p.eu else ver_pokemon_oponente)(carta)
            if sub:
                p.cartas_vistas.add(carta)
                carta = None  # evolução por efeito (ex.: Ascension): a carta veio do deck

        if carta and ator == p.eu and not sub:
            p.jogadas.append((turno, carta))
            p.cartas_vistas.add(carta)

    return p
