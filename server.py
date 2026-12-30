import socket
import threading
from database import update_user_online_status

SERVER_HOST = 'localhost'
SERVER_PORT = 8000

class ChatServer:
    def __init__(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((SERVER_HOST, SERVER_PORT))
        self.clients = {}  # {socket: username}
        self.online_users = {}  # {username: socket}

    def broadcast(self, message, sender_socket=None):
        for client_socket in list(self.clients.keys()):
            if client_socket != sender_socket:
                try:
                    client_socket.send(message.encode('utf-8'))
                except:
                    self.remove_client(client_socket)

    def handle_client(self, client_socket, address):
        try:
            username = client_socket.recv(1024).decode('utf-8')
            self.clients[client_socket] = username
            self.online_users[username] = client_socket
            self.update_online_status(username, True)
            self.broadcast_online_status()

            while True:
                try:
                    message = client_socket.recv(1024).decode('utf-8')
                    if not message:
                        break
                    if message == "LOGOUT":
                        break
                    # Process the message (e.g., send to recipient)
                    recipient, content = message.split(':', 1)
                    if recipient in self.online_users:
                        self.online_users[recipient].send(f"{username}:{content}".encode('utf-8'))
                except ConnectionResetError:
                    break  # Client disconnected abruptly
        except Exception as e:
            print(f"Error handling client {address}: {e}")
        finally:
            self.remove_client(client_socket)

    def remove_client(self, client_socket):
        if client_socket in self.clients:
            username = self.clients[client_socket]
            self.update_online_status(username, False)
            del self.clients[client_socket]
            del self.online_users[username]
            client_socket.close()
            self.broadcast_online_status()

    def update_online_status(self, username, is_online):
        update_user_online_status(username, is_online)

    def broadcast_online_status(self):
        online_users = ','.join(self.clients.values())
        status_message = f"ONLINE_USERS:{online_users}"
        self.broadcast(status_message)

    def start(self):
        self.server_socket.listen()
        print(f"Server is listening on {SERVER_HOST}:{SERVER_PORT}")
        while True:
            client_socket, address = self.server_socket.accept()
            print(f"New connection from {address}")
            thread = threading.Thread(target=self.handle_client, args=(client_socket, address))
            thread.start()

if __name__ == "__main__":
    server = ChatServer()
    server.start()