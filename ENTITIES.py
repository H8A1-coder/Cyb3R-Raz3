import pygame
from SETTINGS import (
    PLAYER_SETTINGS,
    EXTRAS,
    SCREEN_SETTINGS,
    WALL_SETTINGS,
    HUD_SETTINGS,
    TRAIL_SETTINGS,
    PLAYER_HITBOX_SETTINGS,
    TRAIL_SPEED,
)
from COLLISION import Collision
from ASSETS import IMAGES

class Player:
    def __init__(self, x, y, image):
        self.x = x
        self.y = y

        self.w = PLAYER_SETTINGS["WIDTH"]
        self.h = PLAYER_SETTINGS["HEIGHT"]
        self.v = PLAYER_SETTINGS["SPEED"]
        self._step_accum = 0.0

        self.image = image
        self.collision = Collision()

        self.rect = pygame.Rect(x, y, self.w, self.h)
        self.hitbox = pygame.Rect(
            x + PLAYER_HITBOX_SETTINGS["OFFSET_X"],
            y + PLAYER_HITBOX_SETTINGS["OFFSET_Y"],
            PLAYER_HITBOX_SETTINGS["WIDTH"],
            PLAYER_HITBOX_SETTINGS["HEIGHT"],
        )

    def _sync_hitbox(self):
        self.hitbox.topleft = (
            self.rect.x + PLAYER_HITBOX_SETTINGS["OFFSET_X"],
            self.rect.y + PLAYER_HITBOX_SETTINGS["OFFSET_Y"],
        )

    def Move_Player(self, keys, walls, dt=1/240):
        Move = False

        def try_step(dx, dy):
            nonlocal Move

            next_x = self.x + dx
            next_y = self.y + dy

            if next_x < 0 or next_x > SCREEN_SETTINGS["WIDTH"] - self.w:
                return False
            if next_y < HUD_SETTINGS["HEIGHT"] or next_y > SCREEN_SETTINGS["HEIGHT"] - self.h:
                return False

            next_hitbox = self.hitbox.move(dx, dy)
            if self.collision.Check_Collision(next_hitbox, walls):
                return False

            self.x = next_x
            self.y = next_y
            self.rect.topleft = (self.x, self.y)
            self.hitbox = next_hitbox
            Move = True
            return True

        directions = (
            (EXTRAS["KEY"]["LEFT"], -1, 0),
            (EXTRAS["KEY"]["RIGHT"], 1, 0),
            (EXTRAS["KEY"]["UP"], 0, -1),
            (EXTRAS["KEY"]["DOWN"], 0, 1),
        )

        self._step_accum += self.v * dt * 240.0
        steps = int(self._step_accum)
        self._step_accum -= steps

        corner_tolerance = 24

        if steps > 0:
            blocked_dirs = []
            for key, dx, dy in directions:
                if keys[key]:
                    for _ in range(steps):
                        if not try_step(dx, dy):
                            blocked_dirs.append((dx, dy))
                            break

            for dx, dy in blocked_dirs:
                perp_dirs = ((0, -1), (0, 1)) if dx != 0 else ((-1, 0), (1, 0))
                for _ in range(steps):
                    if try_step(dx, dy):
                        continue
                    snapped = False
                    for offset in range(1, corner_tolerance + 1):
                        for px, py in perp_dirs:
                            if (px == -1 and keys[EXTRAS["KEY"]["RIGHT"]]) or (px == 1 and keys[EXTRAS["KEY"]["LEFT"]]):
                                continue
                            if (py == -1 and keys[EXTRAS["KEY"]["DOWN"]]) or (py == 1 and keys[EXTRAS["KEY"]["UP"]]):
                                continue

                            test_box = self.hitbox.move(dx + px * offset, dy + py * offset)
                            if not self.collision.Check_Collision(test_box, walls):
                                if try_step(px, py):
                                    snapped = True
                                    break
                        if snapped:
                            break
                    if not snapped:
                        break

        return Move

    def Draw_Player(self):
        IMAGES["SCREEN"].blit(self.image, self.rect)

class Wall:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.rect = pygame.Rect(x, y, w, h)

    def Draw_Wall(self, color=WALL_SETTINGS["COLOR"]):
        pygame.draw.rect(IMAGES["SCREEN"], color, self.rect)

class Trail:
    def __init__(self):
        self.frame = 0
        self.timer = 0
        self.direction = "right"

    def Update_Trail(self, dt=1/240):
        self.timer += TRAIL_SPEED * dt * 240.0

        if self.timer >= 4:
            self.frame += 1
            self.timer = 0

            if self.frame >= len(IMAGES["TRAIL_FRAMES"]):
                self.frame = 0

    def Set_Direction(self, direction):
        self.direction = direction

    def Draw_Trail(self, player):
        trail_width = int(TRAIL_SETTINGS["OFFSET_WIDTH"] * TRAIL_SETTINGS["SCALE"])
        trail_height = int(TRAIL_SETTINGS["OFFSET_HEIGHT"] * TRAIL_SETTINGS["SCALE"])

        trail_img = IMAGES["TRAIL_FRAMES"][self.frame]

        if self.direction == "left":
            trail_img = pygame.transform.flip(trail_img, True, False)
        elif self.direction in ("up", "down"):
            trail_img = pygame.transform.rotate(trail_img, TRAIL_SETTINGS["TRAIL_ROTATION"])

        trail_img = pygame.transform.scale(trail_img, (trail_width, trail_height))

        if self.direction == "right":
            trail_x = player.x - trail_width + TRAIL_SETTINGS["OFFSET_X"] * TRAIL_SETTINGS["SCALE"]
            trail_y = player.y + (player.h - trail_img.get_height()) // 2
        elif self.direction == "left":
            trail_x = player.x + player.w - TRAIL_SETTINGS["OFFSET_X"] * TRAIL_SETTINGS["SCALE"]
            trail_y = player.y + (player.h - trail_img.get_height()) // 2
        elif self.direction in ("up", "down"):
            trail_x = player.x + (player.w - trail_img.get_width()) // 2
            trail_y = player.y + player.h - TRAIL_SETTINGS["OFFSET_Y"] * TRAIL_SETTINGS["SCALE"]

        IMAGES["SCREEN"].blit(trail_img, (trail_x, trail_y))
