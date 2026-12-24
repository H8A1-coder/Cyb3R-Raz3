import pygame
from types import SimpleNamespace
from RECORDS import load_level_records
import MAZE_GENERATOR
from SETTINGS import (
    DFS_SETTINGS,
)
from ASSETS import IMAGES
from ENTITIES import Player, Wall, Trail
from HUD import HUD
from GAME_TRACKER import GameTracker
from MENU import Menu
from DRAW import create_goal_rect

def initialize_game(level = 1):
    best_moves, best_time = load_level_records(level)
    # Generate maze
    MAZE_GENERATOR.generate_maze(level)
    maze = MAZE_GENERATOR.maze

    cell_size = DFS_SETTINGS["CELL_SIZE"]

    # Player spawn point
    spawn_x = MAZE_GENERATOR.PLAYER_SPAWNPOINT_X
    spawn_y = MAZE_GENERATOR.PLAYER_SPAWNPOINT_Y

    # Goal position
    goal_x = MAZE_GENERATOR.GOAL_X
    goal_y = MAZE_GENERATOR.GOAL_Y

    # Create walls
    walls = []
    for row, cells in enumerate(maze):
        for col, cell in enumerate(cells):
            if cell == "#":
                wall = Wall(
                    col * cell_size,
                    row * cell_size,
                    cell_size,
                    cell_size,
                )
                walls.append(wall)
    # Create game objects
    player = Player(
        spawn_x,
        spawn_y,
        IMAGES["PLAYER"],
    )
    trail = Trail()
    hud = HUD()
    screen = IMAGES["SCREEN"]
    goal_rect = create_goal_rect(
        goal_x,
        goal_y,
        cell_size,
    )
    tracker = GameTracker()
    menu = Menu()
    clock = pygame.time.Clock()

    # Return initialized 
    return SimpleNamespace(
        walls = walls,
        best_moves = best_moves,
        best_time = best_time,
        player = player,
        trail  = trail,
        hud = hud,
        screen = screen,
        goal_rect = goal_rect,
        tracker = tracker,
        menu = menu,
        clock = clock,
    )
def load_level(level):
    game = initialize_game(level)
    return (
        game.walls,
        game.best_moves,
        game.best_time,
        game.player,
        game.trail,
        game.hud,
        game.screen,
        game.goal_rect,
        game.tracker,
        game.menu,
        game.clock,
    )