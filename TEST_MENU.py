import pygame_menu

from SETTINGS import (
    SCREEN_SETTINGS,
    MENU_BG_COLOR,
    MENU_TEAL,
    MENU_GOLD,
    MENU_PANEL_COLOR,
    MENU_TEXT_COLOR,
    MENU_MUTED_COLOR,
    MENU_BORDER_COLOR,
)

from ASSETS import THEME

class Menu:
    def __init__(self):
        self.action = None

        self.menu = pygame_menu.Menu(
            title="MAZE",
            width=SCREEN_SETTINGS["WIDTH"],
            height=SCREEN_SETTINGS["HEIGHT"],
            theme=THEME,
            onclose=self.QUIT_GAME,
            mouse_motion_selection=True,
        )

        # Subtitle and tagline
        self.menu.add.label(
            "PROTOTYPE:01",
            font_color=MENU_MUTED_COLOR,
            font_size=22,
        )

        self.menu.add.label(
            "THE LABYRINTH AWAITS",
            font_color=MENU_MUTED_COLOR,
            font_size=18,
        )

        # Start button
        self.menu.add.button(
            "START GAME",
            self.START_GAME,
            background_color=MENU_TEAL,
            font_color=MENU_TEXT_COLOR,
            border_color=MENU_TEAL,
            border_width=2,
            font_size=26,
            padding=(16, 80),
        )

        self.menu.add.label(
            "ENTER THE MAZE",
            font_color=MENU_GOLD,
            font_size=14,
        )

        # Level Select: visual only for now
        self.menu.add.button(
            "LEVEL SELECT",
            None,
            background_color=MENU_PANEL_COLOR,
            font_color=MENU_MUTED_COLOR,
            border_color=MENU_BORDER_COLOR,
            border_width=1,
            font_size=22,
            padding=(14, 80),
        )

        # Settings: visual only for now
        self.menu.add.button(
            "SETTINGS",
            None,
            background_color=MENU_PANEL_COLOR,
            font_color=MENU_MUTED_COLOR,
            border_color=MENU_BORDER_COLOR,
            border_width=1,
            font_size=22,
            padding=(14, 80),
        )

        # Footer labels
        version = self.menu.add.label(
            "VERSION 01.0",
            font_color=MENU_MUTED_COLOR,
            font_size=13,
        )

        version.set_float(True, origin_position=True)
        version.translate(
            24,
            SCREEN_SETTINGS["HEIGHT"] - 34,
        )

        ready = self.menu.add.label(
            "READY TO EXPLORE",
            font_color=MENU_TEAL,
            font_size=13,
        )

        ready.set_float(True, origin_position=True)
        ready.translate(
            SCREEN_SETTINGS["WIDTH"] - ready.get_width() - 24,
            SCREEN_SETTINGS["HEIGHT"] - 34,
        )

        self.menu.center_content()

    def START_GAME(self):
        self.action = "START"

    def QUIT_GAME(self):
        self.action = "QUIT"