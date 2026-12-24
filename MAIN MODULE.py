import pygame
pygame.init()
from INITIALISATION import initialize_game
from RECORDS import (
    load_world_records,
    save_world_best_moves,
    save_world_best_time,
    load_world_completed,
    save_world_completed,
    calculate_stars,
    load_all_stars,
    save_level_stars,
)
from SETTINGS import SCREEN_SETTINGS, FRAMES, WORLD_PALETTES
from MENU import Menu
from DRAW import (
    draw_goal,
    draw_level_cleared,
    draw_redball_level_select,
    draw_worlds_carousel,
    generate_fog_patches,
    draw_eclipse_fog,
)
from TRANSITIONS import TRANSITION, fade_out_surface

def start_stage(world, level):
    game = initialize_game(level)
    menu = Menu(world=world)
    best_moves, best_time = load_world_records(world, level)
    fog_patches = (
        generate_fog_patches(level, SCREEN_SETTINGS["WIDTH"], SCREEN_SETTINGS["HEIGHT"])
        if world == 2 else []
    )
    return (
        game.walls,
        best_moves,
        best_time,
        game.player,
        game.trail,
        game.hud,
        game.screen,
        game.goal_rect,
        game.tracker,
        menu,
        game.clock,
        fog_patches,
    )

world = 1
focused_world = 1
carousel_pos = 1.0
level = 1
(
    walls, best_moves, best_time, player, trail, hud,
    screen, goal_rect, tracker, menu, clock, fog_patches
) = start_stage(world, level)

state = "MENU"
completed_level = level
completed_moves = 0
completed_time = 0.0
completed_stars = 1
running = True
transition = TRANSITION()
dt = 1 / 240

while running:
    pal = WORLD_PALETTES.get(world, WORLD_PALETTES[1])

    # 1. MAIN MENU
    if state == "MENU":
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        if not running:
            break

        menu.menu.update(events)

        if menu.action == "START":
            transition.start(screen, "slide")
            menu.action = None
            (
                walls, best_moves, best_time, player, trail, hud,
                screen, goal_rect, tracker, menu, clock, fog_patches
            ) = start_stage(world, level)
            tracker.start(player)
            dt = 1 / 240
            state = "PLAYING"
        elif menu.action == "SELECTION":
            transition.start(screen, "slide")
            menu.action = None
            state = "LEVEL_SELECTION"
        elif menu.action == "WORLDS":
            transition.start(screen, "slide")
            menu.action = None
            focused_world = world
            carousel_pos = float(world)
            state = "WORLD_SELECTION"
        elif menu.action == "QUIT":
            running = False

        if not running:
            break
        screen.fill(pal["MENU_BG_COLOR"])
        menu.menu.draw(screen)
        transition.draw(screen)
        pygame.display.flip()
        clock.tick(FRAMES)
        continue

    # 2. WORLDS CAROUSEL MENU
    if state == "WORLD_SELECTION":
        stars_dict = load_all_stars()
        w1_done = load_world_completed(1)
        w2_done = load_world_completed(2)
        mouse_pos = pygame.mouse.get_pos()

        active_pal = WORLD_PALETTES.get(focused_world, WORLD_PALETTES[1])
        screen.fill(active_pal["MENU_BG_COLOR"])

        # Smoothly glide carousel_pos toward focused_world
        carousel_pos += (focused_world - carousel_pos) * 0.04
        if abs(focused_world - carousel_pos) < 0.005:
            carousel_pos = float(focused_world)

        card_rects, select_rect, back_rect = draw_worlds_carousel(
            screen, carousel_pos, focused_world, w1_done, w2_done, stars_dict, mouse_pos, unlock_pct_req=75
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_LEFT and focused_world > 1:
                    focused_world -= 1
                elif event.key == pygame.K_RIGHT and focused_world < 3:
                    focused_world += 1
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(event.pos):
                    transition.start(screen, "slide")
                    state = "MENU"
                elif select_rect.collidepoint(event.pos):
                    rect, is_unlocked = card_rects[focused_world]
                    if is_unlocked:
                        transition.start(screen, "slide")
                        world = focused_world
                        level = 1
                        menu = Menu(world=world)
                        state = "MENU"
                    else:
                        menu.locked_message = "R E A C H  7 5 %  C O M P L E T I O N  I N  W 1  F ! R S T"
                        menu.locked_message_time = pygame.time.get_ticks()
                else:
                    for w_num, (rect, _) in card_rects.items():
                        if rect.collidepoint(event.pos) and w_num != focused_world:
                            focused_world = w_num

        if not running:
            break

        if menu.locked_message:
            elapsed = pygame.time.get_ticks() - menu.locked_message_time
            if elapsed >= 2000:
                menu.locked_message = ""
            else:
                warning_font = pygame.font.Font("audiowide-UI.ttf", 34)
                warning_surface = warning_font.render(menu.locked_message, True, (220, 180, 190))
                fade_out_surface(warning_surface, elapsed, fade_start_ms=1200, end_ms=2000)
                screen.blit(warning_surface, warning_surface.get_rect(center=(screen.get_width() // 2, 560)))

        transition.draw(screen)
        pygame.display.flip()
        clock.tick(FRAMES)
        continue

    # 3. RED BALL 5x2 LEVEL SELECTION MENU
    if state == "LEVEL_SELECTION":
        unlocked = load_world_completed(world)
        stars_dict = load_all_stars()
        mouse_pos = pygame.mouse.get_pos()

        screen.fill(pal["MENU_BG_COLOR"])
        level_rects, back_rect = draw_redball_level_select(screen, world, unlocked, stars_dict, mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(event.pos):
                    transition.start(screen, "slide")
                    state = "MENU"
                else:
                    for lvl, rect in level_rects.items():
                        if rect.collidepoint(event.pos):
                            if lvl == 1 or (lvl - 1) in unlocked:
                                transition.start(screen, "slide")
                                level = lvl
                                (
                                    walls, best_moves, best_time, player, trail, hud,
                                    screen, goal_rect, tracker, menu, clock, fog_patches
                                ) = start_stage(world, level)
                                tracker.start(player)
                                dt = 1 / 240
                                state = "PLAYING"
                            else:
                                menu.locked_message = "C O M P L 3 T E  P R E V I O U S  L 3 V E L  F ! R S T"
                                menu.locked_message_time = pygame.time.get_ticks()

        if not running:
            break

        if menu.locked_message:
            elapsed = pygame.time.get_ticks() - menu.locked_message_time
            if elapsed >= 2000:
                menu.locked_message = ""
            else:
                warning_font = pygame.font.Font("audiowide-UI.ttf", 34)
                warning_surface = warning_font.render(menu.locked_message, True, (220, 180, 190))
                fade_out_surface(warning_surface, elapsed, fade_start_ms=1200, end_ms=2000)
                screen.blit(warning_surface, warning_surface.get_rect(center=(screen.get_width() // 2, 575)))

        transition.draw(screen)
        pygame.display.flip()
        clock.tick(FRAMES)
        continue

    # 4. LEVEL CLEARED MENU
    if state == "LEVEL_CLEARED":
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        if not running:
            break

        menu.level_menu.update(events)
        if menu.action == "CONTINUE":
            transition.start(screen, "slide")
            menu.action = None
            level += 1
            (
                walls, best_moves, best_time, player, trail, hud,
                screen, goal_rect, tracker, menu, clock, fog_patches
            ) = start_stage(world, level)
            tracker.start(player)
            dt = 1 / 240
            state = "PLAYING"
            continue
        elif menu.action == "MAIN_MENU":
            transition.start(screen, "slide")
            menu.action = None
            state = "MENU"
            continue
        elif menu.action == "QUIT":
            running = False

        if not running:
            break

        screen.fill(pal["MENU_BG_COLOR"])
        menu.level_menu.draw(screen)
        draw_level_cleared(screen, completed_level, completed_moves, completed_time, completed_stars, world=world)
        transition.draw(screen)
        pygame.display.flip()
        clock.tick(FRAMES)
        continue

    # 5. WORLD COMPLETED MENU
    if state == "GAME COMPLETED":
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        if not running:
            break

        menu.end_menu.update(events)
        if menu.action == "NEXT_WORLD":
            transition.start(screen, "slide")
            menu.action = None
            world = 2
            level = 1
            (
                walls, best_moves, best_time, player, trail, hud,
                screen, goal_rect, tracker, menu, clock, fog_patches
            ) = start_stage(world, level)
            tracker.start(player)
            dt = 1 / 240
            state = "PLAYING"
            continue
        elif menu.action == "RESTART":
            transition.start(screen, "slide")
            menu.action = None
            level = 1
            (
                walls, best_moves, best_time, player, trail, hud,
                screen, goal_rect, tracker, menu, clock, fog_patches
            ) = start_stage(world, level)
            tracker.start(player)
            dt = 1 / 240
            state = "PLAYING"
            continue
        elif menu.action == "QUIT":
            running = False

        if not running:
            break

        screen.fill(pal["MENU_BG_COLOR"])
        menu.end_menu.draw(screen)
        draw_level_cleared(screen, completed_level, completed_moves, completed_time, completed_stars, world=world)
        transition.draw(screen)
        pygame.display.flip()
        clock.tick(FRAMES)
        continue

    # 6. PLAYING STATE
    restarted = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                transition.start(screen, "slide")
                (
                    walls, best_moves, best_time, player, trail, hud,
                    screen, goal_rect, tracker, menu, clock, fog_patches
                ) = start_stage(world, level)
                tracker.start(player)
                dt = 1 / 240
                restarted = True
                break
            elif event.key == pygame.K_ESCAPE:
                running = False
                break
            elif event.key in tracker.DIRECTION_KEYS:
                event_keys = pygame.key.get_pressed()
                player.Move_Player(event_keys, walls, dt)
                tracker.update(player, event.key, event_keys)

    if not running:
        break
    if restarted:
        continue

    keys = pygame.key.get_pressed()
    moved = player.Move_Player(keys, walls, dt)
    moves, elapsed_time = tracker.update(player, keys=keys)
    if moved:
        trail.Set_Direction(tracker.direction)

    if player.rect.colliderect(goal_rect):
        transition.start(screen, "glitch")
        best_moves = save_world_best_moves(world, level, moves)
        best_time = save_world_best_time(world, level, elapsed_time)
        save_world_completed(world, level)

        stars = calculate_stars(level, moves, elapsed_time)
        save_level_stars(world, level, stars)

        completed_level = level
        completed_moves = moves
        completed_time = elapsed_time
        completed_stars = stars

        state = "GAME COMPLETED" if level == 10 else "LEVEL_CLEARED"
        continue

    # DRAW GAMEPLAY
    screen.fill(pal["SCREEN_COLOR"])
    hud.Draw_HUD(moves, elapsed_time, best_moves, best_time, border_color=pal["HUD_COLOR"])

    trail.Update_Trail(dt)
    trail.Draw_Trail(player)
    player.Draw_Player()

    for wall in walls:
        wall.Draw_Wall(pal["WALL_COLOR"])

    draw_goal(goal_rect, world=world)

    # WORLD 2: BEYOND THE ECLIPSE FOG
    if world == 2:
        draw_eclipse_fog(screen, player.rect, walls, level, fog_patches)

    transition.draw(screen)
    pygame.display.flip()
    dt = min(clock.tick(FRAMES) / 1000.0, 0.05)

pygame.quit()
