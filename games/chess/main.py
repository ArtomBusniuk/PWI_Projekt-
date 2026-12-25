import pygame
from games.chess.constants import WINDOW_SIZE, WHITE, BLACK, HIGHLIGHT
from games.chess.draw import draw_board, draw_pieces, load_images, square_from_pixel, make_ring, make_dot, draw_allowed,draw_selected, make_highlight, draw_last_move
from games.chess.board import Board

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Chess")
    timer = pygame.time.Clock()

    board = Board()
    board.setup()
    turn = WHITE 
    selected = None
    last_move = None
    allowed = []
    highlight = make_highlight(HIGHLIGHT)
    images = load_images()  
    running = True
    dot = make_dot()
    ring = make_ring()
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                square = square_from_pixel(event.pos)
                if square == None:
                    selected = None
                    allowed = []
                    continue
                piece = board.piece_at(square[0], square[1])
                if selected != None and square in allowed:
                    board.move(selected, square)
                    last_move = (selected, square)
                    turn = WHITE if turn == BLACK else BLACK
                    selected = None
                    allowed = []
                elif piece != None and piece.colour == turn:
                    selected = square
                    allowed = board.legal_moves_from(square[0], square[1])
                else:
                    selected = None
                    allowed = []

        screen.fill("white")
        draw_board(screen)
        draw_last_move(screen, last_move, highlight)
        draw_selected(screen, selected, highlight)
        draw_pieces(screen, board, images)
        draw_allowed(screen, board, allowed, dot, ring)
        pygame.display.flip()
        timer.tick(60)
    pygame.quit()




if __name__ == "__main__":
    main()

   