
import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 900, 600
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong")

clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 30)
small_font = pygame.font.SysFont("arial", 22)
big_font = pygame.font.SysFont("arial", 55)

WHITE = (255, 255, 255)
BLACK = (15, 18, 28)
GRAY = (40, 45, 60)
BLUE = (50, 130, 255)
GREEN = (50, 200, 130)

nickname = ""
volume = 100
ball_skin = 0

skins = [
    (255, 255, 255),
    (255, 70, 70),
    (70, 180, 255),
    (255, 220, 50),
    (100, 255, 100)
]

page = "menu"
running = True
active_input = False


def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    window.blit(image, (x, y))


def draw_button(text, rect, color=GRAY):
    pygame.draw.rect(window, color, rect, border_radius=12)
    pygame.draw.rect(window, WHITE, rect, 2, border_radius=12)

    image = font.render(text, True, WHITE)
    window.blit(image, image.get_rect(center=rect.center))


buttons = [
    ("СТАРТ", pygame.Rect(325, 190, 250, 60)),
    ("СКІНИ", pygame.Rect(325, 270, 250, 60)),
    ("НАЛАШТУВАННЯ", pygame.Rect(325, 350, 250, 60)),
    ("ВИХІД", pygame.Rect(325, 430, 250, 60))
]

while running:
    window.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            if page == "menu":
                for text, rect in buttons:
                    if rect.collidepoint(event.pos):
                        if text == "СТАРТ":
                            import subprocess
                            subprocess.Popen([sys.executable, "client.py"])
                        elif text == "СКІНИ":
                            page = "skins"
                        elif text == "НАЛАШТУВАННЯ":
                            page = "settings"
                        elif text == "ВИХІД":
                            running = False

            elif page == "settings":
                if pygame.Rect(300, 270, 300, 35).collidepoint(event.pos):
                    volume = max(1, min(100, int((mx - 300) / 3)))

                if pygame.Rect(250, 200, 400, 45).collidepoint(event.pos):
                    active_input = True
                else:
                    active_input = False

                if pygame.Rect(350, 430, 200, 50).collidepoint(event.pos):
                    page = "menu"

            elif page == "skins":
                for i in range(len(skins)):
                    rect = pygame.Rect(250 + i * 85, 270, 55, 55)
                    if rect.collidepoint(event.pos):
                        ball_skin = i

                if pygame.Rect(350, 430, 200, 50).collidepoint(event.pos):
                    page = "menu"

            elif page == "game":
                if pygame.Rect(350, 480, 200, 50).collidepoint(event.pos):
                    page = "menu"

        if event.type == pygame.KEYDOWN:
            if page == "settings" and active_input:
                if event.key == pygame.K_BACKSPACE:
                    nickname = nickname[:-1]
                elif event.key == pygame.K_RETURN:
                    active_input = False
                elif len(nickname) < 16 and event.unicode.isprintable():
                    nickname += event.unicode

    if page == "menu":
        title = big_font.render("PING PONG", True, WHITE)
        window.blit(title, title.get_rect(center=(450, 100)))

        for text, rect in buttons:
            draw_button(text, rect, BLUE if rect.collidepoint(pygame.mouse.get_pos()) else GRAY)

        draw_text("Гравець: " + (nickname or "Без ніку"), small_font, WHITE, 20, 20)

    elif page == "settings":
        draw_text("НАЛАШТУВАННЯ", big_font, WHITE, 230, 90)

        draw_text("Твій нік:", font, WHITE, 250, 160)

        pygame.draw.rect(window, GRAY, (250, 200, 400, 45), border_radius=8)
        pygame.draw.rect(window, BLUE if active_input else WHITE, (250, 200, 400, 45), 2, border_radius=8)

        draw_text(nickname, font, WHITE, 265, 205)

        draw_text("Гучність: " + str(volume), font, WHITE, 250, 260)

        pygame.draw.rect(window, GRAY, (300, 310, 300, 15), border_radius=8)
        pygame.draw.rect(window, GREEN, (300, 310, volume * 3, 15), border_radius=8)
        pygame.draw.circle(window, WHITE, (300 + volume * 3, 317), 10)

        draw_button("НАЗАД", pygame.Rect(350, 430, 200, 50))

    elif page == "skins":
        draw_text("ВИБІР СКІНА", big_font, WHITE, 245, 120)

        for i, color in enumerate(skins):
            rect = pygame.Rect(250 + i * 85, 270, 55, 55)
            pygame.draw.circle(window, color, rect.center, 23)

            if ball_skin == i:
                pygame.draw.circle(window, GREEN, rect.center, 29, 3)

        draw_text("Обери колір м'ячика", small_font, WHITE, 340, 350)
        draw_button("НАЗАД", pygame.Rect(350, 430, 200, 50))

    elif page == "game":
        draw_text("ГРА ПОКИ НЕ ДОДАНА", font, WHITE, 300, 230)
        draw_text("Гравець: " + (nickname or "Без ніку"), small_font, WHITE, 350, 290)

        pygame.draw.circle(window, skins[ball_skin], (450, 370), 20)
        draw_button("НАЗАД", pygame.Rect(350, 480, 200, 50))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
