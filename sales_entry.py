import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from datetime import datetime
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.ui_utils import create_header, create_footer

def calculate_totals(*args):
    try:
        price = float(entry_price.get())
        qty = int(entry_qty.get())
        total = price * qty
        entry_total_amount.config(state='normal')
        entry_total_amount.delete(0, tk.END)
        entry_total_amount.insert(0, str(total))
        entry_total_amount.config(state='readonly')
        calculate_due()
    except:
        entry_total_amount.config(state='normal')
        entry_total_amount.delete(0, tk.END)
        entry_total_amount.config(state='readonly')

def calculate_due(*args):
    try:
        total = float(entry_total_amount.get())
        payment = float(entry_payment.get())
        due = total - payment
        entry_due.config(state='normal')
        entry_due.delete(0, tk.END)
        entry_due.insert(0, str(due))
        entry_due.config(state='readonly')
    except:
        entry_due.config(state='normal')
        entry_due.delete(0, tk.END)
        entry_due.config(state='readonly')

def save_data():
    cname = entry_cname.get()
    cmobile = entry_cmobile.get()
    pname = entry_pname.get()
    price = entry_price.get()
    qty = entry_qty.get()
    total = entry_total_amount.get()
    payment = entry_payment.get()
    payment_mode = payment_mode_var.get()
    due = entry_due.get()
    date = datetime.now().strftime('%Y-%m-%d')

    if not all([cname, cmobile, pname, price, qty, total, payment, payment_mode]):
        messagebox.showwarning("Input Error", "All fields are required.")
        return

    try:
        con = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cur = con.cursor()
        query = "INSERT INTO saless (customer_name, mobile, product_name, price, quantity, total_amount, payment, payment_mode, due, date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
        cur.execute(query, (cname, cmobile, pname, price, qty, total, payment, payment_mode, due, date))
        con.commit()
        con.close()
        messagebox.showinfo("Success", "Sales entry saved!")
        clear_form()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def clear_form():
    for entry in [entry_cname, entry_cmobile, entry_pname, entry_price, entry_qty, entry_payment]:
        entry.delete(0, tk.END)
    entry_total_amount.config(state='normal')
    entry_total_amount.delete(0, tk.END)
    entry_total_amount.config(state='readonly')
    entry_due.config(state='normal')
    entry_due.delete(0, tk.END)
    entry_due.config(state='readonly')
    payment_mode_var.set('Online')

def exit_app():
    root.destroy()

# GUI
root = tk.Tk()
root.title("Sales Entry - A and J ALEKA ENTERPRISES")
root.attributes('-fullscreen', True)  # ✅ Fullscreen
root.config(bg="white")

# ✅ Create centered heading with background color
header_frame = tk.Frame(root, bg="#007777")
header_frame.pack(fill=tk.X)
header_label = tk.Label(header_frame, text="Sales Entry - A and J ALEKA ENTERPRISES", font=("Segoe UI", 18, "bold"), fg="white", bg="#007777")
header_label.pack(pady=10)

main_frame = tk.Frame(root, bg="#f4f6f7")
main_frame.pack(pady=20)

tk.Label(main_frame, text="Customer Name:", bg="#f4f6f7").grid(row=0, column=0, sticky="e", padx=5, pady=5)
entry_cname = tk.Entry(main_frame, width=30)
entry_cname.grid(row=0, column=1, padx=5, pady=5)

tk.Label(main_frame, text="Mobile Number:", bg="#f4f6f7").grid(row=0, column=2, sticky="e", padx=5, pady=5)
entry_cmobile = tk.Entry(main_frame, width=20)
entry_cmobile.grid(row=0, column=3, padx=5, pady=5)

tk.Label(main_frame, text="Product Name:", bg="#f4f6f7").grid(row=1, column=0, sticky="e", padx=5, pady=5)
entry_pname = tk.Entry(main_frame, width=30)
entry_pname.grid(row=1, column=1, padx=5, pady=5)

tk.Label(main_frame, text="Price (₹):", bg="#f4f6f7").grid(row=1, column=2, sticky="e", padx=5, pady=5)
entry_price = tk.Entry(main_frame, width=20)
entry_price.grid(row=1, column=3, padx=5, pady=5)

tk.Label(main_frame, text="Quantity:", bg="#f4f6f7").grid(row=2, column=0, sticky="e", padx=5, pady=5)
entry_qty = tk.Entry(main_frame, width=10)
entry_qty.grid(row=2, column=1, padx=5, pady=5, sticky="w")

tk.Label(main_frame, text="Total Amount (₹):", bg="#f4f6f7").grid(row=2, column=2, sticky="e", padx=5, pady=5)
entry_total_amount = tk.Entry(main_frame, width=20, state="readonly")
entry_total_amount.grid(row=2, column=3, padx=5, pady=5)

tk.Label(main_frame, text="Payment (₹):", bg="#f4f6f7").grid(row=3, column=0, sticky="e", padx=5, pady=5)
entry_payment = tk.Entry(main_frame, width=20)
entry_payment.grid(row=3, column=1, padx=5, pady=5)

tk.Label(main_frame, text="Payment Mode:", bg="#f4f6f7").grid(row=3, column=2, sticky="e", padx=5, pady=5)
payment_mode_var = tk.StringVar(value="Online")
payment_mode_dropdown = ttk.Combobox(main_frame, textvariable=payment_mode_var, values=["Online", "Offline"], state="readonly", width=18)
payment_mode_dropdown.grid(row=3, column=3, padx=5, pady=5)

tk.Label(main_frame, text="Due (₹):", bg="#f4f6f7").grid(row=4, column=0, sticky="e", padx=5, pady=5)
entry_due = tk.Entry(main_frame, width=20, state="readonly")
entry_due.grid(row=4, column=1, padx=5, pady=5)

# Buttons
btn_frame = tk.Frame(root, bg="#f4f6f7")
btn_frame.pack(pady=20)

ttk.Button(btn_frame, text="💾 Save Entry", command=save_data).grid(row=0, column=0, padx=15)
ttk.Button(btn_frame, text="🔄 Clear", command=clear_form).grid(row=0, column=1, padx=15)
ttk.Button(btn_frame, text="❌ Exit", command=exit_app).grid(row=0, column=2, padx=15)  # ✅ Exit button

# Trigger calculations
entry_price.bind("<KeyRelease>", calculate_totals)
entry_qty.bind("<KeyRelease>", calculate_totals)
entry_payment.bind("<KeyRelease>", calculate_due)

create_footer(root)
root.mainloop()
