from asyncio import sleep

import pygame
import heapq
import sys
import random

# Settings

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TITLE = "HMM-like Game"
TILE_SIZE = 40

MAP_WIDTH = 20
MAP_HEIGHT = 15

VISION_RADIUS = 4
#obstacles

FOREST = (30, 100, 30)
MOUNTAIN = (120, 120, 120)
WATER = (40, 120, 200)

GRASS = 0
FOREST_TILE = 1
MOUNTAIN_TILE = 2
WATER_TILE = 3

GOLD_COLOR = (230, 190, 40)
RESOURCE_COUNT = 12


TILE_COST = {
    GRASS: 1,
    FOREST_TILE: 2,
    MOUNTAIN_TILE: None,
    WATER_TILE: None,
}

#colors

GREEN = (80, 160,  80)
DARK_GREEN = (50, 120, 50)
WHITE = (255, 255, 255)
BLUE = (50, 80, 200)
BLACK = (0, 0, 0)

class Hero:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.gold = 0
        self.pixel_x = x * TILE_SIZE
        self.pixel_y = y * TILE_SIZE
        self.color = BLUE
        self.movement = 10

        self.is_moving = False
        self.target_pixel_x = self.pixel_x
        self.target_pixel_y = self.pixel_y
        self.speed = 4

    def start_move_to(self, new_x, new_y, game_map):
        if not (0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT):
            return False

        target_tile = game_map[new_y][new_x]
        cost = TILE_COST[target_tile]

        if cost is None or self.movement < cost:
            return False

        self.x = new_x
        self.y = new_y
        self.movement -= cost

        self.target_pixel_x = new_x * TILE_SIZE
        self.target_pixel_y = new_y * TILE_SIZE
        self.is_moving = True

        return True

    def update_animation(self):
        if not self.is_moving:
            return

        dx = self.target_pixel_x - self.pixel_x
        dy = self.target_pixel_y - self.pixel_y

        if abs(dx) <= self.speed and abs(dy) <= self.speed:
            self.pixel_x = self.target_pixel_x
            self.pixel_y = self.target_pixel_y
            self.is_moving = False
            return

        if dx > 0:
            self.pixel_x += self.speed
        elif dx < 0:
            self.pixel_x -= self.speed

        if dy > 0:
            self.pixel_y += self.speed
        elif dy < 0:
            self.pixel_y -= self.speed

    def reset_movement(self):
        self.movement = 10

def draw_reachable_tiles(screen, hero, game_map):
    reachable_tiles = get_reachable_tiles(hero, game_map)

    for x, y in reachable_tiles:
        rect = pygame.Rect(
                x * TILE_SIZE,
                y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )

        overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        overlay.fill((255, 255, 0, 70))
        screen.blit(overlay, rect)


def get_reachable_tiles(hero, game_map):
    start = (hero.x, hero.y)

    frontier = []
    heapq.heappush(frontier, (0, start))

    cost_so_far = {
        start: 0
    }

    directions = [
        (0, 1),
        (0, -1),
        (1, 0),
        (-1, 0)
    ]

    while frontier:
        current_cost, current = heapq.heappop(frontier)
        current_x, current_y = current

        for dx, dy in directions:
            next_x = current_x + dx
            next_y = current_y + dy

            if not (0 <= next_x < MAP_WIDTH and 0 <= next_y < MAP_HEIGHT):
                continue

            tile = game_map[next_y][next_x]
            tile_cost = TILE_COST[tile]

            if tile_cost is None:
                continue

            new_cost = current_cost + tile_cost

            if new_cost > hero.movement:
                continue

            next_position = (next_x, next_y)

            if next_position not in cost_so_far or new_cost < cost_so_far[next_position]:
                cost_so_far[next_position] = new_cost
                heapq.heappush(frontier, (new_cost, next_position))

    return cost_so_far


def generate_map():
    game_map = []

    for y in range(MAP_HEIGHT):
        row = []

        for x in range(MAP_WIDTH):
            roll = random.random()

            if roll < 0.65:
                tile = GRASS
            elif roll < 0.80:
                tile = FOREST_TILE
            elif roll < 0.92:
                tile = MOUNTAIN_TILE
            else:
                tile = WATER_TILE
            row.append(tile)
        game_map.append(row)
    return game_map


def draw_map(screen, game_map):
    for x in range(MAP_WIDTH):
        for y in range(MAP_HEIGHT):
            rect = pygame.Rect  (
                x * TILE_SIZE,
                y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
                )

            tile = game_map[y][x]

            if tile == GRASS:
                color = GREEN
            elif tile == FOREST_TILE:
                color = FOREST
            elif tile == MOUNTAIN_TILE:
                color = MOUNTAIN
            elif tile == WATER_TILE:
                color = WATER
            else:
                color = GREEN

            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, 1)


def draw_hero(screen, hero):
    rect = pygame.Rect(
        hero.pixel_x + 8,
        hero.pixel_y + 8,
        TILE_SIZE - 16,
        TILE_SIZE - 16
    )
    pygame.draw.ellipse(screen, hero.color, rect)

def find_path(hero, target_x, target_y, game_map):
    start = (hero.x, hero.y)
    goal = (target_x, target_y)

    if start == goal:
        return []

    target_tile = game_map[target_y][target_x]
    if TILE_COST[target_tile] is None:
        return []

    frontier = []
    heapq.heappush(frontier, (0, start))

    came_from = {
        start: None
    }

    cost_so_far = {
        start: 0
    }

    directions = [
        (0, -1),
        (0, 1),
        (-1, 0),
        (1, 0),
    ]

    while frontier:
        current_priority, current = heapq.heappop(frontier)

        if current == goal:
            break

        current_x, current_y = current

        for dx, dy in directions:
            next_x = current_x + dx
            next_y = current_y + dy

            if not (0 <= next_x < MAP_WIDTH and 0 <= next_y < MAP_HEIGHT):
                continue

            tile = game_map[next_y][next_x]
            tile_cost = TILE_COST[tile]

            if tile_cost is None:
                continue

            new_cost = cost_so_far[current] + tile_cost

            # if new_cost > hero.movement:
            #     continue

            next_position = (next_x, next_y)

            if next_position not in cost_so_far or new_cost < cost_so_far[next_position]:
                cost_so_far[next_position] = new_cost
                priority = new_cost + heuristic(goal, next_position)
                heapq.heappush(frontier, (priority, next_position))
                came_from[next_position] = current

    if goal not in came_from:
        return []

    path = []
    current = goal

    while current != start:
        path.append(current)
        current = came_from[current]

    path.reverse()
    return path

def draw_path(screen, path, hero, game_map, visible_tiles):
    reachable = split_path_by_movement(path, hero, game_map)

    for x, y in path:
        if (x, y) not in visible_tiles:
            continue

        if (x, y) in reachable:
            color = (0, 255, 0, 120)
        else:
            color = (150, 150, 150, 120)

        overlay = pygame.Surface((TILE_SIZE - 24, TILE_SIZE - 24), pygame.SRCALPHA)
        overlay.fill(color)
        screen.blit(overlay, (x * TILE_SIZE + 12, y * TILE_SIZE + 12))



def split_path_by_movement(path, hero, game_map):
    cost = 0
    reachable = []

    for x, y in path:
        tile = game_map[y][x]
        tile_cost = TILE_COST[tile]

        if cost + tile_cost > hero.movement:
            break

        cost += tile_cost
        reachable.append((x, y))

    return reachable


def calculate_path_cost(path, game_map):
    total_cost = 0

    for x, y in path:
        tile = game_map[y][x]
        cost = TILE_COST[tile]

        if cost is None:
            return None

        total_cost += cost

    return total_cost

def draw_selected_target(screen, selected_target, visible_tiles):
    if selected_target is None:
        return

    if selected_target not in visible_tiles:
        return

    x, y = selected_target

    rect = pygame.Rect(
        x * TILE_SIZE + 4,
        y * TILE_SIZE + 4,
        TILE_SIZE - 8,
        TILE_SIZE - 8
    )

    pygame.draw.rect(screen, WHITE, rect, 3)





def heuristic(a, b):
    ax, ay = a
    bx, by = b
    return abs(ax - bx) + abs(ay -by)

#  Fog of WAR

def create_visibility_map():
    return [[False for x in range(MAP_WIDTH)] for y in range(MAP_HEIGHT)]


def get_visible_tiles(hero):
    visible_tiles = set()

    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            distance = ((hero.x - x) ** 2 + (hero.y - y) ** 2) ** 0.5

            if distance <= VISION_RADIUS:
                visible_tiles.add((x, y))

    return visible_tiles

def update_discovered_tiles(discoverer_tiles, visible_tiles):
    for x, y in visible_tiles:
        discoverer_tiles[y][x] = True


def draw_fog_of_war(screen, discovered_tiles, visible_tiles):
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            rect = pygame.Rect(
                x * TILE_SIZE,
                y * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )

            if not discovered_tiles[y][x]:
                overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 255))
                screen.blit(overlay, rect)

            elif (x, y) not in visible_tiles:
                overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, rect)

# Resources

def generate_resources(game_map):
    resources = {}

    while len(resources) < RESOURCE_COUNT:
        x = random.randint(0, MAP_WIDTH - 1)
        y = random.randint(0, MAP_HEIGHT - 1)

        if game_map[y][x] in [MOUNTAIN_TILE, WATER_TILE]:
            continue

        if (x, y) in resources:
            continue

        amount = random.randint(100, 500)
        resources[(x, y)] = amount

    return resources


def draw_resources(screen, resources, visible_tiles):
    for (x, y), amount in resources.items():
        if (x, y) not in visible_tiles:
            continue

        rect = pygame.Rect(
            x * TILE_SIZE + 10,
            y * TILE_SIZE + 10,
            TILE_SIZE - 20,
            TILE_SIZE - 20
        )

        pygame.draw.circle(
            screen,
            GOLD_COLOR,
            rect.center,
            TILE_SIZE // 4
        )


def collect_resource(hero, resources):
    position = (hero.x, hero.y)

    if position in resources:
        amount = resources.pop(position)
        return amount

    return 0



def main():
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)

    hero = Hero(MAP_WIDTH // 2, MAP_HEIGHT // 2)
    movement_blocked = False
    hero_path = []
    selected_target = None
    selected_path_cost = 0
    game_map = generate_map()
    discovered_tiles = create_visibility_map()
    visible_tiles = get_visible_tiles(hero)
    update_discovered_tiles(discovered_tiles, visible_tiles)
    game_map[hero.y][hero.x] = GRASS
    resources = generate_resources(game_map)
    clock = pygame.time.Clock()

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and not hero.is_moving:
                    hero.start_move_to(hero.x, hero.y - 1, game_map)
                elif event.key == pygame.K_DOWN and not hero.is_moving:
                    hero.start_move_to(hero.x, hero.y + 1, game_map)
                elif event.key == pygame.K_LEFT and not hero.is_moving:
                    hero.start_move_to(hero.x - 1, hero.y, game_map)
                elif event.key == pygame.K_RIGHT and not hero.is_moving:
                    hero.start_move_to(hero.x + 1, hero.y, game_map)
                elif event.key == pygame.K_SPACE:
                    hero.reset_movement()
                    movement_blocked = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not hero.is_moving:
                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    target_x = mouse_x // TILE_SIZE
                    target_y = mouse_y // TILE_SIZE

                    if 0 <= target_x < MAP_WIDTH and 0 <= target_y < MAP_HEIGHT:
                        new_path = find_path(hero, target_x, target_y, game_map)
                        new_path_cost = calculate_path_cost(new_path, game_map)

                        if new_path:
                            hero_path = new_path
                            selected_target = (target_x, target_y)
                            selected_path_cost = new_path_cost if new_path_cost is not None else 0
                        else:
                            hero_path = []
                            selected_target = None
                            selected_path_cost = 0

        if not hero.is_moving and hero_path and not movement_blocked:
            next_x, next_y = hero_path[0]

            moved = hero.start_move_to(next_x, next_y, game_map)

            if moved:
                hero_path.pop(0)
            else:
                movement_blocked = True


        if not hero_path and not hero.is_moving:
            # selected_target = None
            movement_blocked = False


        hero.update_animation()

        if not hero.is_moving:
            hero.gold += collect_resource(hero, resources)


        visible_tiles = get_visible_tiles(hero)
        update_discovered_tiles(discovered_tiles, visible_tiles)

        screen.fill(WHITE)

        draw_map(screen, game_map)
        draw_reachable_tiles(screen, hero, game_map)
        draw_resources(screen, resources, visible_tiles)
        draw_path(screen, hero_path, hero, game_map, visible_tiles)
        draw_selected_target(screen, selected_target, visible_tiles)
        draw_hero(screen, hero)
        draw_fog_of_war(screen, discovered_tiles, visible_tiles)

        font = pygame.font.SysFont(None, 30)
        text = font.render(
            f"MP: {hero.movement}/10 | Path cost: {selected_path_cost} | Gold: {hero.gold}",
            True,
            WHITE
        )

        screen.blit(text, (10, 10))


        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()




