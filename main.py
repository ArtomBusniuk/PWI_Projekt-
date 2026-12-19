import pygame

hub_window_width = 720
hub_window_height = 720

hub_window = pygame.display.set_mode((hub_window_width, hub_window_height))

hub = True
pygame.init()

clock = pygame.time.Clock()
while hub:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            hub = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                hub = False

    pygame.display.update()

pygame.quit()