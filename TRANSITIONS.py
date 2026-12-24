import pytweening
import pygame
import random
from SETTINGS import TRANSITION_SETTINGS

class TRANSITION:
# 1.0 --  ANIMATION COMPLETED 
# 0.5 -- ANIMATION HALF COMPLETE 
# 0.0 -- ANIMATION STARTED 
    def __init__(self):

        self.old_frame = None
        self.effect = None
        self.start_time = 0
        self.duration = 0

    def start(self, screen, effect):

        # CREATE A COPY IF STARTING FRAME & SELECT EFFECT & SET A TIME FOR TRANSITION TO START 
        self.old_frame = screen.copy()
        self.effect = effect
        self.start_time = pygame.time.get_ticks()
        # IF CHOOSEN EFFECT IS SLIDE
        if effect == "slide":
            self.duration = TRANSITION_SETTINGS["SLIDE_DURATION"] ## SET TIME DELAY 
        # IF CHOSEN EFFECT IS GLITCH 
        elif effect == "glitch":
            self.duration = TRANSITION_SETTINGS["GLITCH_DURATION"] ## SET DELAY TIME 
        else: ## DENY FALSE TRANSITIONS  
            raise ValueError(
                f"Unknown transition effect: {effect}"
        )
    def get_progress(self):

        # CHECK IF TRANSITION IS COMPLETE
        if self.old_frame is None:
            return 1.0
        elapsed = pygame.time.get_ticks() - self.start_time ## TIME SINCE START OF TRANSITION 
        raw_progress = max( # PROGRESS OMPLETED  MAX = 1.0 & MIN = 0.0 
            0.0,
            min(1.0, elapsed / self.duration),
        ) # TRANSITION STARTS GENTLY 
        return pytweening.easeInOutCubic(raw_progress)

    def draw(self, screen):
        ## CHECK IF ANIMATION IS ACTIVE 
        if self.old_frame is None:
            return
        progress = self.get_progress()
        # SLIDE TRANSITION
        if self.effect == "slide":
            offset = int(screen.get_width() * progress) # SLOWLY CHANGES FOR A SMOOTH TRANSITION 
                                                        ## PROGRESS = 0 THEN OFFSET = 0 AND SO ON 
            screen.blit(
                self.old_frame,
                (-offset, 0),
            )
        # GLITCH TRANSITION
        elif self.effect == "glitch":
            remaining = 1.0 - progress # DENSE AT START SLOWLY LINES DISAPPEAR INTO NEXT SCREEN 
            width, height = screen.get_size()
            strip_count = int(TRANSITION_SETTINGS["GLITCH_STRIP_COUNT"] * remaining)
            ## RANDOMIZE STRIP COUNT TO MAKE IT LOOK GLITCHED 
            for _ in range(strip_count):
                y = random.randrange(height)
                strip_height = min(
                    random.randint(TRANSITION_SETTINGS["GLITCH_MIN_STRIP_HEIGHT"], TRANSITION_SETTINGS["GLITCH_MAX_STRIP_HEIGHT"]),
                    height - y,
                )
                max_offset = int(TRANSITION_SETTINGS["GLITCH_MAX_OFFSET"] * remaining)
                offset = random.randint(
                    -max_offset,
                    max_offset,
                )
                strip = self.old_frame.subsurface(
                    (0, y, width, strip_height)
                ).copy()

                tint = pygame.Surface(strip.get_size(), pygame.SRCALPHA)
                tint.fill((
                    *TRANSITION_SETTINGS["GLITCH_TINT_COLOR"],
                    TRANSITION_SETTINGS["GLITCH_TINT_ALPHA"],
                ))
                strip.blit(tint, (0, 0))

                strip.set_alpha(int(TRANSITION_SETTINGS["GLITCH_ALPHA"] * remaining))
                screen.blit(
                strip,
                (offset, y),
                )
        # FINISH TRANSITION
        if progress >= 1.0:
            self.old_frame = None
            self.effect = None
    # WARNING SIGN FADE 
def fade_out_surface(
    surface,
    elapsed_ms,
    fade_start_ms=TRANSITION_SETTINGS["WARNING_FADE_START"],
    end_ms=TRANSITION_SETTINGS["WARNING_FADE_END"],
):
    if end_ms <= fade_start_ms:
        raise ValueError(
            "end_ms must be greater than fade_start_ms"
        )

    if elapsed_ms <= fade_start_ms:
        alpha = 255
    else:
        progress = min(
            1.0,
            (elapsed_ms - fade_start_ms)
            / (end_ms - fade_start_ms),
        )
        alpha = int(255 * (1.0 - progress))

    surface.set_alpha(alpha)
    return surface