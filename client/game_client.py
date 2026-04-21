import pygame
import socket

def show_menu(screen, font):
    while True:
        screen.fill((30, 30, 30))

        title = font.render("MULTIPLAYER SNAKE GAME", True, (255, 255, 255))
        start = font.render("Press ENTER to Start", True, (200, 200, 200))
        quit_text = font.render("Press Q to Quit", True, (200, 200, 200))

        screen.blit(title, (120, 120))
        screen.blit(start, (170, 180))
        screen.blit(quit_text, (190, 220))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return
                elif event.key == pygame.K_q:
                    pygame.quit()
                    quit()

HOST = input("Enter server IP: ")
PORT = 5555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
client.setblocking(False)

# Player ID
player_id = 0
try:
    msg = client.recv(1024).decode()
    if msg.startswith("ID:"):
        player_id = int(msg.split(":")[1])
except:
    pass

pygame.init()
pygame.mixer.init()

# Optional music
pygame.mixer.music.load("client/assets/bg_music.mp3")
pygame.mixer.music.play(-1)
screen = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Multiplayer Snake")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

direction = None

snakes = [[[100,200]], [[400,200]]]
food = [200, 200]
scores = [0, 0]
alive = [True, True]

show_menu(screen, font)

game_started = False
buffer = ""

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_q:
                running = False

            if event.key == pygame.K_r:
                client.send("RESPAWN\n".encode())

            if event.key == pygame.K_UP:
                direction = "UP"
            elif event.key == pygame.K_DOWN:
                direction = "DOWN"
            elif event.key == pygame.K_LEFT:
                direction = "LEFT"
            elif event.key == pygame.K_RIGHT:
                direction = "RIGHT"

    # Send direction
    try:
        if direction:
            client.send((direction + "\n").encode())
    except:
        pass

    # Receive (fixed TCP parsing)
    try:
        data = client.recv(4096).decode()
        if data:
            buffer += data

            while "\n" in buffer:
                msg, buffer = buffer.split("\n", 1)

                if msg:
                    s, f, sc, al = msg.split("|")
                    snakes = eval(s)
                    food = eval(f)
                    scores = eval(sc)
                    alive = eval(al)
                    game_started = True
    except:
        pass

    screen.fill((20, 40, 20))

    if not game_started:
        loading = font.render("Waiting for players...", True, (255,255,255))
        screen.blit(loading, (180, 180))
    else:
        pygame.draw.rect(screen, (255, 0, 0), (food[0], food[1], 10, 10))

        colors = [(0,255,0), (0,0,255)]

        for i in range(2):
            for block in snakes[i]:
                pygame.draw.rect(screen, (0,0,0), (block[0]-1, block[1]-1, 12, 12))
                pygame.draw.rect(screen, colors[i], (block[0], block[1], 10, 10))

        text = font.render(f"P1: {scores[0]}  P2: {scores[1]}", True, (255,255,255))
        screen.blit(text, (10, 10))

        # ✅ Correct death display
        if game_started and player_id < len(alive) and not alive[player_id]:
            death = font.render("YOU DIED - Press R", True, (255,0,0))
            screen.blit(death, (180, 180))

    pygame.display.update()
    clock.tick(10)

pygame.quit()