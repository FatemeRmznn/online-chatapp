import tkinter as tk
from tkinter import messagebox
from database import create_user


class RegisterPage:
    def __init__(self, master, register_callback):
        self.master = master
        self.register_callback = register_callback
        self.create_widgets()

    def create_widgets(self):
        # Title
        title_label = tk.Label(self.master, text="Register", font=("Helvetica", 16))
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

        # Confirm Password
        confirm_password_label = tk.Label(self.master, text="Confirm Password:")
        confirm_password_label.pack()
        self.confirm_password_entry = tk.Entry(self.master, show="*", width=30)
        self.confirm_password_entry.pack(pady=5)

        # Register Button
        register_button = tk.Button(self.master, text="Register", command=self.register)
        register_button.pack(pady=10)

        # Back to Login Button
        back_button = tk.Button(self.master, text="Back to Login", command=self.register_callback)
        back_button.pack()

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()

        if not username or not password or not confirm_password:
            messagebox.showerror("Registration Failed", "All fields are required.")
            return

        if password != confirm_password:
            messagebox.showerror("Registration Failed", "Passwords do not match.")
            self.clear_entries()
            return

        success, message = create_user(username, password)
        if success:
            messagebox.showinfo("Registration Successful", message)
            self.clear_entries()
            self.register_callback()
        else:
            messagebox.showerror("Registration Failed", message)
            self.clear_entries()

    def clear_entries(self):
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_password_entry.delete(0, tk.END)
        self.username_entry.focus()  # Set focus back on the username entry field