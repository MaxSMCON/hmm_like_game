import pygame
import sys



# Settings

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TITLE = "HMM-like Game"
TITLE_SIZE = 40

MAP_WIDTH = 20
MAP_HEIGHT = 15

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
        self.size = 20
        self.color = BLUE

    def move(self, dx, dy):
        new_x = self.x + dx
        new_y = self.y + dy

        if 0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT:
            self.x = new_x
            self.y = new_y

def draw_map(screen):
    for x in range(MAP_WIDTH):
        for y in range(MAP_HEIGHT):
            rect = pygame.Rect  (
                x * TITLE_SIZE,
                y * TITLE_SIZE,
                TITLE_SIZE,
                TITLE_SIZE
                )
            color = GREEN if (x + y) % 2 == 0 else DARK_GREEN
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, 1)

def draw_hero(screen, hero):
    rect = pygame.Rect(
        hero.x * TITLE_SIZE + 8,
        hero.y * TITLE_SIZE + 8,
        TITLE_SIZE - 16,
        TITLE_SIZE - 16
    )
    pygame.draw.ellipse(screen, BLACK, rect, 1)

def main():
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)

    hero = Hero(MAP_WIDTH // 2, MAP_HEIGHT // 2)
    clock = pygame.time.Clock()

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    hero.move(0, -1)
                elif event.key == pygame.K_DOWN:
                    hero.move(0, 1)
                elif event.key == pygame.K_LEFT:
                    hero.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    hero.move(1, 0)

        screen.fill(WHITE)

        draw_map(screen)
        draw_hero(screen, hero)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()




