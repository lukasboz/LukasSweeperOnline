import pygame
import random
import sys
import time

# --- Config ---
WIDTH, HEIGHT = 30, 16   # board size
MINES = 99
TILE = 33
SCREEN_SIZE = (WIDTH * TILE, HEIGHT * TILE)
FPS = 60

# Colors
GRAY = (192, 192, 192)
DARK_GRAY = (128, 128, 128)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

start_time = time.time()

# --- Game Logic ---
class Minesweeper:
    def __init__(self, width, height, mines, seed=None):
        self.width, self.height, self.mines = width, height, mines
        self.revealed = [[False]*width for _ in range(height)]
        self.flags = [[False]*width for _ in range(height)]
        self.board = [[0]*width for _ in range(height)]
        self.game_over = False
        self.win = False

        rng = random.Random(seed)
        mine_positions = rng.sample(range(width*height), mines)

        for pos in mine_positions:
            x, y = pos % width, pos // width
            self.board[y][x] = -1
            for ny in range(y-1, y+2):
                for nx in range(x-1, x+2):
                    if 0 <= nx < width and 0 <= ny < height and self.board[ny][nx] != -1:
                        self.board[ny][nx] += 1

    def reveal(self, x, y):
        if self.game_over or self.flags[y][x]:
            return
        if self.revealed[y][x]:
            return

        self.revealed[y][x] = True
        if self.board[y][x] == -1:
            self.game_over = True
            return
        if self.board[y][x] == 0:
            for ny in range(y-1, y+2):
                for nx in range(x-1, x+2):
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        if not self.revealed[ny][nx]:
                            self.reveal(nx, ny)

        self.check_win()

    def toggle_flag(self, x, y):
        if not self.revealed[y][x]:
            self.flags[y][x] = not self.flags[y][x]

    def check_win(self):
        for y in range(self.height):
            for x in range(self.width):
                if self.board[y][x] != -1 and not self.revealed[y][x]:
                    return
        self.win = True
        self.game_over = True

# --- Pygame Setup ---
pygame.init()
screen = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption("Minesweeper")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
pygame.display.set_icon(pygame.image.load("assets/flag.png").convert_alpha())

def load_image(name, size):
    img = pygame.image.load(name).convert_alpha()
    return pygame.transform.scale(img, (size, size))

# Load sprites
sprites = {
    "covered": load_image("assets/default.png", TILE),
    "flag": load_image("assets/flag.png", TILE),
    "bomb": load_image("assets/mine.png", TILE),
    "empty": load_image("assets/empty0.png", TILE),
}

# Numbers 1–8
for i in range(1, 9):
    sprites[str(i)] = load_image(f"assets/empty{i}.png", TILE)

game = Minesweeper(WIDTH, HEIGHT, MINES)

# --- Draw Function ---
def draw_board():
    for y in range(game.height):
        for x in range(game.width):
            rect = pygame.Rect(x*TILE, y*TILE, TILE, TILE)

            if game.revealed[y][x]:
                if game.board[y][x] == -1:  # bomb
                    screen.blit(sprites["bomb"], rect)
                elif game.board[y][x] == 0:  # empty
                    screen.blit(sprites["empty"], rect)
                else:  # number
                    screen.blit(sprites[str(game.board[y][x])], rect)
            else:
                screen.blit(sprites["covered"], rect)
                if game.flags[y][x]:
                    screen.blit(sprites["flag"], rect)

    if game.game_over:
        msg = "You Win!" if game.win else "Game Over!"
        txt = font.render(msg, True, RED)
        screen.blit(txt, (10, SCREEN_SIZE[1]//2))

def show_end_screen(win, elapsed_time):
    # Overlay background
    overlay = pygame.Surface(SCREEN_SIZE)
    overlay.set_alpha(200)  # semi-transparent
    overlay.fill((30, 30, 30))  # dark overlay
    screen.blit(overlay, (0, 0))

    # Load win/loss image
    img_path = "assets/winTitle.png" if win else "assets/loseTitle.png"
    end_image = pygame.image.load(img_path).convert_alpha()
    end_rect = end_image.get_rect(center=(SCREEN_SIZE[0]//2, SCREEN_SIZE[1]//3))
    screen.blit(end_image, end_rect)

    # Time elapsed
    font_small = pygame.font.SysFont(None, 48)
    time_surf = font_small.render(f"Time: {elapsed_time:.1f} sec", True, (255,255,255))
    time_rect = time_surf.get_rect(center=(SCREEN_SIZE[0]//2, SCREEN_SIZE[1]//2))
    screen.blit(time_surf, time_rect)

    # Buttons side by side (optional) or stacked
    button_w, button_h = 250, 60
    gap = 50
    total_width = button_w * 2 + gap
    button_y = SCREEN_SIZE[1]*2//3
    play_rect = pygame.Rect(SCREEN_SIZE[0]//2 - total_width//2, button_y, button_w, button_h)
    quit_rect = pygame.Rect(play_rect.right + gap, button_y, button_w, button_h)

    # Draw buttons
    mx, my = pygame.mouse.get_pos()
    for rect, label, color in [(play_rect, "RUN IT BACK", (70,130,180)), 
                               (quit_rect, "Quit", (180,50,50))]:
        if rect.collidepoint((mx,my)):
            pygame.draw.rect(screen, tuple(min(255,c+40) for c in color), rect, border_radius=12)
        else:
            pygame.draw.rect(screen, color, rect, border_radius=12)
        label_surf = font_small.render(label, True, (255,255,255))
        screen.blit(label_surf, label_surf.get_rect(center=rect.center))

    pygame.display.flip()

    # Wait for click
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    waiting = False
                    return "play"
                elif quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
        
        # Redraw overlay, image, time, and buttons for hover effect
        screen.blit(overlay, (0,0))
        screen.blit(end_image, end_rect)
        screen.blit(time_surf, time_rect)
        mx, my = pygame.mouse.get_pos()
        for rect, label, color in [(play_rect, "RUN IT BACK", (70,130,180)), 
                                   (quit_rect, "Quit", (180,50,50))]:
            if rect.collidepoint((mx,my)):
                pygame.draw.rect(screen, tuple(min(255,c+40) for c in color), rect, border_radius=12)
            else:
                pygame.draw.rect(screen, color, rect, border_radius=12)
            label_surf = font_small.render(label, True, (255,255,255))
            screen.blit(label_surf, label_surf.get_rect(center=rect.center))
        pygame.display.flip()
        clock.tick(FPS)


def show_main_menu():
    running = True
    font_big = pygame.font.SysFont(None, 96, bold=True)
    font_small = pygame.font.SysFont(None, 48)

    while running:
        screen.fill((30, 30, 30))  # dark background

        # Title image
        title_image = pygame.image.load("assets/image.png").convert_alpha()
        title_rect = title_image.get_rect(center=(SCREEN_SIZE[0]//2, SCREEN_SIZE[1]//3))
        screen.blit(title_image, title_rect)

        # Buttons side by side, lower on the screen
        button_w, button_h = 200, 70
        gap = 40  # gap between buttons
        num_buttons = 3
        total_width = button_w * num_buttons + gap * (num_buttons - 1)
        button_y = SCREEN_SIZE[1] * 2 // 3  # 2/3 down the screen

        single_rect = pygame.Rect(SCREEN_SIZE[0]//2 - total_width//2, button_y, button_w, button_h)
        multi_rect = pygame.Rect(single_rect.right + gap, button_y, button_w, button_h)
        quit_rect = pygame.Rect(multi_rect.right + gap, button_y, button_w, button_h)

        buttons = [
            (single_rect, "Solo", (70,130,180)),
            (multi_rect, "Online", (100,180,100)),
            (quit_rect, "Quit", (180,50,50))
        ]

        # Draw buttons with hover effect
        mx, my = pygame.mouse.get_pos()
        for rect, label, color in buttons:
            if rect.collidepoint((mx, my)):
                pygame.draw.rect(screen, tuple(min(255, c+40) for c in color), rect, border_radius=12)
            else:
                pygame.draw.rect(screen, color, rect, border_radius=12)
            label_surf = font_small.render(label, True, (255,255,255))
            screen.blit(label_surf, label_surf.get_rect(center=rect.center))

        pygame.display.flip()
        clock.tick(FPS)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if single_rect.collidepoint(event.pos):
                    running = False
                    return "single"  # single player
                elif multi_rect.collidepoint(event.pos):
                    running = False
                    return "multi"   # multiplayer
                elif quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()


# --- Game Loop ---
while True:
    show_main_menu()  # Wait until user clicks Start

    # Reset game
    game = Minesweeper(WIDTH, HEIGHT, MINES)
    start_time = time.time()

    # --- Game Loop ---
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and not game.game_over:
                mx, my = pygame.mouse.get_pos()
                x, y = mx // TILE, my // TILE
                if event.button == 1:
                    game.reveal(x, y)
                elif event.button == 3:
                    game.toggle_flag(x, y)

        if game.game_over:
            elapsed_time = time.time() - start_time
            choice = show_end_screen(game.win, elapsed_time)
            if choice == "play":
                game = Minesweeper(WIDTH, HEIGHT, MINES)
                start_time = time.time()
            else:
                break  # quit

        screen.fill(WHITE)
        draw_board()
        pygame.display.flip()
        clock.tick(FPS)


    screen.fill(WHITE)
    draw_board()
    pygame.display.flip()
    clock.tick(FPS)
