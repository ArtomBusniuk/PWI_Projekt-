import pygame
from games.chess.constants import ROWS, LIGHT, DARK, MARGIN, SQUARE_SIZE, WHITE, BLACK, GRAPHICS_FOLDER
from games.chess.pieces import Rook, Knight, Bishop, Queen, King, Pawn



def draw_board(screen):
    for r in range(ROWS):
        y = MARGIN + r * SQUARE_SIZE
        for k in range(ROWS):
            x = MARGIN + k * SQUARE_SIZE
            square = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
            if (k+r)%2 == 0:
                pygame.draw.rect(screen, LIGHT, square)
            else:
                pygame.draw.rect(screen, DARK, square)

def load_images():
    images = {}
    classes = [Rook, Knight, Bishop, Queen, King, Pawn]
    for color in [WHITE, BLACK]:
        for clas in classes:
            key = color + "_" + clas.name
            image = pygame.image.load(GRAPHICS_FOLDER / (key + ".png"))
            image = image.convert_alpha()
            image = pygame.transform.smoothscale(image, (int(SQUARE_SIZE*0.85), int(SQUARE_SIZE*0.85)))
            images[key] = image
    return images

def draw_pieces(screen, board, images):
    for r in range(ROWS):
        y = MARGIN + r * SQUARE_SIZE
        for k in range(ROWS):
            x = MARGIN + k * SQUARE_SIZE
            piece = board.piece_at(r, k)
            if piece == None:
                continue
            key = piece.colour + "_" + piece.name
            square = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
            cent = images[key].get_rect(center=square.center)
            screen.blit(images[key],cent)

def square_from_pixel(pos):
    x = pos[0]
    y = pos[1]
    w = (y - MARGIN)//SQUARE_SIZE
    k = (x - MARGIN)//SQUARE_SIZE
    if 0<=w<ROWS and 0<=k<ROWS:
        return (w,k)
    return None




        