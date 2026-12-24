import pygame

class GameTracker:
    DIRECTION_KEYS = {
        pygame.K_LEFT: "left",
        pygame.K_RIGHT: "right",
        pygame.K_UP: "up",
        pygame.K_DOWN: "down",
    }

    def __init__(self):
        self.start_ticks = None
        self.elapsed_time = 0.0
        self.moves = 0

        self.direction = None
        self.path = []
        self.last_position = None

    def start(self, player):
        self.start_ticks = pygame.time.get_ticks()
        self.elapsed_time = 0.0
        self.moves = 0
        self.direction = None
        self.path = []

        self.last_position = (
            player.x,
            player.y,
        )
        self.path.append({
            "time": 0.0,
            "x": player.x,
            "y": player.y,
            "directions": [],
        })

    def update(self, player, pressed_key = None, keys = None):
        if self.start_ticks is None:
            self.start(player)
                       
        self.elapsed_time = (
            pygame.time.get_ticks() - self.start_ticks
        ) / 1000

        # Preserve the original trail-direction priority.
        if keys is not None:
            if keys[pygame.K_LEFT]:
                self.direction = "left"
            elif keys[pygame.K_RIGHT]:
                self.direction = "right"
            elif keys[pygame.K_UP]:
                self.direction = "up"
            elif keys[pygame.K_DOWN]:
                self.direction = "down"

        current_position = (
            player.x,
            player.y,
        )
        old_x, old_y = self.last_position
        new_x, new_y = current_position

        if current_position != self.last_position:
            directions = []

            if new_x < old_x:
                directions.append("left")
            elif new_x > old_x:
                directions.append("right")

            if new_y < old_y:
                directions.append("up")
            elif new_y > old_y:
                directions.append("down")

            if (
                pressed_key in self.DIRECTION_KEYS
                and directions
            ):
                self.moves += 1

            self.path.append({
                "time": round(self.elapsed_time, 3),
                "x": new_x,
                "y": new_y,
                "directions": directions,
            })

            self.last_position = current_position

        return self.moves, self.elapsed_time