import socket
import threading

SERVER_HOST = 'localhost'
SERVER_PORT = 8000  # Change the port number here


class Client:
    def __init__(self, username, update_online_status_gui):
        self.username = username
        self.update_online_status_gui = update_online_status_gui
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect((SERVER_HOST, SERVER_PORT))
        self.client_socket.send(self.username.encode('utf-8'))

        receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
        receive_thread.start()

    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if message.startswith("ONLINE_USERS:"):
                    online_users = set(message.split(":")[1].split(","))
                    self.update_online_status_gui(online_users)
                else:
                    # Handle regular messages
                    sender, content = message.split(":", 1)
                    print(f"{sender}: {content}")
            except Exception as e:
                print(f"Error in receive_messages: {e}")
                break

    def send_message(self, recipient, message):
        full_message = f"{self.username}:{recipient}:{message}"
        self.client_socket.send(full_message.encode('utf-8'))