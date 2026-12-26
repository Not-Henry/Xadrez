# Xadrez
# ♟️ Xadrez no Terminal

Jogo de xadrez para dois jogadores, feito em Python, com visual simples usando apenas letras e números.

## 📌 Sobre o projeto

Sou estudante de curso técnico e desenvolvi este projeto para praticar lógica de programação. Escolhi o xadrez porque as regras são conhecidas, mas transformá-las em código é um bom desafio: cada peça se move de um jeito e ainda existem jogadas especiais.

A ideia foi fazer algo leve, que roda direto no terminal e não precisa instalar nenhuma biblioteca.

## ✨ Funcionalidades

- Partida para 2 jogadores no mesmo computador
- Validação de todos os lances
- Visualização dos lances possíveis de uma peça
- Animação simples das peças deslizando pelo tabuleiro
- Xeque, xeque-mate e afogamento
- Roque, *en passant* e promoção do peão
- Empate por 50 lances, repetição tripla e material insuficiente

## 🛠️ Requisitos

- Python 3.8 ou superior
- Nenhuma dependência externa (usa apenas `os`, `time`, `copy` e `collections`)

## ▶️ Como executar

```bash
git clone https://github.com/seu-usuario/xadrez-terminal.git
cd xadrez-terminal
python xadrez.py
```

No Linux ou macOS, pode ser necessário usar `python3 xadrez.py`.

## 🎮 Como jogar

As brancas começam. Digite a casa de origem e a casa de destino.

| Comando | O que faz |
|---|---|
| `e2 e4` ou `e2e4` | Move a peça de e2 para e4 |
| `e2` | Mostra os lances possíveis da peça em e2 |
| `e1 g1` | Roque (basta mover o rei duas casas) |
| `sair` | Encerra o jogo |

Ao mostrar os lances possíveis, `*` indica uma casa livre e `[p]` indica uma peça que pode ser capturada.

## 🔤 Peças

Letras **maiúsculas** são as brancas e **minúsculas** são as pretas.

| Letra | Peça |
|---|---|
| R | Rei |
| D | Dama |
| T | Torre |
| B | Bispo |
| C | Cavalo |
| P | Peão |

## 🖥️ Tabuleiro inicial

```
     a  b  c  d  e  f  g  h
   +------------------------+
 8 | t  c  b  d  r  b  c  t | 8
 7 | p  p  p  p  p  p  p  p | 7
 6 | .  .  .  .  .  .  .  . | 6
 5 | .  .  .  .  .  .  .  . | 5
 4 | .  .  .  .  .  .  .  . | 4
 3 | .  .  .  .  .  .  .  . | 3
 2 | P  P  P  P  P  P  P  P | 2
 1 | T  C  B  D  R  B  C  T | 1
   +------------------------+
     a  b  c  d  e  f  g  h
```

## 📂 Estrutura

```
xadrez-terminal/
├── xadrez.py    # código do jogo
└── README.md    # documentação
```

## 🧠 Como o código funciona

O tabuleiro é uma lista de listas 8x8. Cada posição guarda uma letra (a peça) ou um ponto (casa vazia).

| Parte | Responsabilidade |
|---|---|
| `Jogo.destinos` | Gera os movimentos de cada tipo de peça |
| `Jogo.roques` | Verifica se o roque é permitido |
| `Jogo.atacada` | Verifica se uma casa está sob ataque |
| `Jogo.legais` | Simula cada lance e descarta os que deixam o rei em xeque |
| `Jogo.aplicar` | Executa o lance e trata as jogadas especiais |
| `Jogo.resultado` | Detecta o fim da partida |
| `desenhar` / `animar` | Cuidam da parte visual |
| `main` | Laço principal: lê a jogada e atualiza o jogo |

O ponto principal é a validação: primeiro o programa lista para onde a peça poderia ir, depois testa cada lance em uma **cópia** do tabuleiro. Se o próprio rei ficar em xeque, o lance é descartado.

## 📚 O que aprendi

- Representar um tabuleiro com matrizes
- Organizar o código com classes e funções
- Separar as regras do jogo da parte visual
- Validar a entrada do usuário
- Usar cópias para simular jogadas sem alterar o jogo real

## ⚠️ Limitações

- Não tem modo contra o computador
- Não salva partidas
- Não tem opção de desfazer lances

## 🚀 Próximos passos

- [ ] Adicionar um oponente controlado pelo computador
- [ ] Salvar e carregar partidas
- [ ] Criar o comando de desfazer
- [ ] Escrever testes automatizados
- [ ] Fazer uma interface gráfica com Tkinter

## 🤝 Contribuições

Sugestões são bem-vindas! Abra uma *issue* ou envie um *pull request*.

## 👤 Autor

**Matheus Henry** · [GitHub](https://github.com/Not-Henry)
