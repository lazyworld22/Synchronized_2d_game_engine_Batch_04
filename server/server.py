import socket
import time
import random

HOST = '0.0.0.0'
PORT = 5555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("Waiting for 2 players...")

clients = []

while len(clients) < 2:
    conn, addr = server.accept()
    conn.setblocking(False)
    clients.append(conn)
    print(f"Player {len(clients)} connected")

# Assign IDs
for i, conn in enumerate(clients):
    conn.send(f"ID:{i}\n".encode())

# Game state
snakes = [
    [[150, 200]],
    [[450, 200]]
]

directions = [None, None]
scores = [0, 0]
alive = [True, True]
spawn_protection = [10, 10]

food = [random.randrange(100, 500, 10), random.randrange(100, 300, 10)]

def get_safe_spawn(other_pos):
    while True:
        new_pos = [
            random.randrange(100, 500, 10),
            random.randrange(100, 300, 10)
        ]
        if abs(new_pos[0] - other_pos[0]) > 60:
            return new_pos

buffers = ["", ""]

while True:

    # Input handling (fixed TCP parsing)
    for i, conn in enumerate(clients):
        try:
            data = conn.recv(1024).decode()
            if data:
                buffers[i] += data

                while "\n" in buffers[i]:
                    msg, buffers[i] = buffers[i].split("\n", 1)
                    msg = msg.strip()

                    if msg == "RESPAWN" and not alive[i]:
                        other = snakes[1 - i][0]
                        snakes[i] = [get_safe_spawn(other)]
                        alive[i] = True
                        scores[i] = 0
                        spawn_protection[i] = 10
                        directions[i] = None

                    elif msg in ["UP", "DOWN", "LEFT", "RIGHT"]:
                        directions[i] = msg

        except:
            pass

    # Movement
    for i in range(2):

        if not alive[i] or directions[i] is None:
            continue

        head = snakes[i][0].copy()

        if directions[i] == "UP":
            head[1] -= 10
        elif directions[i] == "DOWN":
            head[1] += 10
        elif directions[i] == "LEFT":
            head[0] -= 10
        elif directions[i] == "RIGHT":
            head[0] += 10

        # Wall death
        if head[0] < 0 or head[0] > 590 or head[1] < 0 or head[1] > 390:
            alive[i] = False
            scores[i] = 0
            continue

        snakes[i].insert(0, head)

        # Food
        if head == food:
            scores[i] += 1
            food = [random.randrange(100, 500, 10), random.randrange(100, 300, 10)]
        else:
            snakes[i].pop()

    # Reduce spawn protection
    for i in range(2):
        if spawn_protection[i] > 0:
            spawn_protection[i] -= 1

    # Collision
    for i in range(2):
        for j in range(2):
            if i != j and alive[i] and spawn_protection[i] == 0:
                if snakes[i][0] in snakes[j]:
                    alive[i] = False
                    scores[i] = 0

    # Send state
    data = f"{snakes}|{food}|{scores}|{alive}\n"

    for conn in clients:
        try:
            conn.send(data.encode())
        except:
            pass

    time.sleep(0.1)