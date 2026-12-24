import pygame
pygame.font.init()
pygame.mixer.init()
from SETTINGS import SCREEN_SETTINGS, BG_VOLUME, PLAYER_SETTINGS, TRAIL_SETTINGS, MOVE_SETTINGS
import pygame_menu
from SETTINGS import (
    NEON_LABYRINTH_PALETTE,
    FONT_FILE
)
#CUSTOM THEME DESIGN
THEME = pygame_menu.themes.THEME_DARK.copy()
THEME.background_color = NEON_LABYRINTH_PALETTE["MENU_BG_COLOR"]
THEME.title_background_color = NEON_LABYRINTH_PALETTE["MENU_BG_COLOR"]
THEME.title_font_color = NEON_LABYRINTH_PALETTE["MENU_TEXT_COLOR"]
THEME.title_font_size = 44
THEME.title_font = FONT_FILE
THEME.title_font_shadow = False
THEME.title_font_shadow_color = NEON_LABYRINTH_PALETTE["MENU_TEAL"]
THEME.title_close_button = True
THEME.title_close_button_background_color = NEON_LABYRINTH_PALETTE["MENU_EXIT_COLOR"]
THEME.widget_background_color = NEON_LABYRINTH_PALETTE["MENU_PANEL_COLOR"]
THEME.widget_font_color = NEON_LABYRINTH_PALETTE["MENU_TEXT_COLOR"]
THEME.widget_font_size = 24
THEME.widget_font = FONT_FILE
THEME.widget_padding = (20, 30)
THEME.widget_border_color = NEON_LABYRINTH_PALETTE["MENU_BORDER_COLOR"]
THEME.widget_border_width = 5
THEME.selection_color = NEON_LABYRINTH_PALETTE["MENU_TEAL"]
THEME.widget_font_antialias = True
screen = pygame.display.set_mode(
    (SCREEN_SETTINGS["WIDTH"], SCREEN_SETTINGS["HEIGHT"]),
    pygame.SCALED | pygame.FULLSCREEN
)
pygame.display.set_caption("Cyb3R Raz3")

#FONTS
HUD_FONT =pygame.font.Font("audiowide-UI.ttf", 30)
FONT = pygame.font.Font("audiowide-UI.ttf" , 80)
START_FONT = pygame.font.Font("audiowide-UI.ttf",20)
QUIT_FONT = pygame.font.Font("audiowide-UI.ttf",10)

#IMAGE
player_img = pygame.image.load("cube.png")
player_img = pygame.transform.scale(player_img, (PLAYER_SETTINGS["WIDTH"], PLAYER_SETTINGS["HEIGHT"]))
arcane_sheet = pygame.image.load("fire_bolt.png").convert_alpha()
trail_frames = []
# LOAD TRAIL ANIMATION FRAMES
for row in range(2):
    for col in range(8):
        frame = arcane_sheet.subsurface(
            col * TRAIL_SETTINGS["FRAME_WIDTH"],
            row * TRAIL_SETTINGS["FRAME_HEIGHT"],
            TRAIL_SETTINGS["FRAME_WIDTH"],
            TRAIL_SETTINGS["FRAME_HEIGHT"]
        )
        trail_frames.append(frame)

IMAGES = {
    "PLAYER": player_img,
    "SCREEN": screen,
    "TRAIL_FRAMES": trail_frames
}
MUSIC = {
    "FILE": "BG.mp3",
    "VOLUME": BG_VOLUME,
    "LOOP": -1,
}
# LOAD AND PLAY MUSIC
pygame.mixer.music.load(MUSIC["FILE"])
pygame.mixer.music.set_volume(MUSIC["VOLUME"])
pygame.mixer.music.play(MUSIC["LOOP"])
# THEME = pygame_menu.themes.THEME_DARK

FONTS = {
    "HUD_FONT": HUD_FONT,
    "FONT": FONT,
    "START_FONT": START_FONT,
    "QUIT_FONT": QUIT_FONT
}
from SETTINGS import WORLD_PALETTES

def get_world_theme(world = 1):
    pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])
    t = pygame_menu.themes.THEME_DARK.copy()
    t.background_color = pal["MENU_BG_COLOR"]
    t.title_background_color = pal["MENU_BG_COLOR"]
    t.title_font_color = pal["MENU_TEXT_COLOR"]
    t.title_font_size = 64
    t.title_font = FONT_FILE
    t.title_font_shadow = False
    t.title_close_button = False
    t.title_close_button_background_color = NEON_LABYRINTH_PALETTE["MENU_EXIT_COLOR"]
    t.widget_background_color = pal["MENU_PANEL_COLOR"]
    t.widget_font_color = pal["MENU_TEXT_COLOR"]
    t.widget_font_size = 24
    t.widget_font = FONT_FILE
    t.widget_padding = (20, 30)
    t.widget_border_color = pal["MENU_BORDER_COLOR"]
    t.widget_border_width = 5
    t.selection_color = pal["MENU_TEAL"]
    t.widget_font_antialias = True
    return t
