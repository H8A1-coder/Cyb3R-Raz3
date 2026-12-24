import math
import os
import random
import pygame
from SETTINGS import (
    FONT_FILE,
    LEVEL_CLEARED_SETTINGS,
    HUD_SETTINGS,
    LEVEL_CONFIGS,
    NEON_LABYRINTH_PALETTE,
    WORLD_PALETTES,
    FOG_SETTINGS,
)
from ASSETS import IMAGES

_WORLD_PREVIEWS = {}
_SMOKE_PUFFS = []
_FOG_FRAME_IDX = 0.0
_PLAYER_AURA_BRUSH = None
_COC_CLOUD_BLANKET = None

def create_goal_rect(x, y, cell_size):
    return pygame.Rect(x, y, cell_size, cell_size)

def draw_goal(goal_rect, world=1):
    pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])
    return pygame.draw.rect(IMAGES["SCREEN"], pal["GOAL_COLOR"], goal_rect)

def draw_star_shape(screen, center, radius, filled=True, fill_color=(255, 255, 255), border_color=(60, 85, 95)):
    cx, cy = center
    inner = radius * 0.45
    pts = []
    for i in range(10):
        ang = math.radians(i * 36 - 90)
        r = radius if i % 2 == 0 else inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))

    if filled:
        pygame.draw.polygon(screen, fill_color, pts)
    else:
        pygame.draw.polygon(screen, (0, 0, 0), pts)
        pygame.draw.polygon(screen, border_color, pts, 2)

def draw_level_cleared(screen, level, total_moves, total_time, stars_earned=1, world=1):
    settings = LEVEL_CLEARED_SETTINGS
    pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])
    stats_font = pygame.font.Font(FONT_FILE, settings["STATS_FONT_SIZE"])

    center_x = screen.get_width() // 2
    star_y = 165
    for i in range(3):
        draw_star_shape(
            screen,
            (center_x + (i - 1) * 65, star_y),
            radius=24,
            filled=(i < stars_earned),
            fill_color=pal["MENU_ACCENT"],
            border_color=pal["MENU_BORDER_COLOR"],
        )

    time_display = f"{total_time:.1f}s" if isinstance(total_time, (int, float)) else str(total_time)
    stats_text = stats_font.render(
        f"MOVES: {total_moves}                TIME: {time_display}",
        True,
        pal["MENU_TEXT_COLOR"],
    )
    stats_x = (screen.get_width() - stats_text.get_width()) // 2
    screen.blit(stats_text, (stats_x, settings["STATS_Y"]))

def draw_redball_level_select(screen, world, unlocked_levels, stars_dict, mouse_pos):
    w, h = screen.get_size()
    pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])

    title_font = pygame.font.Font(FONT_FILE, 38)
    box_font = pygame.font.Font(FONT_FILE, 24)
    back_font = pygame.font.Font(FONT_FILE, 26)

    world_name = "WORLD 1: FRACTUR3D MATRIX" if world == 1 else "WORLD 2: BEYOND THE ECLIPSE"
    title_surf = title_font.render(f"SELECT LEV3L - {world_name}", True, pal["MENU_TEXT_COLOR"])
    screen.blit(title_surf, title_surf.get_rect(center=(w // 2, 70)))

    cols = 5
    box_size = 115
    gap_x = 45
    gap_y = 65
    total_w = cols * box_size + (cols - 1) * gap_x
    start_x = (w - total_w) // 2
    start_y = 165

    level_rects = {}
    for lvl in range(1, 11):
        row = (lvl - 1) // cols
        col = (lvl - 1) % cols
        x = start_x + col * (box_size + gap_x)
        y = start_y + row * (box_size + gap_y)
        rect = pygame.Rect(x, y, box_size, box_size)
        level_rects[lvl] = rect

        is_unlocked = (lvl == 1) or ((lvl - 1) in unlocked_levels)
        is_hover = rect.collidepoint(mouse_pos) and is_unlocked

        bg = pal["WALL_COLOR"] if is_hover else pal["MENU_PANEL_COLOR"]
        border = pal["MENU_ACCENT"] if is_hover else (
            pal["MENU_TEAL"] if is_unlocked else (45, 45, 55)
        )
        pygame.draw.rect(screen, bg, rect, border_radius=14)
        pygame.draw.rect(screen, border, rect, width=4, border_radius=14)

        label = f"LVL {lvl}" if is_unlocked else "LOCK"
        txt_col = pal["MENU_TEXT_COLOR"] if is_unlocked else (90, 95, 105)
        lbl = box_font.render(label, True, txt_col)
        screen.blit(lbl, lbl.get_rect(center=rect.center))

        earned = stars_dict.get(f"W{world}_{lvl}", 0)
        star_y = rect.bottom + 22
        for s in range(3):
            sx = rect.centerx + (s - 1) * 30
            draw_star_shape(
                screen,
                (sx, star_y),
                radius=11,
                filled=(s < earned),
                fill_color=pal["MENU_ACCENT"],
                border_color=pal["MENU_BORDER_COLOR"],
            )

    back_rect = pygame.Rect((w - 220) // 2, 615, 220, 55)
    b_hover = back_rect.collidepoint(mouse_pos)
    pygame.draw.rect(screen, pal["WALL_COLOR"] if b_hover else pal["MENU_PANEL_COLOR"], back_rect, border_radius=10)
    pygame.draw.rect(screen, pal["MENU_TEAL"], back_rect, width=3, border_radius=10)
    b_txt = back_font.render("BACK", True, pal["MENU_TEXT_COLOR"])
    screen.blit(b_txt, b_txt.get_rect(center=back_rect.center))

    return level_rects, back_rect

def _get_world_preview(world_num, size=(350, 180)):
    if world_num in _WORLD_PREVIEWS:
        return _WORLD_PREVIEWS[world_num]

    filename = f"world{world_num}_preview.png"
    if os.path.isfile(filename):
        img = pygame.image.load(filename).convert()
        img = pygame.transform.smoothscale(img, size)
    else:
        pal = WORLD_PALETTES.get(world_num, WORLD_PALETTES[1])
        img = pygame.Surface(size)
        img.fill(pal["SCREEN_COLOR"])
        pygame.draw.rect(img, pal["WALL_COLOR"], (20, 20, size[0] - 40, size[1] - 40), 12)
        pygame.draw.rect(img, pal["GOAL_COLOR"], (size[0] - 75, size[1] - 75, 25, 25))
    _WORLD_PREVIEWS[world_num] = img
    return img

def draw_worlds_carousel(screen, carousel_pos, target_world, completed_w1, completed_w2, stars_dict, mouse_pos, unlock_pct_req=75):
    w, h = screen.get_size()
    active_pal = WORLD_PALETTES.get(target_world, WORLD_PALETTES[1])

    title_font = pygame.font.Font(FONT_FILE, 42)
    num_font = pygame.font.Font(FONT_FILE, 22)
    name_font = pygame.font.Font(FONT_FILE, 26)
    stat_font = pygame.font.Font(FONT_FILE, 20)

    header = title_font.render("SELECT W0RLD", True, active_pal["MENU_TEXT_COLOR"])
    screen.blit(header, header.get_rect(center=(w // 2, 55)))

    w1_stars = sum(stars_dict.get(f"W1_{i}", 0) for i in range(1, 11))
    w2_stars = sum(stars_dict.get(f"W2_{i}", 0) for i in range(1, 11))

    w1_pct = int(round((w1_stars / 30) * 100))
    w2_pct = int(round((w2_stars / 30) * 100))
    w2_unlocked = w1_pct >= unlock_pct_req

    worlds = [
        {"num": 1, "tag": "WORLD 01", "name": "FRACTUR3D MATRIX",   "pct": w1_pct, "stars": w1_stars, "unlocked": True},
        {"num": 2, "tag": "WORLD 02", "name": "BEYOND THE ECLIPSE", "pct": w2_pct, "stars": w2_stars, "unlocked": w2_unlocked},
        {"num": 3, "tag": "WORLD 03", "name": "COMING SOON",        "pct": 0,      "stars": 0,        "unlocked": False},
    ]

    card_w, card_h = 430, 395
    card_rects = {}

    # Draw side cards first, center card last so it stays on top during slide!
    sorted_worlds = sorted(worlds, key=lambda item: -abs(item["num"] - carousel_pos))

    for wd in sorted_worlds:
        offset = wd["num"] - carousel_pos
        dist = abs(offset)
        if dist > 1.35:
            continue

        # Smoothly interpolate scale (1.0 at center -> 0.82 at side) and fade (255 -> 95)
        t = min(1.0, dist)
        scale = 1.0 - (0.18 * t)
        alpha = int(255 - (160 * t))
        is_center = (dist < 0.15)

        cw, ch = int(card_w * scale), int(card_h * scale)
        cx = int((w // 2) + offset * 430)
        cy = 315
        card_rect = pygame.Rect(0, 0, cw, ch)
        card_rect.center = (cx, cy)
        card_rects[wd["num"]] = (card_rect, wd["unlocked"])

        card_pal = WORLD_PALETTES.get(wd["num"], WORLD_PALETTES[1])
        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        is_hover = card_rect.collidepoint(mouse_pos)

        border_col = (
            card_pal["MENU_ACCENT"] if (is_center and is_hover)
            else (card_pal["MENU_TEAL"] if is_center else (55, 65, 75))
        )
        pygame.draw.rect(card_surf, card_pal["MENU_PANEL_COLOR"], (0, 0, card_w, card_h), border_radius=18)
        pygame.draw.rect(card_surf, border_col, (0, 0, card_w, card_h), width=4, border_radius=18)

        tag_surf = num_font.render(wd["tag"], True, card_pal["MENU_TEAL"])
        card_surf.blit(tag_surf, tag_surf.get_rect(center=(card_w // 2, 32)))

        name_surf = name_font.render(wd["name"], True, card_pal["MENU_TEXT_COLOR"])
        card_surf.blit(name_surf, name_surf.get_rect(center=(card_w // 2, 68)))

        preview_img = _get_world_preview(wd["num"], size=(350, 175))
        img_rect = preview_img.get_rect(center=(card_w // 2, 178))
        card_surf.blit(preview_img, img_rect)
        pygame.draw.rect(card_surf, border_col, img_rect, width=2)

        if wd["unlocked"]:
            comp_surf = stat_font.render(f"COMPLETION: {wd['pct']}%   ({wd['stars']}/30 STARS)", True, card_pal["MENU_ACCENT"])
            card_surf.blit(comp_surf, comp_surf.get_rect(center=(card_w // 2, 302)))

            bar_bg = pygame.Rect(45, 330, card_w - 90, 14)
            pygame.draw.rect(card_surf, (10, 12, 18), bar_bg, border_radius=7)
            if wd["pct"] > 0:
                fill_w = int((card_w - 90) * (wd["pct"] / 100))
                pygame.draw.rect(card_surf, card_pal["MENU_TEAL"], (45, 330, fill_w, 14), border_radius=7)
        else:
            lock_msg = f"NEED {unlock_pct_req}% IN W1 ({w1_pct}%)" if wd["num"] == 2 else "LOCKED - FUTURE UPDATE"
            lock_surf = stat_font.render(lock_msg, True, NEON_LABYRINTH_PALETTE["MENU_EXIT_COLOR"])
            card_surf.blit(lock_surf, lock_surf.get_rect(center=(card_w // 2, 320)))

        if scale < 0.999:
            card_surf = pygame.transform.smoothscale(card_surf, (cw, ch))
        if alpha < 255:
            card_surf.set_alpha(alpha)

        screen.blit(card_surf, card_rect.topleft)

    select_rect = pygame.Rect((w // 2) - 245, 555, 220, 55)
    back_rect = pygame.Rect((w // 2) + 25, 555, 220, 55)

    for r, label in [(select_rect, "SELECT"), (back_rect, "BACK")]:
        hov = r.collidepoint(mouse_pos)
        pygame.draw.rect(screen, active_pal["WALL_COLOR"] if hov else active_pal["MENU_PANEL_COLOR"], r, border_radius=10)
        pygame.draw.rect(screen, active_pal["MENU_TEAL"], r, width=3, border_radius=10)
        txt = stat_font.render(label, True, active_pal["MENU_TEXT_COLOR"])
        screen.blit(txt, txt.get_rect(center=r.center))

    return card_rects, select_rect, back_rect

def generate_fog_patches(level, screen_w, screen_h):
    cfg = LEVEL_CONFIGS.get(level, LEVEL_CONFIGS[10])
    count = cfg["FOG_PATCHES"]
    rad = cfg["FOG_RADIUS"]
    hud_h = HUD_SETTINGS["HEIGHT"]
    mx = FOG_SETTINGS["EDGE_MARGIN_X"]
    my = FOG_SETTINGS["EDGE_MARGIN_Y"]

    patches = []
    min_dist = rad * 2.4

    for _ in range(count):
        placed = False
        for _attempt in range(40):
            fx = random.randint(mx, screen_w - mx)
            fy = random.randint(hud_h + my, screen_h - my)
            if fx < 220 and fy < hud_h + 180:
                continue
            if all(math.hypot(fx - px, fy - py) >= min_dist for px, py, _ in patches):
                patches.append((fx, fy, rad))
                placed = True
                break
        if not placed:
            patches.append((random.randint(mx, screen_w - mx), random.randint(hud_h + my, screen_h - my), rad))

    return patches

def _load_cyber_fog_frames():
    global _SMOKE_PUFFS
    if _SMOKE_PUFFS:
        return _SMOKE_PUFFS

    cols = FOG_SETTINGS["SHEET_COLS"]
    rows = FOG_SETTINGS["SHEET_ROWS"]

    sheet = pygame.image.load(FOG_SETTINGS["IMAGE_FILE"]).convert()
    fw = sheet.get_width() // cols
    fh = sheet.get_height() // rows

    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(c * fw, r * fh, fw, fh)
            raw = sheet.subsurface(rect).copy()
            clean = pygame.Surface((fw, fh), pygame.SRCALPHA)

            for y in range(fh):
                for x in range(fw):
                    cr, cg, cb, _ = raw.get_at((x, y))
                    lum = max(cr, cg, cb)
                    if lum > 88:
                        t = min(1.0, (lum - 88) / 145.0)
                        alpha = int(min(255, (t ** 0.75) * 265))
                        red   = int(78 + t * 62)
                        green = int(68 + t * 54)
                        blue  = int(76 + t * 60)
                        clean.set_at((x, y), (red, green, blue, alpha))

            _SMOKE_PUFFS.append(clean)

    return _SMOKE_PUFFS

def _is_tile_blocked(check_rect, walls):
    for w in walls:
        if check_rect.colliderect(w.rect):
            return True
    return False

def _get_player_aura_brush(radius):
    global _PLAYER_AURA_BRUSH
    if _PLAYER_AURA_BRUSH is not None and _PLAYER_AURA_BRUSH.get_width() == radius * 2:
        return _PLAYER_AURA_BRUSH

    size = radius * 2
    brush = pygame.Surface((size, size), pygame.SRCALPHA)
    brush.fill((255, 255, 255, 255))

    clear_half = int(radius * 0.55)
    for half in range(radius, clear_half, -1):
        t = (half - clear_half) / max(1, (radius - clear_half))
        alpha = int(255 * (t ** 1.4))
        rect = pygame.Rect(radius - half, radius - half, half * 2, half * 2)
        pygame.draw.rect(brush, (255, 255, 255, alpha), rect, border_radius=14)

    inner_rect = pygame.Rect(radius - clear_half, radius - clear_half, clear_half * 2, clear_half * 2)
    pygame.draw.rect(brush, (255, 255, 255, 0), inner_rect, border_radius=12)
    _PLAYER_AURA_BRUSH = brush
    return brush

def _get_coc_cloud_blanket(puffs, maze_w, maze_h):
    global _COC_CLOUD_BLANKET
    if _COC_CLOUD_BLANKET is not None:
        return _COC_CLOUD_BLANKET

    pad = 40
    bw, bh = maze_w + pad * 2, maze_h + pad * 2
    blanket = pygame.Surface((bw, bh), pygame.SRCALPHA)
    blanket.fill((58, 50, 60, 255))

    rng = random.Random(42)
    step_x, step_y = 65, 55
    for y in range(-80, bh + 120, step_y):
        for x in range(-80, bw + 120, step_x):
            puff = rng.choice(puffs)
            size = rng.randint(300, 380)
            jx = x + rng.randint(-20, 20)
            jy = y + rng.randint(-18, 18)
            scaled = pygame.transform.smoothscale(puff, (size, size))
            scaled = pygame.transform.rotate(scaled, rng.choice([0, 90, 180, 270]))
            blanket.blit(scaled, scaled.get_rect(center=(jx, jy)))

    _COC_CLOUD_BLANKET = blanket
    return _COC_CLOUD_BLANKET

def draw_eclipse_fog(screen, player_rect, walls, level, fog_patches):
    global _FOG_FRAME_IDX
    hud_h = HUD_SETTINGS["HEIGHT"]
    maze_w = screen.get_width()
    maze_h = screen.get_height() - hud_h

    puffs = _load_cyber_fog_frames()
    _FOG_FRAME_IDX += FOG_SETTINGS["ANIMATION_SPEED"]
    t = _FOG_FRAME_IDX

    fog = pygame.Surface((maze_w, maze_h), pygame.SRCALPHA)

    if level < FOG_SETTINGS["TOTAL_ECLIPSE_LEVEL"]:
        for idx, (fx, fy, rad) in enumerate(fog_patches):
            puff = puffs[(idx * 2) % len(puffs)]
            pulse = 1.0 + 0.03 * math.sin(t * 0.04 + idx)

            cloud_size = int(rad * FOG_SETTINGS["CLOUD_SCALE_MULT"] * pulse)
            scaled_cloud = pygame.transform.smoothscale(puff, (cloud_size, cloud_size))

            cloud_rect = scaled_cloud.get_rect(center=(fx, fy - hud_h))
            fog.blit(scaled_cloud, cloud_rect)
    else:
        blanket = _get_coc_cloud_blanket(puffs, maze_w, maze_h)
        sway_x = int(math.sin(t * 0.008) * 8) - 40
        sway_y = int(math.cos(t * 0.006) * 6) - 40
        fog.blit(blanket, (sway_x, sway_y))

    vision_mask = pygame.Surface((maze_w, maze_h), pygame.SRCALPHA)
    vision_mask.fill((255, 255, 255, 255))

    step = player_rect.width
    px, py = player_rect.centerx, player_rect.centery - hud_h

    aura_mult = FOG_SETTINGS.get("AURA_RADIUS_MULT", 1.65)
    vision_tiles = FOG_SETTINGS.get("VISION_TILES", 6)
    fade_step = FOG_SETTINGS.get("VISION_FADE_STEP", 35)

    aura = _get_player_aura_brush(int(step * aura_mult))
    vision_mask.blit(aura, aura.get_rect(center=(px, py)), special_flags=pygame.BLEND_RGBA_MIN)

    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        for dist in range(1, vision_tiles + 1):
            test_rect = player_rect.move(dx * step * dist, dy * step * dist)
            if _is_tile_blocked(test_rect.inflate(-12, -12), walls):
                break
            tile_alpha = min(220, 15 + (dist - 1) * fade_step)
            beam_rect = test_rect.move(0, -hud_h).inflate(14, 14)
            pygame.draw.rect(vision_mask, (255, 255, 255, tile_alpha), beam_rect, border_radius=16)

    fog.blit(vision_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    screen.blit(fog, (0, hud_h))
