import copy
import sys
import time

from games.chess.board import Board
from games.chess.constants import WHITE, BLACK, ROWS
from games.chess.pieces import Rook, Knight, Bishop, Queen, King, Pawn


KLASY = {"r": Rook, "n": Knight, "b": Bishop, "q": Queen, "k": King, "p": Pawn}

POZYCJE = [
    ("Pozycja startowa",
     "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -",
     [20, 400, 8902], 2, 3),
    ("Roszady, związania, bicia",
     "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -",
     [48, 2039, 97862], 2, 3),
    ("Bicie w przelocie i szach po rzędzie",
     "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -",
     [14, 191, 2812, 43238], 3, 4),
    ("Promocje i szachy",
     "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq -",
     [6, 264, 9467], 2, 3),
    ("Promocja z biciem i roszada",
     "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ -",
     [44, 1486, 62379], 2, 3),
]


def board_from_fen(fen):
    figury, tura, roszady, przelot = fen.split()
    b = Board()
    for r, wiersz in enumerate(figury.split("/")):
        k = 0
        for znak in wiersz:
            if znak.isdigit():
                k += int(znak)
                continue
            figura = KLASY[znak.lower()](WHITE if znak.isupper() else BLACK)
            figura.has_moved = True
            b.grid[r][k] = figura
            k += 1
    # Prawo do roszady: król i wieża, które się jeszcze nie ruszały.
    for znak, r, k in (("K", 7, 7), ("Q", 7, 0), ("k", 0, 7), ("q", 0, 0)):
        if znak in roszady:
            b.grid[r][k].has_moved = False
            b.grid[r][4].has_moved = False
    if przelot != "-":
        b.en_passant = (8 - int(przelot[1]), "abcdefgh".index(przelot[0]))
    return b, WHITE if tura == "w" else BLACK


def copy_board(b):
    nowa = Board()
    nowa.grid = [[copy.copy(figura) for figura in wiersz] for wiersz in b.grid]
    nowa.en_passant = b.en_passant
    return nowa


def next_boards(b, kolor):
    """Wszystkie plansze po jednym legalnym ruchu koloru."""
    for r in range(ROWS):
        for k in range(ROWS):
            figura = b.grid[r][k]
            if figura is None or figura.colour != kolor:
                continue
            for cel in b.legal_moves_from(r, k):
                nowa = copy_board(b)
                nowa.make_move((r, k), cel)
                if nowa.is_promotion(cel):
                    for klasa in nowa.PROMOTION:
                        po_promocji = copy_board(nowa)
                        po_promocji.promote(cel, klasa)
                        yield po_promocji
                else:
                    yield nowa


def perft(b, kolor, glebokosc):
    if glebokosc == 0:
        return 1
    przeciwnik = BLACK if kolor == WHITE else WHITE
    return sum(perft(nowa, przeciwnik, glebokosc - 1)
               for nowa in next_boards(b, kolor))


def main():
    wolne = "wolne" in sys.argv[1:]
    ok = zle = 0
    for nazwa, fen, oczekiwane, szybko, wolno in POZYCJE:
        print(f"{nazwa}:")
        for glebokosc in range(1, (wolno if wolne else szybko) + 1):
            b, kolor = board_from_fen(fen)
            start = time.perf_counter()
            jest = perft(b, kolor, glebokosc)
            czas = time.perf_counter() - start
            powinno = oczekiwane[glebokosc - 1]
            if jest == powinno:
                ok += 1
                print(f"  OK    ruchy: {glebokosc}, wynik: {jest} ({czas:.1f} s)")
            else:
                zle += 1
                print(f"  ZLE   ruchy: {glebokosc}, jest: {jest}, powinno być: {powinno}")
                break  
    print()
    print(f"Wynik: {ok} OK, {zle} ZLE")


if __name__ == "__main__":
    main()