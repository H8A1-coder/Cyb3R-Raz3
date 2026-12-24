import pygame
from SETTINGS import (
                      TIME_SETTINGS,
                      HUD_SETTINGS, 
                      MOVE_SETTINGS,
                      SCREEN_SETTINGS)
from ASSETS import IMAGES, FONTS

class HUD():
    def __init__(self):
        pass

    def Draw_HUD(self, moves, elapsed_time, best_moves, best_time, border_color = HUD_SETTINGS["COLOR"]):
        # HORIZONTAL BORDER
        pygame.draw.line(
            IMAGES["SCREEN"],
            border_color,
            (HUD_SETTINGS["BORDER_X"], HUD_SETTINGS["HEIGHT"]),
            (SCREEN_SETTINGS["WIDTH"], HUD_SETTINGS["HEIGHT"]),
            HUD_SETTINGS["WIDTH"]
        )
        # VERTICAL BORDER
        pygame.draw.line(
            IMAGES["SCREEN"],
            border_color,
            (HUD_SETTINGS["HUD_2_X"], HUD_SETTINGS["HUD_2_Y"]),
            (HUD_SETTINGS["HUD_2_X"], HUD_SETTINGS["HUD_2_Y"] + HUD_SETTINGS["HUD_2_HEIGHT"]),
            HUD_SETTINGS["HUD_2_WIDTH"]
        )

        # CURRENT MOVES
        moves_text = FONTS["HUD_FONT"].render(
            f"MOVES: {moves}",
            True,
            MOVE_SETTINGS["COLOR"]
        )
        IMAGES["SCREEN"].blit(moves_text,
        (MOVE_SETTINGS["X"], MOVE_SETTINGS["Y"]))

        # CURRENT TIME
        time_text = FONTS["HUD_FONT"].render(
            f"TIME: {elapsed_time:.2f}",
            True,
            TIME_SETTINGS["COLOR"]
        )
        IMAGES["SCREEN"].blit(time_text,
        (TIME_SETTINGS["X"], TIME_SETTINGS["Y"]))

        # BEST MOVES
        best_moves_display = (
            str(best_moves) if best_moves is not None else "N/A"
        )
        best_moves_text = FONTS["HUD_FONT"].render(
            f"BEST MOVE: {best_moves_display}",
            True,
            MOVE_SETTINGS["BEST_MOVES_COLOR"]
        )
        IMAGES["SCREEN"].blit(
            best_moves_text,
            (MOVE_SETTINGS["BEST_MOVES_X"], MOVE_SETTINGS["BEST_MOVES_Y"])
        )

        # BEST TIME
        best_time_display = (
            f"{best_time:.2f}" if best_time is not None else "N/A"
        )
        best_time_text = FONTS["HUD_FONT"].render(
            f"BEST TIME: {best_time_display}",
            True,
            TIME_SETTINGS["BEST_TIME_COLOR"]
        )
        IMAGES["SCREEN"].blit(
            best_time_text,
            (TIME_SETTINGS["BEST_TIME_X"], TIME_SETTINGS["BEST_TIME_Y"])
        )