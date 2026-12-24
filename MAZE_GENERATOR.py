import random
from SETTINGS import DFS_SETTINGS, LEVEL_CONFIGS

def initialize_grid():
    global maze
    maze = []

    for row in range(DFS_SETTINGS["HEIGHT"]):
        if row < DFS_SETTINGS["HUD_ROWS"]:
            maze.append(["."] * DFS_SETTINGS["WIDTH"])
        else:
            maze.append(["#"] * DFS_SETTINGS["WIDTH"])


# CREATE 2x2 ROOMS
def create_rooms():
    for room_row in range(DFS_SETTINGS["ROOM_ROWS"]):
        for room_col in range(DFS_SETTINGS["ROOM_COLS"]):
            row = DFS_SETTINGS["HUD_ROWS"] + room_row * 3
            col = room_col * 3

            for dy in range(2):
                for dx in range(2):
                    if (
                        row + dy < DFS_SETTINGS["HEIGHT"]
                        and col + dx < DFS_SETTINGS["WIDTH"]
                    ):
                        maze[row + dy][col + dx] = "."


# DFS - CONNECT ALL ROOMS
def generate_paths():
    global visited, stack, neighbours

    visited = {(0, 0)}
    stack = [(0, 0)]

    while stack:
        room_row, room_col = stack[-1]
        neighbours = []

        # FIND UNVISITED NEIGHBOURS
        for dr, dc in [
            (0, 1),
            (0, -1),
            (1, 0),
            (-1, 0),
        ]:
            next_row = room_row + dr
            next_col = room_col + dc

            if (
                0 <= next_row < DFS_SETTINGS["ROOM_ROWS"]
                and 0 <= next_col < DFS_SETTINGS["ROOM_COLS"]
                and (next_row, next_col) not in visited
            ):
                neighbours.append((next_row, next_col))

        # BACKTRACK
        if not neighbours:
            stack.pop()
            continue

        # CHOOSE RANDOM NEIGHBOUR
        next_row, next_col = random.choice(neighbours)

        # CONNECT RIGHT
        if next_col > room_col:
            for dy in range(2):
                maze[
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 + dy
                ][room_col * 3 + 2] = "."

        # CONNECT LEFT
        elif next_col < room_col:
            for dy in range(2):
                maze[
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 + dy
                ][room_col * 3 - 1] = "."

        # CONNECT DOWN
        elif next_row > room_row:
            for dx in range(2):
                maze[
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 + 2
                ][room_col * 3 + dx] = "."

        # CONNECT UP
        elif next_row < room_row:
            for dx in range(2):
                maze[
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 - 1
                ][room_col * 3 + dx] = "."

        visited.add((next_row, next_col))
        stack.append((next_row, next_col))


# ADD EXTRA PASSAGES
def add_extra_passages(extra_passages=None):
    if extra_passages is None:
        extra_passages = DFS_SETTINGS["EXTRA_PASSAGES"]

    extra_candidates = []
    for r in range(DFS_SETTINGS["ROOM_ROWS"]):
        for c in range(DFS_SETTINGS["ROOM_COLS"]):

            if c + 1 < DFS_SETTINGS["ROOM_COLS"]:
                extra_candidates.append((r, c, 0, 1))

            if r + 1 < DFS_SETTINGS["ROOM_ROWS"]:
                extra_candidates.append((r, c, 1, 0))

    random.shuffle(extra_candidates)
    extra_count = 0

    for room_row, room_col, dr, dc in extra_candidates:
        if extra_count >= extra_passages:
            break

        # RIGHT CONNECTION
        if dc == 1:
            wall_cells = [
                (
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 + dy,
                    room_col * 3 + 2,
                )
                for dy in range(2)
            ]

        # DOWN CONNECTION
        else:
            wall_cells = [
                (
                    DFS_SETTINGS["HUD_ROWS"] + room_row * 3 + 2,
                    room_col * 3 + dx,
                )
                for dx in range(2)
            ]

        # OPEN ONLY CLOSED CONNECTIONS
        if all(maze[r][c] == "#" for r, c in wall_cells):
            for r, c in wall_cells:
                maze[r][c] = "."

            extra_count += 1
# GENERATE THE MAZE WHEN CALLED
def generate_maze(level=1):
    global start_row, start_col
    global PLAYER_SPAWNPOINT_X, PLAYER_SPAWNPOINT_Y
    global exit_row, exit_col, GOAL_X, GOAL_Y

    initialize_grid()
    create_rooms()
    generate_paths()

    # SELECT THE CURRENT LEVEL'S DIFFICULTY
    level_config = LEVEL_CONFIGS.get(level, LEVEL_CONFIGS[10])
    add_extra_passages(level_config["EXTRA_PASSAGES"])

    # SET START
    start_row = DFS_SETTINGS["HUD_ROWS"]
    start_col = 0
    maze[start_row][start_col] = "S"

    # PLAYER SPAWN
    cell_size = DFS_SETTINGS["CELL_SIZE"]
    PLAYER_SPAWNPOINT_X = start_col * cell_size
    PLAYER_SPAWNPOINT_Y = start_row * cell_size

    # MAZE DIMENSIONS
    height = DFS_SETTINGS["HEIGHT"]
    width = DFS_SETTINGS["WIDTH"]

    # EXIT CORRIDOR
    exit_row = height - 2
    exit_col = width - 1
    bottom_row = height - 1

    # OPEN THE TWO RIGHTMOST CELLS IN THE CORRIDOR
    for row in (height - 3, exit_row):
        for col in range(width - 2, width):
            maze[row][col] = "."

    # LEAVE A TWO-CELL-WIDE OPENING FOR THE PLAYER
    for col in range(width - 2, width):
        maze[bottom_row][col] = "."

    # PLACE THE GOAL
    maze[bottom_row][exit_col] = "E"
    GOAL_X = exit_col * cell_size
    GOAL_Y = bottom_row * cell_size