
import pygame

from chip8.display import draw_screen

pygame.init()

surface = pygame.display.set_mode((640, 320))
pygame.display.set_caption("CHIP-8 Display Test")

# Create an empty 64x32 screen
display = [[0 for _ in range(64)] for _ in range(32)]

# Draw a simple pattern
display[5][5] = 1
display[5][6] = 1
display[6][5] = 1
display[10][10] = 1
display[15][20] = 1

running = True
clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    draw_screen(surface, display)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
