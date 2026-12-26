from games.chess.constants import BLACK, WHITE, ROWS


class Piece:
    def __init__(self, colour):
        self.colour = colour
        self.has_moved = False

    def on_board(self, r,k):
        return 0<=r<ROWS and 0<=k<ROWS

    def possible_moves(self, board, r, k):
        raise NotImplementedError("not implemented")

    def _move_in_directions(self, board, r, k,directions):
        possible = []
        for direction in directions:
            r1 = r + direction[0]
            k1 = k + direction[1]
            while self.on_board(r1,k1) and board[r1][k1]==None:
                possible.append((r1,k1))
                r1+=direction[0]
                k1+=direction[1]
            if self.on_board(r1,k1) and board[r1][k1] !=None and board[r1][k1].colour != self.colour:
                possible.append((r1,k1))
        return possible

    def _move_once(self, board, r, k, directions):
        possible = []
        for direction in directions:
            r1 = r + direction[0]
            k1 = k + direction[1]
            if self.on_board(r1,k1) and board[r1][k1] == None:
                possible.append((r1,k1))
            elif self.on_board(r1,k1) and board[r1][k1]!= None and board[r1][k1].colour != self.colour:
                possible.append((r1,k1))
        return possible

class Rook(Piece):
    directions = [(0,1),(1,0),(-1,0),(0,-1)]
    name = "rook"
    symbol = "R"

    def possible_moves(self, board, r, k):
        return self._move_in_directions(board, r,k,self.directions)

class Bishop(Piece):
    directions = [(-1,1), (-1,-1), (1,1), (1,-1)]
    name = "bishop"
    symbol = "B"
    def possible_moves(self, board, r, k):
        return self._move_in_directions(board, r, k, self.directions)

class Queen(Piece):
    directions = [(0,1),(1,0),(-1,0),(0,-1), (-1,1), (-1,-1), (1,1), (1,-1)]
    name = "queen"
    symbol = "Q"
    def possible_moves(self, board, r, k):
        return self._move_in_directions(board, r, k, self.directions)

class Knight(Piece):
    directions = [(1,2), (2,1), (2,-1), (1,-2), (-1,-2), (-2,-1), (-2,1), (-1,2)]
    name = "knight"
    symbol = "N"
    def possible_moves(self, board, r, k):
        return self._move_once(board, r, k, self.directions)

class King(Piece): 
    directions = [(1,0), (1,1), (0,1), (-1,1), (-1,0), (-1,-1), (0,-1), (1,-1)]
    name = "king"
    symbol = "K"
    def possible_moves(self, board, r, k):
        return self._move_once(board, r, k, self.directions)

class Pawn(Piece):
    name = "pawn"
    symbol = "P"
    def possible_moves(self, board, r, k):
        possible = []
        if self.colour == WHITE:
            if self.on_board(r-1,k) and board[r-1][k] == None:
                if r == 6 and board[r-2][k] == None:
                    possible.append((r-2, k))
                possible.append((r-1,k))
            if self.on_board(r-1, k-1) and board[r-1][k-1]!= None:
                if board[r-1][k-1].colour == BLACK:
                    possible.append((r-1, k-1))
            if self.on_board(r-1, k+1) and board[r-1][k+1]!= None:
                if board[r-1][k+1].colour == BLACK:
                    possible.append((r-1, k+1))
        else:
            if self.on_board(r+1, k) and board[r+1][k] == None :
                if r == 1 and board[r+2][k] == None:
                    possible.append((r+2, k))
                possible.append((r+1,k))
            if self.on_board(r+1, k+1) and board[r+1][k+1]!= None:
                if board[r+1][k+1].colour == WHITE:
                    possible.append((r+1, k+1))
            if self.on_board(r+1, k-1) and board[r+1][k-1]!= None:
                if board[r+1][k-1].colour == WHITE:
                    possible.append((r+1, k-1))
        return possible
        
        


    
