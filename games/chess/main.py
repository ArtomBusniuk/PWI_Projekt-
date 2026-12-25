import pygame
from games.chess.constants import WINDOW_SIZE
from games.chess.draw import draw_board, draw_pieces, load_images, square_from_pixel
from games.chess.board import Board

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Chess")
    timer = pygame.time.Clock()
    board = Board()
    board.setup() 
    images = load_images()  
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                print(square_from_pixel(event.pos))
        screen.fill("white")
        draw_board(screen)
        draw_pieces(screen, board, images)

        pygame.display.flip()
        timer.tick(60)
    pygame.quit()




if __name__ == "__main__":
    main()

   