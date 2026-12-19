# battlelog-parser

Lê o Battle Log do Pokémon TCG Live, o texto que o jogo exporta no fim de cada partida, e devolve dados prontos: quem jogou, quem começou, resultado e motivo, turnos, prizes, mulligans, mão inicial, jogadas, Pokémon do oponente e cartas vistas. Python puro, sem dependências. Extraído do [tcg-battlelog](https://github.com/GiovanniKA/tcg-battlelog), que mantém a própria cópia para rodar sem instalar nada.

## Usar

```python
from battlelog import anonimizar, parse, resumir

partida = parse(open("partida.txt", encoding="utf-8").read())
partida.resultado        # "vitoria", "derrota" ou None se o log foi cortado
partida.motivo           # "Opponent conceded." quando o oponente desistiu
partida.prizes           # {"Eu": 3, "Oponente": 6}
partida.jogadas          # [(0, "Azurill"), (2, "Dwebble"), ...]  (turno, carta jogada da mão)
partida.cartas_vistas    # cartas suas que apareceram no log
partida.para_dict()      # tudo isso pronto para JSON

anonimizar(texto)        # troca os dois nomes por "Eu" e "Oponente", para compartilhar o log
resumir([partida, ...])  # vitórias, derrotas, taxa de vitória, turnos médios, mulligans
```

Um texto que não é um log completo levanta `LogInvalido`.

## Linha de comando

```bash
pip install .
battlelog logs/*.txt                 # uma linha por partida, com o total no fim
battlelog logs/*.txt --json          # partidas e resumo em JSON
battlelog partida.txt --anonimizar   # log com os nomes trocados (sem arquivo, lê a entrada padrão)
```

## Limites

- O log só mostra a sua mão e as suas cartas; do oponente, só o que fica na mesa. Por isso `jogadas` e `cartas_vistas` são do jogador com a mão inicial listada.
- Só o texto em inglês, como o jogo exporta. Nome de jogador igual a nome de carta confunde a anonimização.
- Testado com 10 logs reais em `tests/amostras` (apelidos já trocados). Se um log novo quebrar, vire um teste.

```bash
python3 -m unittest discover -s tests -t .
```

## Licença e avisos

MIT, veja [LICENSE](LICENSE). Projeto de fã, sem vínculo com The Pokémon Company.

Feito em conjunto com o [Claude Code](https://claude.com/claude-code), usado como ferramenta de desenvolvimento.
