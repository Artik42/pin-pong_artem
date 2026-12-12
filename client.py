from pygame import *
import socket
import json
from threading import Thread

# --- ПУГАМЕ НАЛАШТУВАННЯ ---
WIDTH, HEIGHT = 800, 600
init()
try:
    mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
except Exception as e:
    print("Помилка ініціалізації mixer:", e)

screen = display.set_mode((WIDTH, HEIGHT))
clock = time.Clock()
display.set_caption("Пінг-Понг")

# --- СЕРВЕР ---
def connect_to_server():
    while True:
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('localhost', 8080))  # Підключення до сервера
            buffer = ""
            game_state = {}
            my_id = int(client.recv(24).decode())
            return my_id, game_state, buffer, client
        except:
            pass


def receive():
    global buffer, game_state, game_over
    while not game_over:
        try:
            data = client.recv(1024).decode()
            if not data:
                game_state["winner"] = -1
                break
            buffer += data
            while "\n" in buffer:
                packet, buffer = buffer.split("\n", 1)
                if packet.strip():
                    game_state = json.loads(packet)
        except:
            game_state["winner"] = -1
            break

# --- ШРИФТИ ---
font_win = font.Font(None, 72)
font_main = font.Font(None, 36)

# --- ЗОБРАЖЕННЯ ---
try:
    bg_img = transform.scale(image.load("background.jpg"), (WIDTH, HEIGHT))
except:
    bg_img = None

try:
    paddle_left_img = transform.scale(image.load("paddle_left.png"), (40, 100))
except:
    paddle_left_img = None

try:
    paddle_right_img = transform.scale(image.load("paddle_right.png"), (40, 100))
except:
    paddle_right_img = None

try:
    ball_img = transform.scale(image.load("ball .png"), (20, 20))
except:
    try:
        ball_img = transform.scale(image.load("ball.png"), (20, 20))
    except:
        ball_img = None

# --- МУЗИКА ТА ЗВУКИ ---
try:
    mixer.music.load("bg.mp3")
    mixer.music.set_volume(0.2)
    mixer.music.play(-1)
except Exception as e:
    print("Не вдалося завантажити/запустити bg.mp3:", e)

try:
    wall_sound = mixer.Sound("wall_hit.wav")
    wall_sound.set_volume(0.5)
except:
    wall_sound = None

try:
    platform_sound = mixer.Sound("platform_sound.mp3")
    platform_sound.set_volume(0.5)
except:
    platform_sound = None

# --- ГРА ---
game_over = False
winner = None
you_winner = None
last_sound_event = None
my_id, game_state, buffer, client = connect_to_server()
Thread(target=receive, daemon=True).start()

while True:
    for e in event.get():
        if e.type == QUIT:
            exit()

        if e.type == KEYDOWN and e.key == K_k and "winner" in game_state and game_state["winner"] is not None:
            game_over = False
            winner = None
            you_winner = None
            last_sound_event = None
            my_id, game_state, buffer, client = connect_to_server()
            Thread(target=receive, daemon=True).start()

    if "countdown" in game_state and game_state["countdown"] > 0:
        screen.fill((0, 0, 0))
        countdown_text = font_win.render(str(game_state["countdown"]), True, (255, 255, 255))
        screen.blit(countdown_text, (WIDTH // 2 - 20, HEIGHT // 2 - 30))
        display.update()
        clock.tick(60)
        continue

    if "winner" in game_state and game_state["winner"] is not None:
        screen.fill((20, 20, 20))

        if you_winner is None:
            you_winner = (game_state["winner"] == my_id)

        text = "Ти переміг!" if you_winner else "Пощастить наступним разом!"
        win_text = font_win.render(text, True, (255, 215, 0))
        text_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(win_text, text_rect)

        restart_text = font_win.render('К - рестарт', True, (255, 215, 0))
        restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 120))
        screen.blit(restart_text, restart_rect)

        display.update()
        clock.tick(60)
        continue

    if game_state:
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill((30, 30, 30))

        draw.line(screen, (100, 100, 100), (0, 60), (WIDTH, 60), 2)

        if paddle_left_img:
            screen.blit(paddle_left_img, (20, game_state["paddles"]["0"]))
        else:
            draw.rect(screen, (0, 255, 0), (20, game_state['paddles']['0'], 20, 100))

        if paddle_right_img:
            screen.blit(paddle_right_img, (WIDTH - 40, game_state["paddles"]["1"]))
        else:
            draw.rect(screen, (255, 0, 255), (WIDTH - 40, game_state['paddles']['1'], 20, 100))

        if ball_img:
            screen.blit(ball_img, (int(game_state["ball"]["x"]) - 10, int(game_state["ball"]['y']) - 10))
        else:
            draw.circle(screen, (255, 255, 255), (int(game_state['ball']['x']), int(game_state['ball']['y'])), 10)

        score_text = font_main.render(f"{game_state['scores'][0]} : {game_state['scores'][1]}", True, (255, 255, 255))
        screen.blit(score_text, (WIDTH // 2 - 25, 20))

        current_sound = game_state.get("sound_event")
        if current_sound and current_sound != last_sound_event:
            if current_sound == "wall_hit" and wall_sound:
                wall_sound.play()
            elif current_sound == "platform_hit" and platform_sound:
                platform_sound.play()
        last_sound_event = current_sound
    else:
        wating_text = font_main.render("Очікування гравців...", True, (255, 255, 255))
        screen.blit(wating_text, (WIDTH // 2 - 120, HEIGHT // 2 - 20))

    display.update()
    clock.tick(60)

    keys = key.get_pressed()
    if keys[K_w]:
        client.send(b"UP")
    elif keys[K_s]:
        client.send(b"DOWN")