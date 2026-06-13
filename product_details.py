import tkinter as tk
from tkinter import ttk, messagebox

import sys
import os

# Add parent directory to sys.path for module imports
sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_config import get_connection
from utils.ui_utils import create_header, create_footer

def search_product():
    product = product_entry.get().strip()
    if not product:
        messagebox.showwarning("Input Error", "Please enter a product name to search.")
        return

    global current_results
    current_results = []

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT name, price, quantity
        FROM products
        WHERE name LIKE %s
    """
    cursor.execute(query, (f"%{product}%",))
    rows = cursor.fetchall()

    for row in tree.get_children():
        tree.delete(row)

    for row in rows:
        tree.insert('', tk.END, values=row)

    current_results = rows

    if not rows:
        messagebox.showinfo("No Results", "No product records found.")

    conn.close()

# Variable to hold search results
current_results = []

# Main window
window = tk.Tk()
window.title("Product Details - A and J ALEKA ENTERPRISES")
window.geometry("900x550")
window.configure(bg="white")

create_header(window, "Product Details")

frame = tk.Frame(window, bg="white")
frame.pack(pady=20)

tk.Label(frame, text="Enter Product Name:", bg="white", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10)
product_entry = tk.Entry(frame, width=30, font=("Arial", 12))
product_entry.grid(row=0, column=1, padx=10, pady=10)

search_btn = tk.Button(frame, text="Search", command=search_product, bg="#4CAF50", fg="white", font=("Arial", 12), width=15)
search_btn.grid(row=0, column=2, padx=10, pady=10)

columns = ('Product Name', 'Price', 'Quantity')
tree = ttk.Treeview(window, columns=columns, show='headings', height=15)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150)

tree.pack(pady=20)

create_footer(window)
window.mainloop()