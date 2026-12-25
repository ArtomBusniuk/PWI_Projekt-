from games.chess.pieces import Rook, Knight, Bishop, King, Queen, Pawn
from games.chess.constants import BLACK, WHITE, ROWS

class Board:
    BACK_ROW = [Rook, Knight ,Bishop ,Queen, King, Bishop, Knight, Rook]
    def __init__(self):
        self.grid = [[None for i in range(ROWS)] for i in range(ROWS)]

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
        

            


                



