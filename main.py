

import tkinter as tk
from tkinter import messagebox
import subprocess
import os
from datetime import datetime

# --- DPI Scaling for High-Resolution Displays ---
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

def launch_script(script_path):
    if not os.path.exists(script_path):
        messagebox.showerror("File Not Found", f"'{script_path}' does not exist.")
        return
    try:
        subprocess.Popen(["python", script_path])
    except Exception as e:
        messagebox.showerror("Error", f"Failed to open {script_path}.\nError: {e}")

def open_add_product():
    launch_script("modules/add_product.py")

def open_sales_entry():
    launch_script("modules/sales_entry.py")

def open_customer_details():
    launch_script("modules/customer_details.py")

def open_sales_analyst():
    launch_script("modules/sales_analytics.py")

def quit_app():
    if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
        root.destroy()

def update_datetime():
    now = datetime.now().strftime("%B %d, %Y %H:%M:%S")
    datetime_label.config(text=now)
    root.after(1000, update_datetime)

# =========================== Root Setup ===========================
root = tk.Tk()
root.title("A and J ALEKA ENTERPRISES - Store Software")
root.state('zoomed')
root.minsize(900, 600)
root.configure(bg="#f7f7f5")

font_title = ("Arial", 28, "bold")
font_button = ("Arial", 11, "bold")

layout_frame = tk.Frame(root, bg="#f7f7f5")
layout_frame.pack(expand=True, fill="both")

title_label = tk.Label(
    layout_frame,
    text="A and J ALEKA ENTERPRISES",
    font=font_title,
    bg="#f7f7f5",
    fg="#333333"
)
title_label.pack(pady=10)

main_frame = tk.Frame(layout_frame, bg="#f7f7f5")
main_frame.pack(expand=True, fill="both", padx=30, pady=10)

nav_frame = tk.Frame(main_frame, bg="#007777", width=250)
nav_frame.pack(side="left", fill="y", padx=(0, 20))
nav_frame.pack_propagate(False)

def on_enter(e):
    e.widget['bg'] = '#c0d6d6'

def on_leave(e):
    e.widget['bg'] = 'white'

def create_nav_button(text, command):
    btn = tk.Button(
        nav_frame,
        text=text,
        font=font_button,
        width=20,
        height=2,
        bg="white",
        fg="#007777",
        bd=0,
        relief="flat",
        activebackground="#a4c2c2",
        command=command,
        highlightthickness=0,
        cursor="hand2",
        padx=5,
        pady=5
    )
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn

tk.Label(nav_frame, height=2, bg="#007777").pack()  # Spacer

create_nav_button("➕ Add Product", open_add_product).pack(pady=10)
tk.Frame(nav_frame, height=1, bg="#005555").pack(fill="x", padx=15, pady=(0,10))

create_nav_button("📦 Sales Entry", open_sales_entry).pack(pady=10)
tk.Frame(nav_frame, height=1, bg="#005555").pack(fill="x", padx=15, pady=(0,10))

create_nav_button("👥 Customer Details", open_customer_details).pack(pady=10)
tk.Frame(nav_frame, height=1, bg="#005555").pack(fill="x", padx=15, pady=(0,10))

create_nav_button("📊 Sales Analyst", open_sales_analyst).pack(pady=10)

content_frame = tk.Frame(main_frame, bg="white", bd=2, relief="flat")
content_frame.pack(side="left", expand=True, fill="both")
content_frame.configure(highlightbackground="#ddd", highlightthickness=1)

tk.Label(content_frame, text="Welcome to", font=("Arial", 16), bg="white", fg="#333").pack(pady=(100, 10))
tk.Label(content_frame, text="A and J ALEKA ENTERPRISES", font=("Arial", 20, "bold"), bg="white", fg="#333").pack()

footer_frame = tk.Frame(root, bg="#007777", height=50)
footer_frame.pack(side="bottom", fill="x")
footer_frame.pack_propagate(False)

powered_label = tk.Label(
    footer_frame,
    text="Powered by Rohan Alam | Version 1.0",
    bg="#007777",
    fg="white",
    font=("Arial", 10, "bold")
)
powered_label.pack(side="top", pady=(5, 0))

info_frame = tk.Frame(footer_frame, bg="#007777")
info_frame.pack(side="top", fill="x")

owner_label = tk.Label(
    info_frame,
    text="Owner: Adil | Sovaganj | Garalbari | Jalpaiguri | 735132",
    bg="#007777",
    fg="white",
    font=("Arial", 9)
)
owner_label.pack(side="left", padx=10, pady=(0, 5))

datetime_label = tk.Label(
    info_frame,
    text="",
    bg="#007777",
    fg="white",
    font=("Arial", 9)
)
datetime_label.pack(side="right", padx=10, pady=(0, 5))

update_datetime()

root.mainloop()

