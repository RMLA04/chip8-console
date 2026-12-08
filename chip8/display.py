
# CHIP-8 Display


SCREEN_WIDTH = 64
SCREEN_HEIGHT = 32


def print_screen(display):
    """
    Print the CHIP-8 display in the terminal.

    ON pixel  = #
    OFF pixel = .
    """

    for y in range(SCREEN_HEIGHT):

        row = ""

        for x in range(SCREEN_WIDTH):

            if display[y][x]:
                row += "#"
            else:
                row += "."

        print(row)
