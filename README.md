# battlelog-parser

Lê o Battle Log do Pokémon TCG Live, o texto que o jogo exporta no fim de cada partida, e devolve dados prontos para usar: quem jogou, quem começou, resultado e motivo, turnos, prizes, mulligans, mão inicial, jogadas, Pokémon do oponente e cartas vistas. Python puro, sem dependências.

Extraído do [tcg-battlelog](https://github.com/GiovanniKA/tcg-battlelog), o projeto de análise de partidas do mesmo autor, que continua com a própria cópia do leitor para rodar sem instalar nada.

## Usar

```python
from battlelog import parse

partida = parse(open("partida.txt", encoding="utf-8").read())
partida.resultado        # "vitoria", "derrota" ou None se o log foi cortado
partida.motivo           # "Opponent conceded." quando o oponente desistiu
partida.prizes           # {"Eu": 3, "Oponente": 6}
partida.jogadas          # [(0, "Azurill"), (2, "Dwebble"), ...]  (turno, carta jogada da mão)
partida.cartas_vistas    # cartas suas que apareceram no log
partida.para_dict()      # tudo isso pronto para JSON
```

Se o texto não for um log completo, `parse` levanta `LogInvalido`.

### Anonimizar e resumir

```python
from battlelog import anonimizar, resumir

anonimizar(texto)        # troca os dois nomes por "Eu" e "Oponente", para compartilhar o log
resumir([partida, ...])  # vitórias, derrotas, taxa de vitória, turnos médios, mulligans
```

## Linha de comando

```bash
pip install .
battlelog partida.txt                # uma linha por partida
battlelog logs/*.txt                 # com o total no fim
battlelog logs/*.txt --json          # partidas e resumo em JSON
battlelog partida.txt --anonimizar   # log com os nomes trocados
cat partida.txt | battlelog          # lê a entrada padrão
```

## O que o parser sabe e não sabe

- O Battle Log só mostra a sua mão e as suas cartas; do oponente, só o que fica visível na mesa. Por isso `jogadas` e `cartas_vistas` são sempre do jogador que tem a mão inicial listada no log.
- Textos em inglês, como o jogo exporta.
- Nome de jogador igual a nome de carta confunde a anonimização; é um caso raro e não tratado.
- Formato testado com 10 logs reais, em `tests/amostras` (apelidos dos adversários já trocados). Se um log novo quebrar, abra um teste com ele.

## Testes

```bash
python3 -m unittest discover -s tests -t .
```

Projeto de fã, sem vínculo com The Pokémon Company.

## Licença

MIT, veja [LICENSE](LICENSE).

Feito com o [Claude Code](https://claude.com/claude-code): as decisões e as regras são minhas, e o código foi escrito com a IA.
