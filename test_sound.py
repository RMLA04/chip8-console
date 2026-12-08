
import time
import pygame

from chip8.sound import start_beep, stop_beep

pygame.init()

print("Starting CHIP-8 beep...")
start_beep()

time.sleep(3)

print("Stopping CHIP-8 beep...")
stop_beep()

time.sleep(1)

pygame.quit()

print("Sound test completed!")
