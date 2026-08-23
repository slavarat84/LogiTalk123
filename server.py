import socket
import threading

HOST = "0.0.0.0"
PORT = 5000

clients = {}
lock = threading.Lock()


def broadcast(message, exclude=None):
    data = (message + "\n").encode("utf-8")

    with lock:
        for client in list(clients):
            if client == exclude:
                continue

            try:
                client.sendall(data)
            except OSError:
                remove_client(client)


def remove_client(client):
    with lock:
        name = clients.pop(client, None)

    try:
        client.close()
    except OSError:
        pass

    if name:
        broadcast(f"[СИСТЕМА] {name} вийшов із чату.")


def handle_client(client, address):
    try:
        # Просимо клієнта надіслати ім'я
        client.sendall(b"NAME\n")

        file = client.makefile(
            "r",
            encoding="utf-8",
            newline="\n"
        )

        name = file.readline().strip()

        if not name:
            name = f"User-{address[1]}"

        with lock:
            clients[client] = name

        client.sendall(
            f"[СИСТЕМА] Ви підключені як {name}.\n".encode("utf-8")
        )

        broadcast(
            f"[СИСТЕМА] {name} приєднався до чату.",
            exclude=client
        )

        for line in file:
            message = line.strip()

            if not message:
                continue

            broadcast(f"{name}: {message}")

    except (ConnectionResetError, BrokenPipeError, OSError):
        pass

    finally:
        remove_client(client)


def main():
    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))
    server.listen(50)

    print("================================")
    print("       LogiTalk Server")
    print("================================")
    print(f"Сервер запущено на порту: {PORT}")
    print("Очікування підключень...\n")

    while True:
        client, address = server.accept()

        print(
            f"[+] Підключення: "
            f"{address[0]}:{address[1]}"
        )

        threading.Thread(
            target=handle_client,
            args=(client, address),
            daemon=True
        ).start()


if __name__ == "__main__":
    main()