
# CHIP-8 Sound
# Person B: Sound timer beep functionality

import pygame

# Beep settings
SAMPLE_RATE = 44100
FREQUENCY = 440
VOLUME = 0.3

# Sound state
_sound = None
_initialized = False
_beep_playing = False


def initialize_sound():
    """Initialize the Pygame audio mixer and generate the beep tone."""
    global _sound, _initialized

    if _initialized:
        return

    if not pygame.mixer.get_init():
        pygame.mixer.init(
            frequency=SAMPLE_RATE,
            size=-16,
            channels=1
        )

    import math
    import array

    duration = 0.2
    sample_count = int(SAMPLE_RATE * duration)

    samples = array.array("h")

    amplitude = int(32767 * VOLUME)

    for i in range(sample_count):
        sample = amplitude * math.sin(
            2 * math.pi * FREQUENCY * i / SAMPLE_RATE
        )
        samples.append(int(sample))

    _sound = pygame.mixer.Sound(buffer=samples)
    _initialized = True


def start_beep():
    """Start a looping beep while the sound timer is active."""
    global _beep_playing

    initialize_sound()

    if not _beep_playing:
        _sound.play(loops=-1)
        _beep_playing = True


def stop_beep():
    """Stop the beep when the sound timer reaches zero."""
    global _beep_playing

    if _beep_playing and _sound is not None:
        _sound.stop()
        _beep_playing = False
