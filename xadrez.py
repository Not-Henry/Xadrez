"""Xadrez no terminal para dois jogadores.

Maiúsculas = brancas, minúsculas = pretas.
R = Rei, D = Dama, T = Torre, B = Bispo, C = Cavalo, P = Peão
"""
import copy
import os
import time
from collections import Counter

COLUNAS = "abcdefgh"
RETAS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAGONAIS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
SALTOS = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def cor(peca):
    return "brancas" if peca.isupper() else "pretas"


def oposta(c):
    return "pretas" if c == "brancas" else "brancas"


def dentro(l, c):
    return 0 <= l < 8 and 0 <= c < 8


def ler_casa(texto):
    """Converte 'e2' em (linha, coluna). Retorna None se for inválido."""
    if len(texto) == 2 and texto[0] in COLUNAS and texto[1] in "12345678":
        return 8 - int(texto[1]), COLUNAS.index(texto[0])
    return None


class Jogo:
    def __init__(self):
        fileira = "TCBDRBCT"
        self.tabuleiro = [list(fileira.lower()), ["p"] * 8]
        self.tabuleiro += [["."] * 8 for _ in range(4)]
        self.tabuleiro += [["P"] * 8, list(fileira)]
        self.vez = "brancas"
        # Casas de reis e torres que ainda não se moveram (usadas no roque)
        self.roque = {(7, 0), (7, 4), (7, 7), (0, 0), (0, 4), (0, 7)}
        self.en_passant = None
        self.relogio = 0  # meios-lances sem captura e sem mover peão
        self.historico = Counter([self.posicao()])

    def posicao(self):
        """Resumo da posição, usado para detectar repetição."""
        casas = "".join("".join(linha) for linha in self.tabuleiro)
        return casas, self.vez, frozenset(self.roque), self.en_passant

    def atacada(self, casa, por):
        """Diz se a casa está sendo atacada pela cor 'por'."""
        l, c = casa

        def tem(dl, dc, tipos):
            x, y = l + dl, c + dc
            if not dentro(x, y):
                return False
            p = self.tabuleiro[x][y]
            return p != "." and cor(p) == por and p.upper() in tipos

        d = 1 if por == "brancas" else -1
        if tem(d, -1, "P") or tem(d, 1, "P"):
            return True
        if any(tem(dl, dc, "C") for dl, dc in SALTOS):
            return True
        if any(tem(dl, dc, "R") for dl, dc in RETAS + DIAGONAIS):
            return True
        for direcoes, tipos in ((RETAS, "TD"), (DIAGONAIS, "BD")):
            for dl, dc in direcoes:
                x, y = l + dl, c + dc
                while dentro(x, y):
                    p = self.tabuleiro[x][y]
                    if p != ".":
                        if cor(p) == por and p.upper() in tipos:
                            return True
                        break
                    x, y = x + dl, y + dc
        return False

    def em_xeque(self, quem):
        rei = "R" if quem == "brancas" else "r"
        for l in range(8):
            for c in range(8):
                if self.tabuleiro[l][c] == rei:
                    return self.atacada((l, c), oposta(quem))
        return False

    def destinos(self, origem):
        """Movimentos da peça, ainda sem verificar se o rei fica em xeque."""
        l, c = origem
        p = self.tabuleiro[l][c]
        tipo, minha = p.upper(), cor(p)

        def inimiga(q):
            return q != "." and cor(q) != minha

        if tipo == "P":
            d = -1 if minha == "brancas" else 1
            inicio = 6 if minha == "brancas" else 1
            if self.tabuleiro[l + d][c] == ".":
                yield l + d, c
                if l == inicio and self.tabuleiro[l + 2 * d][c] == ".":
                    yield l + 2 * d, c
            for y in (c - 1, c + 1):
                if 0 <= y < 8 and (inimiga(self.tabuleiro[l + d][y])
                                   or (l + d, y) == self.en_passant):
                    yield l + d, y
        elif tipo in "CR":
            for dl, dc in SALTOS if tipo == "C" else RETAS + DIAGONAIS:
                x, y = l + dl, c + dc
                if dentro(x, y) and (self.tabuleiro[x][y] == "."
                                     or inimiga(self.tabuleiro[x][y])):
                    yield x, y
            if tipo == "R":
                yield from self.roques(origem)
        else:
            direcoes = {"T": RETAS, "B": DIAGONAIS, "D": RETAS + DIAGONAIS}[tipo]
            for dl, dc in direcoes:
                x, y = l + dl, c + dc
                while dentro(x, y) and self.tabuleiro[x][y] == ".":
                    yield x, y
                    x, y = x + dl, y + dc
                if dentro(x, y) and inimiga(self.tabuleiro[x][y]):
                    yield x, y

    def roques(self, rei):
        l, c = rei
        inimigo = oposta(cor(self.tabuleiro[l][c]))
        if rei not in self.roque or self.atacada(rei, inimigo):
            return
        for col_torre, passo in ((7, 1), (0, -1)):
            if (l, col_torre) not in self.roque:
                continue
            caminho = range(c + passo, col_torre, passo)
            livre = all(self.tabuleiro[l][y] == "." for y in caminho)
            if livre and not self.atacada((l, c + passo), inimigo):
                yield l, c + 2 * passo

    def aplicar(self, origem, destino, promocao="D"):
        """Executa o lance no tabuleiro (roque, en passant e promoção)."""
        l, c = origem
        x, y = destino
        p = self.tabuleiro[l][c]
        peao = p.upper() == "P"
        captura = self.tabuleiro[x][y] != "."
        if peao and destino == self.en_passant:
            self.tabuleiro[l][y] = "."
            captura = True
        self.tabuleiro[x][y], self.tabuleiro[l][c] = p, "."
        if p.upper() == "R" and abs(y - c) == 2:
            torre, nova = (7, 5) if y > c else (0, 3)
            self.tabuleiro[l][nova] = self.tabuleiro[l][torre]
            self.tabuleiro[l][torre] = "."
        if peao and x in (0, 7):
            self.tabuleiro[x][y] = promocao if p.isupper() else promocao.lower()
        self.en_passant = ((l + x) // 2, c) if peao and abs(x - l) == 2 else None
        self.roque -= {origem, destino}
        self.relogio = 0 if captura or peao else self.relogio + 1
        self.vez = oposta(self.vez)

    def legais(self, origem):
        """Lances permitidos: os que não deixam o próprio rei em xeque."""
        p = self.tabuleiro[origem[0]][origem[1]]
        if p == "." or cor(p) != self.vez:
            return []
        validos = []
        for destino in self.destinos(origem):
            teste = copy.copy(self)
            teste.tabuleiro = [linha[:] for linha in self.tabuleiro]
            teste.roque = set(self.roque)
            teste.aplicar(origem, destino)
            if not teste.em_xeque(self.vez):
                validos.append(destino)
        return validos

    def jogar(self, origem, destino, promocao="D"):
        self.aplicar(origem, destino, promocao)
        self.historico[self.posicao()] += 1

    def material_insuficiente(self):
        resto = [(p.upper(), (l + c) % 2)
                 for l, linha in enumerate(self.tabuleiro)
                 for c, p in enumerate(linha) if p not in ".Rr"]
        if len(resto) == 1:
            return resto[0][0] in "BC"
        return all(t == "B" for t, _ in resto) and len({s for _, s in resto}) <= 1

    def resultado(self):
        """Retorna a mensagem de fim de jogo, ou None se o jogo continua."""
        if not any(self.legais((l, c)) for l in range(8) for c in range(8)):
            if self.em_xeque(self.vez):
                return f"Xeque-mate! Vitória das {oposta(self.vez)}."
            return "Empate por afogamento."
        if self.relogio >= 100:
            return "Empate pela regra dos 50 lances."
        if self.historico[self.posicao()] >= 3:
            return "Empate por repetição tripla."
        if self.material_insuficiente():
            return "Empate por material insuficiente."
        return None


def desenhar(tabuleiro, marcadas=()):
    os.system("cls" if os.name == "nt" else "clear")
    print("\n     a  b  c  d  e  f  g  h")
    print("   +" + "-" * 24 + "+")
    for l, linha in enumerate(tabuleiro):
        casas = ""
        for c, p in enumerate(linha):
            if (l, c) in marcadas:
                casas += " * " if p == "." else f"[{p}]"
            else:
                casas += f" {p} "
        print(f" {8 - l} |{casas}| {8 - l}")
    print("   +" + "-" * 24 + "+")
    print("     a  b  c  d  e  f  g  h\n")


def animar(tabuleiro, origem, destino):
    """Faz a letra deslizar casa por casa (o cavalo salta direto)."""
    (l, c), (x, y) = origem, destino
    p = tabuleiro[l][c]
    if p.upper() == "C":
        return
    dl, dc = x - l, y - c
    passos = max(abs(dl), abs(dc))
    for i in range(1, passos):
        quadro = [linha[:] for linha in tabuleiro]
        quadro[l][c] = "."
        quadro[l + dl * i // passos][c + dc * i // passos] = p
        desenhar(quadro)
        time.sleep(0.08)


def main():
    jogo = Jogo()
    marcadas, aviso = [], ""
    while True:
        desenhar(jogo.tabuleiro, marcadas)
        fim = jogo.resultado()
        if fim:
            print(fim)
            break
        if jogo.em_xeque(jogo.vez):
            print("XEQUE!")
        print(aviso or "Digite um lance (e2 e4), uma casa (e2) ou 'sair'.")
        try:
            entrada = input(f"Vez das {jogo.vez} > ").lower()
        except (EOFError, KeyboardInterrupt):
            break
        entrada = entrada.replace(" ", "").replace("-", "")
        marcadas, aviso = [], ""
        if entrada == "sair":
            break
        origem = ler_casa(entrada[:2])
        if origem and len(entrada) == 2:
            marcadas = jogo.legais(origem)
            if not marcadas:
                aviso = "Essa casa não tem lances disponíveis."
            continue
        destino = ler_casa(entrada[2:])
        if not origem or not destino or destino not in jogo.legais(origem):
            aviso = "Lance inválido. Exemplo: e2 e4"
            continue
        promocao = "D"
        if jogo.tabuleiro[origem[0]][origem[1]].upper() == "P" and destino[0] in (0, 7):
            promocao = ""
            while promocao not in ("D", "T", "B", "C"):
                promocao = input("Promover para (D, T, B, C): ").strip().upper()
        animar(jogo.tabuleiro, origem, destino)
        jogo.jogar(origem, destino, promocao)
    print("\nAté a próxima!")


if __name__ == "__main__":
    main()
