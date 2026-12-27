import pygame
from games.chess.constants import WINDOW_SIZE, WHITE, BLACK, HIGHLIGHT, BACKGROUND, SQUARE_SIZE, CAPTURED_SIZE, START_TIME, CHECK
from games.chess.draw import draw_board, draw_pieces, load_images, square_from_pixel, make_ring, make_dot, draw_allowed,draw_selected, make_highlight, draw_last_move,draw_result, draw_promotion,draw_captured, draw_clock, draw_check,draw_restart
from games.chess.board import Board

def new_game():
    board = Board()
    board.setup()
    selected = None
    last_move = None
    allowed = []
    result = None
    promotion = None
    captured = []
    clock = {WHITE: START_TIME, BLACK: START_TIME}
    turn = WHITE
    return board, selected, last_move, allowed, result, promotion, captured, clock, turn
def main():
    pygame.init()
    font = pygame.font.Font(None, 48)
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Chess")
    timer = pygame.time.Clock()
    highlight = make_highlight(HIGHLIGHT)
    check_square = make_highlight(CHECK)
    images = load_images(SQUARE_SIZE)
    images_captured = load_images(CAPTURED_SIZE)  
    running = True
    dot = make_dot()
    ring = make_ring()
    clock_font = pygame.font.Font(None, 36)
    board, selected, last_move, allowed, result, promotion, captured, clock, turn = new_game()
    restart_button = pygame.Rect(0,0, 200, 50)
    restart_button.center = (WINDOW_SIZE // 2, WINDOW_SIZE // 2 + 90)
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if result == None:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    square = square_from_pixel(event.pos)
                    if square == None:
                        selected = None
                        allowed = []
                        continue
                    piece = board.piece_at(square[0], square[1])

                    if promotion!=None:
                        index = abs(square[0] - promotion[0])
                        if square[1]==promotion[1] and 0<=index <=3:
                            board.promote(promotion, board.PROMOTION[index])
                            promotion = None
                            turn = WHITE if turn == BLACK else BLACK

                    elif selected != None and square in allowed:
                        captur = board.make_move(selected, square)
                        if captur != None:
                            captured.append(captur)
                        if board.is_promotion(square):
                            promotion = square
                        else:
                            turn = WHITE if turn == BLACK else BLACK
                        last_move = (selected, square)
                        selected = None
                        allowed = []
                    elif piece != None and piece.colour == turn:
                        selected = square
                        allowed = board.legal_moves_from(square[0], square[1])
                    else:
                        selected = None
                        allowed = []
                    if promotion == None:    
                        if not board.has_legal_moves(turn) and board.in_check(turn):
                            winner = BLACK if turn == WHITE else WHITE
                            result = f"{winner} wins"
                        elif not board.has_legal_moves(turn):
                            result = "Draw"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and restart_button.collidepoint(event.pos):
                board, selected, last_move, allowed, result, promotion, captured, clock, turn = new_game()
        screen.fill(BACKGROUND)
        draw_board(screen)
        draw_last_move(screen, last_move, highlight)
        draw_selected(screen, selected, highlight)
        draw_check(screen, board, turn, check_square)
        draw_pieces(screen, board, images)
        draw_allowed(screen, board, allowed, dot, ring)
        draw_captured(screen, captured, images_captured)
        draw_clock(screen, clock, clock_font, turn)
        draw_promotion(screen, promotion, board, images)
        draw_result(screen,result,font)
        draw_restart(screen, result, restart_button, font)

        pygame.display.flip()
        dt = timer.tick(60)
        if result ==None and last_move!=None:
            clock[turn]-=dt
            if clock[turn] <=0:
                winner = BLACK if turn == WHITE else WHITE
                result = f"{winner} wins"
    pygame.quit()




if __name__ == "__main__":
    main()

   