
import math
import random
import pygame

WIDTH = 1100
HEIGHT = 700
PANEL = 250
FPS = 60

PALETTES = [
    [(40, 240, 220), (255, 70, 180), (150, 100, 255)],
    [(35, 190, 220), (35, 110, 210), (180, 240, 255)],
    [(255, 90, 80), (255, 155, 70), (255, 215, 120)],
    [(80, 210, 125), (35, 145, 105), (180, 220, 90)],
    [(245, 245, 250), (170, 180, 200), (110, 125, 150)],
]
PALETTE_NAMES = ["Neon", "Ocean", "Sunset", "Forest", "Mono"]
STYLE_NAMES = ["Particle Trails", "Digital Rain", "Geometric"]

def make_particles(count):
    particles = []
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(0.5, 1.8)
        particles.append({
            "x": random.randint(PANEL, WIDTH),
            "y": random.randint(0, HEIGHT),
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "trail": [],
        })
    return particles


def update_particles(particles, speed):
    for p in particles:
        p["trail"].append((int(p["x"]), int(p["y"])))
        if len(p["trail"]) > 18:
            p["trail"].pop(0)

        p["x"] += p["vx"] * speed
        p["y"] += p["vy"] * speed

        if p["x"] < PANEL or p["x"] > WIDTH:
            p["vx"] *= -1
        if p["y"] < 0 or p["y"] > HEIGHT:
            p["vy"] *= -1


def draw_particles(surface, particles, colors):
    for index, p in enumerate(particles):
        color = colors[index % len(colors)]
        trail = p["trail"]
        for i in range(1, len(trail)):
            fade = i / len(trail)
            faded = tuple(int(c * fade) for c in color)
            pygame.draw.line(surface, faded, trail[i - 1], trail[i], 2)
        pygame.draw.circle(surface, color, (int(p["x"]), int(p["y"])), 3)

    
def make_rain(count):
    columns = []
    for i in range(count):
        columns.append({
            "x": PANEL + i * max(8, (WIDTH - PANEL) // count),
            "y": random.randint(-HEIGHT, 0),
            "speed": random.uniform(2, 5),
            "length": random.randint(8, 20),
        })
    return columns


def draw_rain(surface, columns, colors, speed, font):
    characters = "0123456789"
    for i, column in enumerate(columns):
        column["y"] += column["speed"] * speed
        color = colors[i % len(colors)]
        for n in range(column["length"]):
            y = int(column["y"] - n * 17)
            if 0 <= y < HEIGHT:
                char = random.choice(characters)
                shade = max(55, 255 - n * 11)
                text_color = tuple(int(c * shade / 255) for c in color)
                surface.blit(font.render(char, True, text_color),
                             (column["x"], y))
        if column["y"] - column["length"] * 17 > HEIGHT:
            column["y"] = random.randint(-300, -20)
            column["speed"] = random.uniform(2, 5)


def draw_geometric(surface, colors, elapsed, speed, density):
    """Draw rotating rings of simple geometric shapes."""
    center_x = PANEL + (WIDTH - PANEL) // 2
    center_y = HEIGHT // 2
    for ring in range(1, density + 1):
        radius = ring * 28
        points = []
        sides = 6
        for side in range(sides):
            angle = elapsed * speed * 0.5 + side * math.tau / sides + ring * 0.2
            points.append((center_x + math.cos(angle) * radius,
                           center_y + math.sin(angle) * radius))
        color = colors[ring % len(colors)]
        pygame.draw.polygon(surface, color, points, 2)
        pygame.draw.circle(surface, color, (center_x, center_y), radius, 1)


def draw_button(surface, rect, label, font, selected=False):
    color = (55, 95, 140) if selected else (38, 45, 62)
    pygame.draw.rect(surface, color, rect, border_radius=7)
    pygame.draw.rect(surface, (75, 90, 115), rect, 1, border_radius=7)
    image = font.render(label, True, (240, 242, 248))
    surface.blit(image, image.get_rect(center=rect.center))


def save_artwork(screen):
    """Save only the artwork area, not the control panel."""
    artwork = screen.subsurface((PANEL, 0, WIDTH - PANEL, HEIGHT))
    pygame.image.save(artwork, "my_artwork.png")
    print("Saved artwork as my_artwork.png")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Interactive Digital Art Generator")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)
    small_font = pygame.font.SysFont("consolas", 15)

    style = 0
    palette = 0
    speed = 1.0
    density = 60
    paused = False
    elapsed = 0
    particles = make_particles(density)
    rain = make_rain(max(8, density // 3))

    buttons = []
    def add_button(x, y, w, h, label, action):
        buttons.append((pygame.Rect(x, y, w, h), label, action))
    
    for i, name in enumerate(STYLE_NAMES):
        add_button(15, 90 + i * 45, 220, 34, name,
                   lambda selected=i: set_style(selected))
    add_button(15, 250, 105, 34, "Prev color", lambda: change_palette(-1))
    add_button(130, 250, 105, 34, "Next color", lambda: change_palette(1))
    add_button(15, 325, 105, 34, "Speed -", lambda: change_speed(-0.2))
    add_button(130, 325, 105, 34, "Speed +", lambda: change_speed(0.2))
    add_button(15, 370, 105, 34, "Fewer", lambda: change_density(-10))
    add_button(130, 370, 105, 34, "More", lambda: change_density(10))
    add_button(15, 440, 220, 34, "Pause / Resume", lambda: toggle_pause())
    add_button(15, 485, 220, 34, "Save PNG", lambda: save_artwork(screen))

    def set_style(value):
        nonlocal style
        style = value

    def change_palette(amount):
        nonlocal palette
        palette = (palette + amount) % len(PALETTES)

    def change_speed(amount):
        nonlocal speed
        speed = max(0.2, min(3.0, speed + amount))

    def change_density(amount):
        nonlocal density, particles, rain
        density = max(10, min(120, density + amount))
        particles = make_particles(density)
        rain = make_rain(max(8, density // 3))

    def toggle_pause():
        nonlocal paused
        paused = not paused

    running = True
    while running:
        dt = clock.tick(FPS) / 1000
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    toggle_pause()
                elif event.key == pygame.K_s:
                    save_artwork(screen)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, label, action in buttons:
                    if rect.collidepoint(event.pos):
                        action()
                        break

        colors = PALETTES[palette]
        screen.fill((9, 12, 22))
        pygame.draw.rect(screen, (20, 25, 39), (0, 0, PANEL, HEIGHT))
        pygame.draw.line(screen, (55, 65, 85), (PANEL, 0), (PANEL, HEIGHT), 2)

        title = font.render("ART GENERATOR", True, (240, 242, 248))
        screen.blit(title, (15, 25))
        screen.blit(small_font.render("Visual style", True, (165, 175, 195)), (15, 68))
        for rect, label, action in buttons:
            selected = (label == STYLE_NAMES[style])
            draw_button(screen, rect, label, small_font, selected)

        info = [
            f"Palette: {PALETTE_NAMES[palette]}",
            f"Speed: {speed:.1f}",
            f"Density: {density}",
            "SPACE: pause",
            "S: save image",
        ]
        for i, line in enumerate(info):
            screen.blit(small_font.render(line, True, (190, 198, 215)),
                        (15, 550 + i * 25))

        if not paused:
            elapsed += dt
            if style == 0:
                update_particles(particles, speed)
            elif style == 1:
                # Rain movement is handled while drawing.
                pass

        if style == 0:
            draw_particles(screen, particles, colors)
        elif style == 1:
            draw_rain(screen, rain, colors, speed if not paused else 0, small_font)
        else:
            draw_geometric(screen, colors, elapsed, speed, max(3, density // 10))

        if paused:
            message = font.render("PAUSED", True, (255, 255, 255))
            screen.blit(message, message.get_rect(center=(PANEL + (WIDTH - PANEL) // 2, 35)))

        pygame.display.flip()

    pygame.quit()    

if __name__ == "__main__":
    main()