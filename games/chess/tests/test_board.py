from games.chess.constants import WHITE, BLACK
from games.chess.board import Board
from games.chess.pieces import Rook, Knight, Bishop, Queen, King, Pawn


wyniki = {"ok": 0, "zle": 0}


def check(opis, got, expected):
    if got == expected:
        wyniki["ok"] += 1
        print(f"  OK    {opis}")
    else:
        wyniki["zle"] += 1
        print(f"  ZLE   {opis}")
        print(f"        jest:        {got!r}")
        print(f"        powinno być: {expected!r}")


def start_board():
    b = Board()
    b.setup()
    return b


def test_pusta():
    print("Pusta plansza:")
    b = Board()
    check("8 wierszy", len(b.grid), 8)
    check("8 kolumn w każdym wierszu", [len(w) for w in b.grid], [8] * 8)
    check("wszystkie pola puste",
          all(pole is None for w in b.grid for pole in w), True)
    b.grid[0][0] = "X"
    check("wiersze są osobnymi listami (zmiana [0][0] nie rusza [1][0])",
          b.grid[1][0], None)


def test_ustawienie():
    print("Ustawienie startowe:")
    b = start_board()
    figury = [p for w in b.grid for p in w if p is not None]
    check("32 figury", len(figury), 32)
    check("16 białych", sum(1 for p in figury if p.colour == WHITE), 16)
    check("16 czarnych", sum(1 for p in figury if p.colour == BLACK), 16)
    check("wiersze 2-5 puste",
          all(b.grid[r][k] is None for r in range(2, 6) for k in range(8)), True)

    kolejnosc = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
    check("rząd 0: klasy w kolejności", [type(p) for p in b.grid[0]], kolejnosc)
    check("rząd 7: klasy w kolejności", [type(p) for p in b.grid[7]], kolejnosc)
    check("rząd 0 czarny", [p.colour for p in b.grid[0]], [BLACK] * 8)
    check("rząd 7 biały", [p.colour for p in b.grid[7]], [WHITE] * 8)
    check("rząd 1: czarne piony",
          [(type(p), p.colour) for p in b.grid[1]], [(Pawn, BLACK)] * 8)
    check("rząd 6: białe piony",
          [(type(p), p.colour) for p in b.grid[6]], [(Pawn, WHITE)] * 8)
    check("biały król na (7, 4)", type(b.grid[7][4]), King)
    check("czarny hetman na (0, 3)", type(b.grid[0][3]), Queen)
    check("każde pole to osobny obiekt (piony nie są jednym obiektem)",
          b.grid[6][0] is b.grid[6][1], False)


def test_wydruk():
    print("Wydruk (__str__):")
    b = start_board()
    oczekiwany = [
        "rnbqkbnr",
        "pppppppp",
        "........",
        "........",
        "........",
        "........",
        "PPPPPPPP",
        "RNBQKBNR",
    ]
    linijki = [l for l in str(b).split("\n") if l != ""]
    check("8 linijek", len(linijki), 8)
    check("treść planszy", linijki, oczekiwany)


def test_moves_from():
    print("moves_from:")
    b = start_board()
    check("biały pion (6, 4)", sorted(b.moves_from(6, 4)), [(4, 4), (5, 4)])
    check("biały skoczek (7, 1)", sorted(b.moves_from(7, 1)), [(5, 0), (5, 2)])
    check("biała wieża (7, 0) zablokowana", b.moves_from(7, 0), [])
    check("biały król (7, 4) zablokowany", b.moves_from(7, 4), [])
    check("puste pole (4, 4)", b.moves_from(4, 4), [])

    suma_biale = 0
    suma_czarne = 0
    for r in range(8):
        for k in range(8):
            p = b.grid[r][k]
            if p is None:
                continue
            if p.colour == WHITE:
                suma_biale += len(b.moves_from(r, k))
            else:
                suma_czarne += len(b.moves_from(r, k))
    check("suma ruchów białych z pozycji startowej (perft 1)", suma_biale, 20)
    check("suma ruchów czarnych z pozycji startowej", suma_czarne, 20)


def test_move():
    print("move:")
    b = start_board()
    pion = b.grid[6][4]
    zbita = b.move((6, 4), (4, 4))
    check("e2-e4: zwraca None (nic nie zbito)", zbita, None)
    check("e2-e4: pion na (4, 4)", b.grid[4][4] is pion, True)
    check("e2-e4: (6, 4) puste", b.grid[6][4], None)
    linijki = [l for l in str(b).split("\n") if l != ""]
    check("e2-e4: wydruk wiersza 4", linijki[4], "....P...")
    check("e2-e4: wydruk wiersza 6", linijki[6], "PPPP.PPP")

    b = Board()
    wieza = Rook(WHITE)
    skoczek = Knight(BLACK)
    b.grid[7][0] = wieza
    b.grid[0][0] = skoczek
    zbita = b.move((7, 0), (0, 0))
    check("bicie: zwraca zbitą figurę", zbita is skoczek, True)
    check("bicie: wieża na (0, 0)", b.grid[0][0] is wieza, True)
    check("bicie: (7, 0) puste", b.grid[7][0], None)

    b.move((0, 0), (7, 0))
    b.grid[0][0] = zbita
    check("cofnięcie bicia: wieża wraca", b.grid[7][0] is wieza, True)
    check("cofnięcie bicia: skoczek wraca", b.grid[0][0] is skoczek, True)


def test_nazwy_grafik():
    print("Nazwy figur (do grafik):")
    oczekiwane = {Rook: ("rook", "R"), Knight: ("knight", "N"),
                  Bishop: ("bishop", "B"), Queen: ("queen", "Q"),
                  King: ("king", "K"), Pawn: ("pawn", "P")}
    for klasa, (name, symbol) in oczekiwane.items():
        check(f"{klasa.__name__}: name i symbol",
              (getattr(klasa, "name", None), getattr(klasa, "symbol", None)),
              (name, symbol))


if __name__ == "__main__":
    test_pusta()
    test_ustawienie()
    test_wydruk()
    test_moves_from()
    test_move()
    test_nazwy_grafik()
    print()
    print(f"Wynik: {wyniki['ok']} OK, {wyniki['zle']} ZLE")