import tkinter as tk
from login import LoginPage
from register import RegisterPage
from chat_page import ChatPage
from database import create_connection


class ChatApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Chat App")
        self.conn = create_connection()
        self.current_user = None
        self.current_page = None
        self.online_users = set()
        self.show_login_page()
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)  # Add this line

    def update_online_status_gui(self, online_users):
        self.online_users = online_users
        if hasattr(self, 'current_page') and isinstance(self.current_page, ChatPage):
            self.current_page.update_online_status(online_users)

    def show_login_page(self):
        self.clear_current_page()
        self.current_user = None  # Reset the current user
        self.current_page = LoginPage(self.master, self.login_callback, self.show_register_page)

    def show_register_page(self):
        self.clear_current_page()
        self.current_page = RegisterPage(self.master, self.show_login_page)

    def show_chat_page(self):
        self.clear_current_page()
        self.current_page = ChatPage(
            self.master,
            self.current_user,
            self.update_online_status_gui,
            self.show_login_page  # This is the logout_callback
        )

    def clear_current_page(self):
        if self.current_page:
            for widget in self.master.winfo_children():
                widget.destroy()

    def login_callback(self, username):
        self.current_user = username
        self.show_chat_page()
        if self.current_page and isinstance(self.current_page, LoginPage):
            self.current_page.clear_entries()

    def on_closing(self):
        if self.current_page and isinstance(self.current_page, ChatPage):
            self.current_page.close_connection()
        self.conn.close()  # Close the database connection
        self.master.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApp(root)
    root.mainloop()