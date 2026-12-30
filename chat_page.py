import tkinter as tk
from tkinter import scrolledtext
import socket
import threading
from database import get_other_users, send_message, load_chat_history


class ChatPage:
    def __init__(self, master, current_user, update_callback, logout_callback):
        self.master = master
        self.current_user = current_user
        self.update_callback = update_callback
        self.logout_callback = logout_callback  # New: add logout callback
        self.chat_partner = None
        self.online_users = set()
        self.client_socket = None
        self.receive_thread = None
        self.create_widgets()
        self.connect_to_server()

    def create_widgets(self):
        self.master.geometry("600x400")  # Set window size

        # Left frame for user list and logout button
        left_frame = tk.Frame(self.master, width=200)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH)

        user_label = tk.Label(left_frame, text="Users")
        user_label.pack(pady=5)

        self.user_listbox = tk.Listbox(left_frame, height=15)
        self.user_listbox.pack(fill=tk.BOTH, expand=True)
        self.user_listbox.bind('<<ListboxSelect>>', self.on_user_select)
        self.populate_user_list()

        # New: Add logout button
        logout_button = tk.Button(left_frame, text="Logout", command=self.logout)
        logout_button.pack(pady=10)

        # Right frame for chat
        right_frame = tk.Frame(self.master)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        chat_label = tk.Label(right_frame, text="Chat")
        chat_label.pack(pady=5)

        self.chat_history = scrolledtext.ScrolledText(right_frame, state='disabled', height=15)
        self.chat_history.pack(fill=tk.BOTH, expand=True)

        message_frame = tk.Frame(right_frame)
        message_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.message_entry = tk.Entry(message_frame)
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        send_button = tk.Button(message_frame, text="Send", command=self.send_message)
        send_button.pack(side=tk.RIGHT, padx=5)

    def populate_user_list(self):
        other_users = get_other_users(self.current_user)
        for user in other_users:
            self.user_listbox.insert(tk.END, user)

    def on_user_select(self, event):
        selection = self.user_listbox.curselection()
        if selection:
            self.chat_partner = self.user_listbox.get(selection[0])
            self.load_chat_history()

    def send_message(self):
        if not self.chat_partner or not self.client_socket:
            return
        message = self.message_entry.get().strip()
        if message:
            full_message = f"{self.chat_partner}:{message}"
            try:
                self.client_socket.send(full_message.encode('utf-8'))
                self.message_entry.delete(0, tk.END)
                self.display_message(self.current_user, message)
            except Exception as e:
                print(f"Error sending message: {e}")

    def display_message(self, sender, content):
        self.chat_history.config(state='normal')
        self.chat_history.insert(tk.END, f"{sender}: {content}\n")
        self.chat_history.config(state='disabled')
        self.chat_history.see(tk.END)

    def update_online_status(self, online_users):
        self.online_users = online_users
        for i in range(self.user_listbox.size()):
            username = self.user_listbox.get(i)
            if username in self.online_users:
                self.user_listbox.itemconfig(i, {'bg': 'light green'})
            else:
                self.user_listbox.itemconfig(i, {'bg': 'white'})
        # Remove the following line:
        # self.update_callback(online_users)

    def load_chat_history(self):
        self.chat_history.config(state='normal')
        self.chat_history.delete('1.0', tk.END)
        history = load_chat_history(self.current_user, self.chat_partner)
        for message in history:
            sender, content, timestamp = message
            self.chat_history.insert(tk.END, f"{sender} ({timestamp}): {content}\n")
        self.chat_history.config(state='disabled')
        self.chat_history.see(tk.END)

    def connect_to_server(self):
        SERVER_HOST = 'localhost'  # Use 'localhost' for same machine
        SERVER_PORT = 8000
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client_socket.connect((SERVER_HOST, SERVER_PORT))
            self.client_socket.send(self.current_user.encode('utf-8'))
            self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            self.receive_thread.start()
        except Exception as e:
            print(f"Error connecting to server: {e}")

    def receive_messages(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                if message.startswith("ONLINE_USERS:"):
                    online_users = set(message.split(":")[1].split(","))
                    self.master.after(0, lambda: self.update_online_status(online_users))
                else:
                    sender, content = message.split(":", 1)
                    self.master.after(0, lambda: self.display_message(sender, content))
            except Exception as e:
                print(f"Error in receive_messages: {e}")
                break
        print("Receive messages loop ended")

    def logout(self):
        if self.client_socket:
            try:
                self.client_socket.send("LOGOUT".encode('utf-8'))
                self.client_socket.shutdown(socket.SHUT_RDWR)
                self.client_socket.close()
            except:
                pass
        self.logout_callback()  # Call the logout callback to return to login page

    def close_connection(self):
        if self.client_socket:
            try:
                self.client_socket.send("LOGOUT".encode('utf-8'))
                self.client_socket.close()
            except:
                pass


