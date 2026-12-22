from games.chess.constants import WHITE, BLACK
from games.chess.pieces import Rook, Bishop, Queen, Knight, King, Pawn


def empty_board():
    return [[None for _ in range(8)] for _ in range(8)]


wyniki = {"ok": 0, "zle": 0}


def check(opis, piece, board, r, k, expected):
    moves = piece.possible_moves(board, r, k)
    got = len(moves)
    duplicates = len(moves) != len(set(moves))
    if got == expected and not duplicates:
        wyniki["ok"] += 1
        print(f"  OK    {opis}: {got}")
    else:
        wyniki["zle"] += 1
        extra = " (są duplikaty pól!)" if duplicates else ""
        print(f"  ZLE   {opis}: jest {got}, powinno być {expected}{extra}")
        print(f"        pola: {sorted(moves)}")


def test_pusta_plansza():
    print("Pusta plansza:")
    b = empty_board()
    check("Rook (0,0)", Rook(WHITE), b, 0, 0, 14)
    check("Rook (3,4)", Rook(WHITE), b, 3, 4, 14)
    check("Bishop (0,0)", Bishop(WHITE), b, 0, 0, 7)
    check("Bishop (3,4)", Bishop(WHITE), b, 3, 4, 13)
    check("Queen (3,4)", Queen(WHITE), b, 3, 4, 27)
    check("Knight (0,0)", Knight(WHITE), b, 0, 0, 2)
    check("Knight (3,4)", Knight(WHITE), b, 3, 4, 8)
    check("King (0,0)", King(WHITE), b, 0, 0, 3)
    check("King (3,4)", King(WHITE), b, 3, 4, 8)
    check("Pawn biały (6,4)", Pawn(WHITE), b, 6, 4, 2)
    check("Pawn biały (4,4)", Pawn(WHITE), b, 4, 4, 1)
    check("Pawn czarny (1,4)", Pawn(BLACK), b, 1, 4, 2)
    check("Pawn czarny (3,4)", Pawn(BLACK), b, 3, 4, 1)


def test_blokowanie():
    print("Blokowanie i bicie:")

    b = empty_board()
    b[3][4] = Rook(WHITE)
    b[3][6] = Pawn(WHITE)
    b[1][4] = Pawn(BLACK)
    check("Rook (3,4), własna na (3,6), obca na (1,4)", b[3][4], b, 3, 4, 11)

    b = empty_board()
    b[3][4] = Bishop(BLACK)
    b[1][2] = Pawn(BLACK)
    b[5][6] = Pawn(WHITE)
    check("Bishop (3,4), własna na (1,2), obca na (5,6)", b[3][4], b, 3, 4, 10)

    b = empty_board()
    b[7][1] = Knight(WHITE)
    for k in range(8):
        b[6][k] = Pawn(WHITE)
    check("Knight (7,1) za rzędem własnych pionów", b[7][1], b, 7, 1, 2)

    b = empty_board()
    b[7][4] = King(WHITE)
    b[6][3] = Pawn(WHITE)
    b[6][4] = Pawn(WHITE)
    b[6][5] = Pawn(BLACK)
    check("King (7,4), własne na (6,3),(6,4), obca na (6,5)", b[7][4], b, 7, 4, 3)

    b = empty_board()
    b[0][0] = Queen(BLACK)
    b[0][1] = Rook(BLACK)
    b[1][0] = Rook(BLACK)
    b[1][1] = Rook(BLACK)
    check("Queen (0,0) otoczona własnymi", b[0][0], b, 0, 0, 0)


def test_pion():
    print("Pion z figurami:")

    b = empty_board()
    b[5][4] = Pawn(BLACK)
    check("biały (6,4), figura na (5,4)", Pawn(WHITE), b, 6, 4, 0)

    b = empty_board()
    b[4][4] = Pawn(BLACK)
    check("biały (6,4), figura na (4,4)", Pawn(WHITE), b, 6, 4, 1)

    b = empty_board()
    b[5][3] = Pawn(BLACK)
    b[5][5] = Pawn(BLACK)
    check("biały (6,4), czarne na (5,3),(5,5)", Pawn(WHITE), b, 6, 4, 4)

    b = empty_board()
    b[5][3] = Pawn(WHITE)
    b[5][5] = Pawn(WHITE)
    check("biały (6,4), białe na (5,3),(5,5)", Pawn(WHITE), b, 6, 4, 2)

    b = empty_board()
    b[5][1] = Pawn(BLACK)
    check("biały (6,0), czarna na (5,1) — lewa krawędź", Pawn(WHITE), b, 6, 0, 3)

    b = empty_board()
    b[5][7] = Pawn(BLACK)
    check("biały (6,0), czarna na (5,7) — bez bicia przez krawędź",
          Pawn(WHITE), b, 6, 0, 2)

    b = empty_board()
    check("biały (6,7) — prawa krawędź, bez błędu", Pawn(WHITE), b, 6, 7, 2)

    b = empty_board()
    b[2][3] = Pawn(WHITE)
    b[2][5] = Pawn(WHITE)
    check("czarny (1,4), białe na (2,3),(2,5)", Pawn(BLACK), b, 1, 4, 4)

    b = empty_board()
    b[2][7] = Pawn(WHITE)
    check("czarny (1,0), biała na (2,7) — bez bicia przez krawędź",
          Pawn(BLACK), b, 1, 0, 2)


if __name__ == "__main__":
    test_pusta_plansza()
    test_blokowanie()
    test_pion()
    print()
    print(f"Wynik: {wyniki['ok']} OK, {wyniki['zle']} ZLE")