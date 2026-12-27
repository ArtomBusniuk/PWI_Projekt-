import pygame
from games.chess.constants import ROWS, LIGHT, DARK, MARGIN, SQUARE_SIZE, WHITE, BLACK, GRAPHICS_FOLDER, PROMOTION_COLOUR_BOX,CAPTURED_SIZE,WHITE_MOVE_BG,WHITE_MOVE_BG_OFF,WHITE_MOVE_FONT,WHITE_MOVE_FONT_OFF, BLACK_MOVE_BG,BLACK_MOVE_BG_OFF,BLACK_MOVE_FONT,BLACK_MOVE_FONT_OFF, WIDTH_CLOCK, HEIGHT_CLOCK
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

def load_images(size):
    images = {}
    classes = [Rook, Knight, Bishop, Queen, King, Pawn]
    for color in [WHITE, BLACK]:
        for clas in classes:
            key = color + "_" + clas.name
            image = pygame.image.load(GRAPHICS_FOLDER / (key + ".png"))
            image = image.convert_alpha()
            image = pygame.transform.smoothscale(image, (int(size*0.85), int(size*0.85)))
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

def make_dot():
    square = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    pygame.draw.circle(square ,(80, 80, 80, 110), (SQUARE_SIZE//2, SQUARE_SIZE//2), SQUARE_SIZE//6, 0)
    return square

def make_ring():
    square = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    pygame.draw.circle(square, (80, 80, 80, 110), (SQUARE_SIZE//2, SQUARE_SIZE//2), SQUARE_SIZE//2, 6)
    return square

def make_highlight(colour):
    square = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    square.fill(colour)
    return square

def draw_allowed(screen, board, allowed, dot, ring):
    for point in allowed:
        y = MARGIN + point[0]*SQUARE_SIZE
        x = MARGIN + point[1]*SQUARE_SIZE
        if board.piece_at(point[0], point[1]) != None:
            screen.blit(ring, (x,y))
        else:
            screen.blit(dot, (x,y))

def draw_selected(screen, selected, square):
    if selected == None:
        return
    y = MARGIN + selected[0]*SQUARE_SIZE
    x = MARGIN + selected[1]*SQUARE_SIZE
    screen.blit(square, (x,y))

def draw_last_move(screen, last_move, highlight):
    if last_move == None:
        return
    start = last_move[0]
    end = last_move[1]
    y1 = MARGIN + start[0]*SQUARE_SIZE
    y2 = MARGIN + end[0]*SQUARE_SIZE
    x1 = MARGIN + start[1]*SQUARE_SIZE
    x2 = MARGIN + end[1]*SQUARE_SIZE
    screen.blit(highlight, (x1,y1))
    screen.blit(highlight, (x2,y2))

def draw_result(screen,result, font):
    if result==None:
        return
    announcement = pygame.Surface((200, 100), pygame.SRCALPHA)  
    announcement.fill("White")
    text_sur = font.render(result, True, "black")
    text = text_sur.get_rect(center = announcement.get_rect().center)
    announcement.blit(text_sur, text)
    box = announcement.get_rect(center = screen.get_rect().center)
    screen.blit(announcement, box)

def draw_promotion(screen, promotion, board, images):
    if promotion == None:
        return
    r = promotion[0]
    k = promotion[1]
    color = board.piece_at(r, k).colour
    for index in range(4):
        row = index
        if r == 7:
            row = 7 - index
        x = MARGIN + promotion[1]*SQUARE_SIZE
        y = MARGIN + row*SQUARE_SIZE
        piece = board.PROMOTION[index]
        key = color  + "_" + piece.name
        square = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
        pygame.draw.rect(screen, PROMOTION_COLOUR_BOX, square)
        cent = images[key].get_rect(center=square.center)
        screen.blit(images[key], cent)

def order_captur(captured):
    sorted = [Pawn, Knight, Bishop, Rook, Queen]
    sorted_captured = []
    for piece in sorted:
        for captur in captured:
            if piece.name == captur.name:
                sorted_captured.append(captur)
    return sorted_captured

def draw_captured(screen, captured, captured_images):
    sorted_captured = order_captur(captured)
    last_white = None
    last_black = None
    xb = MARGIN - CAPTURED_SIZE
    xw = MARGIN - CAPTURED_SIZE
    for captur in sorted_captured:
        if captur.colour == BLACK:
            y = MARGIN + ROWS*SQUARE_SIZE
            if last_black == captur.name:
                xb += CAPTURED_SIZE//3
            else:
                xb+=CAPTURED_SIZE//1.5
            x = xb
            last_black = captur.name
        else:
            y = MARGIN - CAPTURED_SIZE
            if last_white == captur.name:
                xw += CAPTURED_SIZE//3
            else:
                xw+=CAPTURED_SIZE//1.5
            x = xw
            last_white = captur.name
        key = captur.colour + "_" + captur.name
        square = pygame.Rect(x, y, CAPTURED_SIZE, CAPTURED_SIZE)
        cent = captured_images[key].get_rect(center=square.center)
        screen.blit(captured_images[key],cent)

def draw_clock(screen,clock,font, turn):
    colours = [WHITE, BLACK]
    for color in colours:
        seconds = clock[color] // 1000
        minutes = seconds//60
        seconds -= minutes*60
        text = f"{minutes}:{seconds:02}"
        x = MARGIN + ROWS*SQUARE_SIZE - WIDTH_CLOCK
        y = MARGIN
        if color == turn:
            if color == WHITE:
                y += ROWS*SQUARE_SIZE + 10
                rectangle = pygame.Rect(x, y, WIDTH_CLOCK, HEIGHT_CLOCK)
                text_temp = font.render(text, True, WHITE_MOVE_FONT)
                pygame.draw.rect(screen, WHITE_MOVE_BG, rectangle)
            else:
                y -= HEIGHT_CLOCK + 10 
                rectangle = pygame.Rect(x, y, WIDTH_CLOCK, HEIGHT_CLOCK)
                text_temp = font.render(text, True, BLACK_MOVE_FONT)
                pygame.draw.rect(screen, BLACK_MOVE_BG, rectangle)
        else:
            if color == WHITE:
                y += ROWS*SQUARE_SIZE + 10
                rectangle = pygame.Rect(x, y, WIDTH_CLOCK, HEIGHT_CLOCK)
                text_temp = font.render(text, True, WHITE_MOVE_FONT_OFF)
                pygame.draw.rect(screen, WHITE_MOVE_BG_OFF, rectangle)
            else:
                y -= HEIGHT_CLOCK + 10
                rectangle = pygame.Rect(x, y, WIDTH_CLOCK, HEIGHT_CLOCK)
                text_temp = font.render(text, True, BLACK_MOVE_FONT_OFF)
                pygame.draw.rect(screen, BLACK_MOVE_BG_OFF, rectangle)
        cent = text_temp.get_rect(center = rectangle.center)
        screen.blit(text_temp, cent)

def draw_check(screen, board, turn, highlight):
    if not board.in_check(turn):
        return
    king = board.find_king(turn)
    y = MARGIN + king[0]*SQUARE_SIZE
    x = MARGIN + king[1]*SQUARE_SIZE
    screen.blit(highlight, (x,y))

def draw_restart(screen, result, button, font):
    if result == None:
        return
    pygame.draw.rect(screen, "grey30",button)
    text = "Restart"
    text_temp = font.render(text, True, WHITE)
    cent = text_temp.get_rect(center = button.center)
    screen.blit(text_temp, cent)


        
        

        







        