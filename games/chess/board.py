from games.chess.pieces import Rook, Knight, Bishop, King, Queen, Pawn
from games.chess.constants import BLACK, WHITE, ROWS

class Board:
    BACK_ROW = [Rook, Knight ,Bishop ,Queen, King, Bishop, Knight, Rook]
    PROMOTION = [Rook, Knight, Bishop, Queen]
    def __init__(self):
        self.grid = [[None for i in range(ROWS)] for i in range(ROWS)]
        self.en_passant = None

    def setup(self):
        for k in range(ROWS):
            self.grid[0][k] = self.BACK_ROW[k](BLACK)
            self.grid[1][k] = Pawn(BLACK)
            self.grid[6][k] = Pawn(WHITE)
            self.grid[7][k] = self.BACK_ROW[k](WHITE) 

    def __str__(self):
        res = ""
        for r in self.grid:
            temp = ""
            for k in r:
                if k == None: 
                    temp+="."
                elif k.colour == WHITE:
                    temp+=k.symbol
                else:
                    temp+=k.symbol.lower()
            res+=temp + "\n"
        return res

    def piece_at(self, r, k):
        return self.grid[r][k]                  

    def moves_from(self, r, k):
        if self.grid[r][k] == None:
            return []
        return self.grid[r][k].possible_moves(self.grid, r,k)

    def move(self, start, end):
        captured = self.grid[end[0]][end[1]]
        self.grid[end[0]][end[1]] = self.grid[start[0]][start[1]]
        self.grid[start[0]][start[1]] = None
        return captured

    def make_move(self, start, end):
        captured = self.move(start, end)
        if self.grid[end[0]][end[1]].name == "pawn" and end == self.en_passant:
            captured = self.grid[start[0]][end[1]]
            self.grid[start[0]][end[1]] = None


        if self.grid[end[0]][end[1]].name == "pawn" and abs(start[0] - end[0]) == 2:
            self.en_passant = (((start[0] + end[0])//2), start[1])
        else:
            self.en_passant = None 

        if self.grid[end[0]][end[1]].name == "king" and abs(end[1]-start[1]) == 2:
            if end[1] == 2:
                self.move((end[0], 0), (end[0], 3))
            elif end[1] == 6:
                self.move((end[0], 7),(end[0], 5))
        self.grid[end[0]][end[1]].has_moved = True
        return captured

    def _find_king(self, color):
        for r in range(ROWS):
            for k in range(ROWS):
                if self.grid[r][k] != None and self.grid[r][k].name == "king" and self.grid[r][k].colour == color:
                    return (r,k)

    def _is_attacked(self, r, k, color):
        for i in range(ROWS):
            for j in range(ROWS):
                if self.grid[i][j] != None and self.grid[i][j].colour == color and (r,k) in self.moves_from(i, j):
                    return True
        return False

    def in_check(self, color):
        king = self._find_king(color)
        enemy = WHITE if color == BLACK else BLACK
        return self._is_attacked(king[0], king[1], enemy)

    def legal_moves_from(self, r, k):
        if self.grid[r][k] == None:
            return []
        color = self.grid[r][k].colour
        legal_moves = []
        for move in self.moves_from(r,k):
            last_piece = self.move((r,k), move)
            if self.in_check(color) == False:
                legal_moves.append(move)
            self.grid[r][k] = self.grid[move[0]][move[1]]
            self.grid[move[0]][move[1]] = last_piece
        if self.grid[r][k].name == "king":
            legal_moves+= self._castling_moves(r,k)
        if self.grid[r][k].name == "pawn":
            legal_moves+= self._en_passant_moves(r,k)
        return legal_moves
    def has_legal_moves(self, color):
        for r in range(ROWS):
            for k in range(ROWS):
                if self.grid[r][k] != None and self.grid[r][k].colour == color and self.legal_moves_from(r,k):
                    return True
        return False
    def is_promotion(self, square):
        if self.grid[square[0]][square[1]].name == "pawn" and (square[0] == 0 or square[0] == 7):
            return True
        return False

    def promote(self, square, clas):
        if not self.is_promotion(square):
            return None
        color = self.grid[square[0]][square[1]].colour
        self.grid[square[0]][square[1]] = clas(color)

    def _king_safe_at(self,start, end):
        color = self.grid[start[0]][start[1]].colour
        captured = self.move(start,end)
        check = self.in_check(color)
        self.grid[start[0]][start[1]] = self.grid[end[0]][end[1]]
        self.grid[end[0]][end[1]] = captured
        return not check

    def _castling_moves(self, r, k):
        moves = []
        king = self.grid[r][k]
        if king.has_moved or self.in_check(king.colour):
            return moves
        rook = self.grid[r][7]
        if (rook != None and not rook.has_moved and rook.colour == king.colour and 
            self.grid[r][5] == None and self.grid[r][6] == None and self._king_safe_at((r,k), (r, 6)) and 
            self._king_safe_at((r,k), (r,5))):
            moves.append((r,6))
        rook = self.grid[r][0]
        if (rook != None and not rook.has_moved and rook.colour == king.colour and 
            self.grid[r][1] == None and self.grid[r][2] == None and self.grid[r][3] == None and self._king_safe_at((r,k), (r, 2)) and 
            self._king_safe_at((r,k), (r,3))):
            moves.append((r,2))
        return moves

    def _en_passant_moves(self, r, k):
        move = []
        if self.en_passant == None:
            return move
        direction = 1 if self.grid[r][k].colour == WHITE else -1
        if abs(self.en_passant[1]-k) == 1 and self.en_passant[0] + direction == r:
            captured = self.grid[r][self.en_passant[1]]
            self.grid[r][self.en_passant[1]] = None
            if self._king_safe_at((r,k), self.en_passant):
                move.append(self.en_passant)
            self.grid[r][self.en_passant[1]] = captured
        return move
    
        

            


                



