import pygame
import math
import random
import sys

pygame.init()

# Fullscreen Configuration - Fixed for primary monitor
import os

os.environ['SDL_VIDEO_WINDOW_POS'] = "0,0"  # Force primary monitor

# Get display info first
display_info = pygame.display.Info()
WIDTH, HEIGHT = display_info.current_w, display_info.current_h

# Create fullscreen on primary monitor
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN | pygame.NOFRAME)
pygame.display.set_caption("⚡ RECURSION MATRIX ⚡")
clock = pygame.time.Clock()

# Cyber Color Palette
COLORS = {
    'bg': (5, 0, 15),
    'neon_blue': (0, 255, 255),
    'neon_pink': (255, 0, 255),
    'neon_green': (0, 255, 100),
    'neon_purple': (150, 0, 255),
    'neon_orange': (255, 100, 0),
    'grid': (30, 0, 60),
    'text': (0, 255, 255),
    'text_glow': (255, 0, 255),
    'panel_bg': (10, 0, 20),
    'warning': (255, 50, 0)
}

# Cyber Fonts
font_title = pygame.font.SysFont("consolas", 42, bold=True)
font_body = pygame.font.SysFont("consolas", 20, bold=True)
font_mono = pygame.font.SysFont("consolas", 16)
font_stats = pygame.font.SysFont("courier", 18, bold=True)

# Particle System
particles = []


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.color = color
        self.lifetime = random.randint(30, 60)
        self.age = 0

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.age += 1
        return self.age < self.lifetime

    def draw(self, surface):
        alpha = int(255 * (1 - self.age / self.lifetime))
        s = pygame.Surface((4, 4), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (2, 2), 2)
        surface.blit(s, (int(self.x), int(self.y)))


# UI State
class UIState:
    def __init__(self):
        self.auto_mode = False
        self.speed = 80
        self.max_depth = 7
        self.loop_timer = 0
        self.animating = False
        self.stats = {'calls': 0, 'max_depth_reached': 0}
        self.grid_offset = 0


ui_state = UIState()


def draw_cyber_grid():
    """Draw animated cyber grid background"""
    ui_state.grid_offset = (ui_state.grid_offset + 0.5) % 50

    # Vertical lines
    for x in range(0, WIDTH, 50):
        offset_x = x - ui_state.grid_offset
        alpha = 30 if x % 100 == 0 else 15
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(s, (*COLORS['grid'], alpha), (offset_x, 0), (offset_x, HEIGHT), 1)
        screen.blit(s, (0, 0))

    # Horizontal lines
    for y in range(0, HEIGHT, 50):
        offset_y = y - ui_state.grid_offset
        alpha = 30 if y % 100 == 0 else 15
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(s, (*COLORS['grid'], alpha), (0, offset_y), (WIDTH, offset_y), 1)
        screen.blit(s, (0, 0))


def draw_glitch_text(text, x, y, font, color, glitch=True):
    """Draw text with cyber glitch effect"""
    # Main text
    main_surface = font.render(text, True, color)
    screen.blit(main_surface, (x, y))

    if glitch and random.random() > 0.95:
        # Glitch offset
        offset = random.randint(-3, 3)
        glitch_surface = font.render(text, True, COLORS['neon_pink'])
        glitch_surface.set_alpha(100)
        screen.blit(glitch_surface, (x + offset, y))

    # Glow effect
    glow_surface = font.render(text, True, (*color, 50))
    screen.blit(glow_surface, (x - 1, y - 1))
    screen.blit(glow_surface, (x + 1, y + 1))


def draw_scanline():
    """Draw moving scanline effect"""
    scan_y = (pygame.time.get_ticks() // 10) % HEIGHT
    s = pygame.Surface((WIDTH, 3), pygame.SRCALPHA)
    s.fill((*COLORS['neon_blue'], 30))
    screen.blit(s, (0, scan_y))


def draw_hud():
    """Draw cyberpunk HUD overlay"""
    margin = 30

    # Top-left corner frame
    frame_size = 200
    pygame.draw.lines(screen, COLORS['neon_blue'], False, [
        (margin, margin + frame_size),
        (margin, margin),
        (margin + frame_size, margin)
    ], 3)

    # Top-right corner frame
    pygame.draw.lines(screen, COLORS['neon_blue'], False, [
        (WIDTH - margin - frame_size, margin),
        (WIDTH - margin, margin),
        (WIDTH - margin, margin + frame_size)
    ], 3)

    # Title with glitch
    title_text = "⚡ RECURSION MATRIX ⚡"
    draw_glitch_text(title_text, margin + 10, margin + 10, font_title, COLORS['neon_blue'])

    # System status
    status_y = margin + 60
    status_color = COLORS['neon_green'] if not ui_state.animating else COLORS['warning']
    status_text = f"[{'ACTIVE' if ui_state.animating else 'STANDBY'}]"
    draw_glitch_text(status_text, margin + 10, status_y, font_body, status_color, False)

    # Stats panel (top-right)
    stats_x = WIDTH - margin - 180
    stats_y = margin + 10

    stats_lines = [
        "[ SYSTEM STATS ]",
        f"CALLS: {ui_state.stats['calls']:04d}",
        f"DEPTH: {ui_state.stats['max_depth_reached']:02d}",
        f"MODE: {'AUTO' if ui_state.auto_mode else 'MANUAL'}",
        f"SPEED: {ui_state.speed}ms"
    ]

    for i, line in enumerate(stats_lines):
        color = COLORS['neon_pink'] if i == 0 else COLORS['neon_green']
        draw_glitch_text(line, stats_x, stats_y + i * 25, font_stats, color, i == 0)


def draw_control_panel():
    """Draw cyber control panel at bottom"""
    panel_height = 150
    panel_y = HEIGHT - panel_height

    # Panel background with glow
    panel_surface = pygame.Surface((WIDTH, panel_height), pygame.SRCALPHA)
    panel_surface.fill((*COLORS['panel_bg'], 200))
    screen.blit(panel_surface, (0, panel_y))

    # Top border glow
    for i in range(5):
        alpha = 100 - i * 20
        pygame.draw.line(screen, (*COLORS['neon_blue'], alpha),
                         (0, panel_y - i), (WIDTH, panel_y - i), 1)

    # Corner decorations
    corner_size = 40
    corners = [
        [(20, panel_y + 20), (20, panel_y + 20 + corner_size)],
        [(20, panel_y + 20), (20 + corner_size, panel_y + 20)],
        [(WIDTH - 20, panel_y + 20), (WIDTH - 20 - corner_size, panel_y + 20)],
        [(WIDTH - 20, panel_y + 20), (WIDTH - 20, panel_y + 20 + corner_size)]
    ]

    for corner in corners:
        pygame.draw.line(screen, COLORS['neon_pink'], corner[0], corner[1], 2)

    # Controls
    controls_y = panel_y + 40
    controls = [
        ("[ CLICK ]", "EXECUTE RECURSION"),
        ("[ SPACE ]", f"AUTO MODE: {'ON' if ui_state.auto_mode else 'OFF'}"),
        ("[ ↑/↓ ]", f"DEPTH: {ui_state.max_depth}"),
        ("[ ←/→ ]", f"SPEED: {ui_state.speed}ms"),
        ("[ ESC ]", "EXIT MATRIX")
    ]

    x_start = 80
    x_spacing = (WIDTH - 160) // len(controls)

    for i, (key, desc) in enumerate(controls):
        x = x_start + i * x_spacing

        # Key background
        key_surface = font_mono.render(key, True, COLORS['neon_blue'])
        key_rect = key_surface.get_rect(topleft=(x, controls_y))

        # Neon box
        box_rect = key_rect.inflate(20, 12)
        pygame.draw.rect(screen, COLORS['neon_blue'], box_rect, 2)

        # Glow
        glow_surface = pygame.Surface((box_rect.width + 10, box_rect.height + 10), pygame.SRCALPHA)
        glow_rect = glow_surface.get_rect(center=box_rect.center)
        pygame.draw.rect(glow_surface, (*COLORS['neon_blue'], 30), glow_surface.get_rect())
        screen.blit(glow_surface, glow_rect.topleft)

        screen.blit(key_surface, (x, controls_y))

        # Description
        desc_surface = font_mono.render(desc, True, COLORS['neon_green'])
        screen.blit(desc_surface, (x, controls_y + 30))


def spawn_particles(x, y, color, count=20):
    """Spawn cyber particles"""
    for _ in range(count):
        particles.append(Particle(x, y, color))


def update_particles():
    """Update and draw all particles"""
    global particles
    particles = [p for p in particles if p.update()]
    for p in particles:
        p.draw(screen)


def draw_recursion_node(x, y, radius, depth, max_depth, phase='expanding'):
    """Draw cyber recursion node"""
    ui_state.stats['calls'] += 1
    ui_state.stats['max_depth_reached'] = max(ui_state.stats['max_depth_reached'], depth)

    # Color cycling
    progress = depth / max_depth

    if phase == 'expanding':
        colors = [COLORS['neon_blue'], COLORS['neon_purple'], COLORS['neon_pink']]
    else:
        colors = [COLORS['neon_orange'], COLORS['neon_green'], COLORS['neon_blue']]

    idx = int(progress * (len(colors) - 1))
    color = colors[min(idx, len(colors) - 1)]

    # Spawn particles
    if random.random() > 0.7:
        spawn_particles(x, y, color, 5)

    # Hexagon shape
    points = []
    num_sides = 6
    for i in range(num_sides):
        angle = (math.pi * 2 * i / num_sides) + (pygame.time.get_ticks() * 0.001)
        px = x + radius * math.cos(angle)
        py = y + radius * math.sin(angle)
        points.append((px, py))

    # Glow layers
    for i in range(8):
        glow_radius = radius + (i * 6)
        alpha = max(5, 100 - (i * 12))
        glow_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        # Glow hexagon
        glow_points = []
        for j in range(num_sides):
            angle = (math.pi * 2 * j / num_sides) + (pygame.time.get_ticks() * 0.001)
            px = x + glow_radius * math.cos(angle)
            py = y + glow_radius * math.sin(angle)
            glow_points.append((px, py))

        pygame.draw.polygon(glow_surface, (*color, alpha), glow_points, 2)
        screen.blit(glow_surface, (0, 0))

    # Main hexagon
    pygame.draw.polygon(screen, color, points, 3)

    # Inner circle
    inner_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.circle(inner_surface, (*color, 40), (x, y), radius - 10)
    screen.blit(inner_surface, (0, 0))

    # Depth label with cyber frame
    depth_text = f"L{depth}"
    text_surface = font_body.render(depth_text, True, color)
    text_rect = text_surface.get_rect(center=(x, y))

    # Frame around text
    frame_rect = text_rect.inflate(20, 12)
    pygame.draw.rect(screen, color, frame_rect, 2)

    # Text glow
    for offset in [(-1, -1), (1, 1), (-1, 1), (1, -1)]:
        glow = font_body.render(depth_text, True, (*color, 80))
        screen.blit(glow, (text_rect.x + offset[0], text_rect.y + offset[1]))

    screen.blit(text_surface, text_rect)

    # Connection lines to center
    pygame.draw.line(screen, (*color, 100), (x, y), (WIDTH // 2, HEIGHT // 2), 1)

    pygame.display.flip()
    pygame.time.delay(ui_state.speed)


def recursion_loop(x, y, radius, depth, max_depth):
    """Main recursive visualization"""
    if depth > max_depth:
        return

    draw_recursion_node(x, y, radius, depth, max_depth, 'expanding')
    recursion_loop(x, y, int(radius * 0.65), depth + 1, max_depth)
    draw_recursion_node(x, y, radius, depth, max_depth, 'unwinding')


def main():
    running = True

    while running:
        screen.fill(COLORS['bg'])
        draw_cyber_grid()
        draw_scanline()
        update_particles()

        # Center message when idle
        if not ui_state.animating and ui_state.loop_timer % 120 < 60:
            msg = ">>> CLICK TO INITIALIZE <<<"
            draw_glitch_text(msg, WIDTH // 2 - 200, HEIGHT // 2, font_title, COLORS['neon_pink'])

        draw_hud()
        draw_control_panel()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    ui_state.auto_mode = not ui_state.auto_mode
                elif event.key == pygame.K_UP:
                    ui_state.max_depth = min(12, ui_state.max_depth + 1)
                elif event.key == pygame.K_DOWN:
                    ui_state.max_depth = max(2, ui_state.max_depth - 1)
                elif event.key == pygame.K_RIGHT:
                    ui_state.speed = max(20, ui_state.speed - 20)
                elif event.key == pygame.K_LEFT:
                    ui_state.speed = min(300, ui_state.speed + 20)
                elif event.key == pygame.K_r:
                    ui_state.stats = {'calls': 0, 'max_depth_reached': 0}

            if event.type == pygame.MOUSEBUTTONDOWN and not ui_state.animating:
                mx, my = pygame.mouse.get_pos()
                if my < HEIGHT - 150:
                    ui_state.animating = True
                    spawn_particles(mx, my, COLORS['neon_blue'], 30)
                    recursion_loop(mx, my, 120, 1, ui_state.max_depth)
                    ui_state.animating = False

        # Auto mode
        if ui_state.auto_mode and not ui_state.animating:
            ui_state.loop_timer += 1
            if ui_state.loop_timer % 80 == 0:
                ui_state.animating = True
                x = WIDTH // 2 + random.randint(-300, 300)
                y = (HEIGHT - 150) // 2 + random.randint(-200, 200)
                spawn_particles(x, y, COLORS['neon_pink'], 30)
                recursion_loop(x, y, 120, 1, random.randint(ui_state.max_depth - 2, ui_state.max_depth))
                ui_state.animating = False

        ui_state.loop_timer += 1
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()