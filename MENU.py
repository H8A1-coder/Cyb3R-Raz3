import pygame_menu
from SETTINGS import SCREEN_SETTINGS, WORLD_PALETTES
from ASSETS import get_world_theme

class Menu:
    def __init__(self, world=1):
        self.world = world
        self.action = None
        self.selected_level = 1
        self.locked_message = ""
        self.locked_message_time = 0

        pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])
        world_theme = get_world_theme(world)

        # MAIN MENU
        self.menu = pygame_menu.Menu(
            title="Cyb3R Raz3",
            width=SCREEN_SETTINGS["WIDTH"],
            height=SCREEN_SETTINGS["HEIGHT"],
            theme=world_theme,
        )
        world_banner = "WORLD 1 : FRACTUR3D MATRIX" if world == 1 else "WORLD 2 : BEYOND THE ECLIPSE"
        self.world_label = self.menu.add.label(
            world_banner,
            font_size=28,
            font_color=pal["BANNER_TEXT"],
            background_color=pal["BANNER_BG"],
        )
        self.world_label.translate(0, -65)

        start_btn = self.menu.add.button(
            "START GAME",
            self.START_GAME,
            font_size=30,
            padding=(20, 48),
        )
        start_btn.translate(0, -20)

        worlds_btn = self.menu.add.button(
            "WORLDS",
            self.SELECT_WORLDS,
            font_size=22,
            padding=(14, 42),
        )
        worlds_btn.translate(0, 8)

        levels_btn = self.menu.add.button(
            "LEVELS",
            self.SELECT_LEVELS,
            font_size=22,
            padding=(14, 46),
        )
        levels_btn.translate(0, 26)

        quit_btn = self.menu.add.button(
            "QUIT GAME",
            self.QUIT_GAME,
            font_size=20,
            padding=(12, 34),
        )
        quit_btn.translate(0, 50)

        # LEVEL CLEARED MENU
        level_theme = get_world_theme(world)
        level_theme.title = False

        self.level_menu = pygame_menu.Menu(
            title="",
            width=SCREEN_SETTINGS["WIDTH"],
            height=SCREEN_SETTINGS["HEIGHT"],
            theme=level_theme,
        )
        level_title = self.level_menu.add.label(
            "LEVEL CLEARED!",
            font_size=44,
            font_color=pal["MENU_TEXT_COLOR"],
            background_color=pal["BANNER_BG"],
        )
        level_title.set_float(True, origin_position=True)
        level_title.translate((SCREEN_SETTINGS["WIDTH"] - level_title.get_width()) // 2, 20)

        next_button = self.level_menu.add.button("NEXT LEVEL", self.CONTINUE, font_size=26, padding=(14, 38))
        menu_button = self.level_menu.add.button("BACK TO MENU", self.MAIN_MENU, font_size=22, padding=(12, 32))
        quit_button = self.level_menu.add.button("QUIT GAME", self.LEVEL_QUIT, font_size=20, padding=(10, 28))
        next_button.translate(0, -45)
        menu_button.translate(0, -25)
        quit_button.translate(0, -5)

        # WORLD COMPLETED MENU
        end_theme = get_world_theme(world)
        end_theme.title = False
        self.end_menu = pygame_menu.Menu(
            title="",
            width=SCREEN_SETTINGS["WIDTH"],
            height=SCREEN_SETTINGS["HEIGHT"],
            theme=end_theme,
        )
        self.end_title = self.end_menu.add.label(
            f"WORLD - 0{world} CLEARED",
            font_size=44,
            font_color=pal["MENU_TEXT_COLOR"],
            background_color=pal["BANNER_BG"],
        )
        self.end_title.set_float(True, origin_position=True)
        self.end_title.translate((SCREEN_SETTINGS["WIDTH"] - self.end_title.get_width()) // 2, 20)

        if world < 2:
            next_world_btn = self.end_menu.add.button("NEXT WORLD", self.NEXT_WORLD, font_size=26, padding=(14, 38))
            next_world_btn.translate(0, -55)

        restart_button = self.end_menu.add.button(f"RESTART WORLD {world}", self.RESTART, font_size=22, padding=(12, 32))
        restart_button.translate(0, -35)

        quit_button = self.end_menu.add.button("QUIT GAME", self.END_QUIT, font_size=20, padding=(10, 28))
        quit_button.translate(0, -15)

    def START_GAME(self):
        self.action = "START"

    def QUIT_GAME(self):
        self.action = "QUIT"

    def LEVEL_QUIT(self):
        self.action = "QUIT"

    def CONTINUE(self):
        self.action = "CONTINUE"

    def RESTART(self):
        self.action = "RESTART"

    def END_QUIT(self):
        self.action = "QUIT"

    def SELECT_LEVELS(self):
        self.action = "SELECTION"

    def SELECT_WORLDS(self):
        self.action = "WORLDS"

    def MAIN_MENU(self):
        self.action = "MAIN_MENU"

    def NEXT_WORLD(self):
        self.action = "NEXT_WORLD"
