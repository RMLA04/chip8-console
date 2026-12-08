
# CHIP-8 Display
# Person B: Pygame graphical display

import pygame

SCREEN_WIDTH = 64
SCREEN_HEIGHT = 32

PIXEL_SIZE = 10

FOREGROUND = (160, 32, 240)  # Purple
BACKGROUND = (0, 0, 0)       # Black


def draw_screen(surface, display):
    """
    Draw the CHIP-8 display in a Pygame window.

    surface: Pygame window surface
    display: 32x64 CHIP-8 display matrix

    ON pixel  = Purple
    OFF pixel = Black
    """

    # Clear the entire window
    surface.fill(BACKGROUND)

    # Draw active pixels
    for y in range(SCREEN_HEIGHT):
        for x in range(SCREEN_WIDTH):

            if display[y][x]:
                pygame.draw.rect(
                    surface,
                    FOREGROUND,
                    (
                        x * PIXEL_SIZE,
                        y * PIXEL_SIZE,
                        PIXEL_SIZE,
                        PIXEL_SIZE
                    )
                )
