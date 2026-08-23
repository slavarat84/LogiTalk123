import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class LogiTalkClient:

    def __init__(self, root):
        self.root = root

        self.root.title("LogiTalk")
        self.root.geometry("750x550")
        self.root.minsize(600, 450)

        self.sock = None
        self.running = False

        self.create_interface()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

    # =========================
    # GUI
    # =========================

    def create_interface(self):

        top = ttk.Frame(
            self.root,
            padding=10
        )

        top.pack(fill="x")

        # IP
        ttk.Label(
            top,
            text="Сервер:"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        self.server_entry = ttk.Entry(
            top,
            width=18
        )

        self.server_entry.insert(
            0,
            "127.0.0.1"
        )

        self.server_entry.grid(
            row=0,
            column=1,
            padx=5
        )

        # PORT
        ttk.Label(
            top,
            text="Порт:"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        self.port_entry = ttk.Entry(
            top,
            width=8
        )

        self.port_entry.insert(
            0,
            "5000"
        )

        self.port_entry.grid(
            row=0,
            column=3,
            padx=5
        )

        # NAME
        ttk.Label(
            top,
            text="Ім'я:"
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        self.name_entry = ttk.Entry(
            top,
            width=14
        )

        self.name_entry.insert(
            0,
            "User"
        )

        self.name_entry.grid(
            row=0,
            column=5,
            padx=5
        )

        # CONNECT
        self.connect_button = ttk.Button(
            top,
            text="Підключитися",
            command=self.connect
        )

        self.connect_button.grid(
            row=0,
            column=6,
            padx=10
        )

        # =========================
        # CHAT
        # =========================

        chat_frame = ttk.Frame(
            self.root,
            padding=(10, 0, 10, 10)
        )

        chat_frame.pack(
            fill="both",
            expand=True
        )

        self.chat = tk.Text(
            chat_frame,
            state="disabled",
            wrap="word",
            font=("Arial", 11)
        )

        self.chat.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            chat_frame,
            command=self.chat.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.chat.config(
            yscrollcommand=scrollbar.set
        )

        # =========================
        # MESSAGE
        # =========================

        bottom = ttk.Frame(
            self.root,
            padding=10
        )

        bottom.pack(fill="x")

        self.message_entry = ttk.Entry(
            bottom,
            font=("Arial", 11)
        )

        self.message_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

        self.send_button = ttk.Button(
            bottom,
            text="Надіслати",
            command=self.send_message
        )

        self.send_button.pack(
            side="left",
            padx=10
        )

        # STATUS

        self.status = ttk.Label(
            self.root,
            text="Статус: не підключено",
            padding=10
        )

        self.status.pack(
            anchor="w"
        )

    # =========================
    # CHAT LOG
    # =========================

    def add_message(self, text):

        time = datetime.now().strftime("%H:%M")

        self.chat.config(
            state="normal"
        )

        self.chat.insert(
            "end",
            f"[{time}] {text}\n"
        )

        self.chat.see("end")

        self.chat.config(
            state="disabled"
        )

    # =========================
    # CONNECT
    # =========================

    def connect(self):

        if self.running:
            return

        host = self.server_entry.get().strip()
        name = self.name_entry.get().strip()

        if not name:
            name = "User"

        try:
            port = int(
                self.port_entry.get().strip()
            )

        except ValueError:
            messagebox.showerror(
                "Помилка",
                "Порт повинен бути числом."
            )

            return

        try:

            self.sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            self.sock.connect(
                (host, port)
            )

            self.running = True

            self.connect_button.config(
                state="disabled"
            )

            self.status.config(
                text=f"Статус: підключено до {host}:{port}"
            )

            self.add_message(
                f"[СИСТЕМА] Підключено до {host}:{port}"
            )

            # Надсилаємо ім'я
            self.sock.sendall(
                (name + "\n").encode("utf-8")
            )

            # Потік отримання повідомлень
            threading.Thread(
                target=self.receive_messages,
                daemon=True
            ).start()

            self.message_entry.focus()

        except OSError as error:

            self.status.config(
                text="Статус: помилка"
            )

            messagebox.showerror(
                "Помилка підключення",
                str(error)
            )

    # =========================
    # RECEIVE
    # =========================

    def receive_messages(self):

        buffer = ""

        try:

            while self.running:

                data = self.sock.recv(4096)

                if not data:
                    break

                buffer += data.decode(
                    "utf-8",
                    errors="replace"
                )

                while "\n" in buffer:

                    line, buffer = buffer.split(
                        "\n",
                        1
                    )

                    line = line.strip()

                    if not line:
                        continue

                    if line == "NAME":
                        continue

                    self.root.after(
                        0,
                        self.add_message,
                        line
                    )

        except OSError:
            pass

        finally:

            if self.running:

                self.root.after(
                    0,
                    self.disconnected
                )

    # =========================
    # SEND
    # =========================

    def send_message(self):

        if not self.running:

            messagebox.showwarning(
                "LogiTalk",
                "Спочатку підключіться до сервера."
            )

            return

        text = self.message_entry.get().strip()

        if not text:
            return

        try:

            self.sock.sendall(
                (text + "\n").encode("utf-8")
            )

            self.message_entry.delete(
                0,
                "end"
            )

        except OSError:

            self.disconnected()

    # =========================
    # DISCONNECT
    # =========================

    def disconnected(self):

        if not self.running:
            return

        self.running = False

        try:
            self.sock.close()
        except:
            pass

        self.sock = None

        self.connect_button.config(
            state="normal"
        )

        self.status.config(
            text="Статус: з'єднання втрачено"
        )

        self.add_message(
            "[СИСТЕМА] З'єднання втрачено."
        )

    # =========================
    # CLOSE
    # =========================

    def close(self):

        self.running = False

        try:
            if self.sock:
                self.sock.shutdown(
                    socket.SHUT_RDWR
                )

                self.sock.close()

        except:
            pass

        self.root.destroy()


# =============================
# START
# =============================

if __name__ == "__main__":

    root = tk.Tk()

    app = LogiTalkClient(root)

    root.mainloop()