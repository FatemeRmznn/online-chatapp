import tkinter as tk
from tkinter import messagebox
from database import authenticate_user


class LoginPage:
    def __init__(self, master, login_callback, register_callback):
        self.master = master
        self.login_callback = login_callback
        self.register_callback = register_callback
        self.create_widgets()

    def create_widgets(self):
        # Title
        title_label = tk.Label(self.master, text="Login", font=("Helvetica", 16))
        title_label.pack(pady=10)

        # Username
        username_label = tk.Label(self.master, text="Username:")
        username_label.pack()
        self.username_entry = tk.Entry(self.master, width=30)
        self.username_entry.pack(pady=5)
        self.username_entry.focus()  # Set focus on the username entry field

        # Password
        password_label = tk.Label(self.master, text="Password:")
        password_label.pack()
        self.password_entry = tk.Entry(self.master, show="*", width=30)
        self.password_entry.pack(pady=5)

        # Login Button
        login_button = tk.Button(self.master, text="Login", command=self.login)
        login_button.pack(pady=10)

        # Register Button
        register_button = tk.Button(self.master, text="Register", command=self.register_callback)
        register_button.pack()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Login Failed", "Please enter both username and password.")
            return

        if authenticate_user(username, password):
            self.login_callback(username)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def clear_entries(self):
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.username_entry.focus()  # Set focus back on the username entry field