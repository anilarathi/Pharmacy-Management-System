import tkinter as tk
from tkinter import messagebox

from database import create_database
from admin import open_admin
from customer import open_customer


# CREATE DATABASE
create_database()


# MAIN WINDOW
root = tk.Tk()
root.title("Pharmacy Management System")
root.geometry("700x500")
root.resizable(False, False)


# TITLE
tk.Label(
    root,
    text="PHARMACY MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold")
).pack(pady=50)


# WELCOME MESSAGE
tk.Label(
    root,
    text="Welcome!",
    font=("Arial", 16)
).pack(pady=10)


# ADMIN LOGIN BUTTON
tk.Button(
    root,
    text="Admin Login",
    width=25,
    height=2,
    font=("Arial", 12),
    command=open_admin
).pack(pady=15)


# CUSTOMER LOGIN BUTTON
tk.Button(
    root,
    text="Customer Login",
    width=25,
    height=2,
    font=("Arial", 12),
    command=open_customer
).pack(pady=15)


# EXIT BUTTON
def exit_application():

    answer = messagebox.askyesno(
        "Exit",
        "Do you want to close the application?"
    )

    if answer:
        root.destroy()


tk.Button(
    root,
    text="Exit",
    width=25,
    height=2,
    font=("Arial", 12),
    command=exit_application
).pack(pady=15)


# RUN APPLICATION
root.mainloop()