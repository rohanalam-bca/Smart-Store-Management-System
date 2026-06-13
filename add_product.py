import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pymysql
import csv
from datetime import datetime
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.ui_utils import create_footer

selected_product_id = None

def save_data():
    pname = entry_pname.get()
    price = entry_price.get()
    qty = entry_qty.get()
    added_date = datetime.now().date()

    if pname == "" or price == "" or qty == "":
        messagebox.showwarning("Input Error", "All fields are required.")
        return

    try:
        connection = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cursor = connection.cursor()
        query = "INSERT INTO products (name, price, quantity, added_date) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (pname, price, qty, added_date))
        connection.commit()
        connection.close()
        messagebox.showinfo("Success", "Product saved successfully!")
        clear_form()
        search_data()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def search_data():
    keyword = entry_search.get()
    try:
        connection = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cursor = connection.cursor()
        query = "SELECT id, added_date, name, price, quantity FROM products WHERE name LIKE %s"
        cursor.execute(query, (f"%{keyword}%",))
        results = cursor.fetchall()
        connection.close()

        for row in result_table.get_children():
            result_table.delete(row)

        if results:
            for row in results:
                try:
                    total_amount = float(row[3]) * float(row[4])
                    row_with_total = row + (f"{total_amount:.2f}",)
                    result_table.insert("", tk.END, values=row_with_total)
                except (ValueError, TypeError):
                    row_with_total = row + ("0.00",)
                    result_table.insert("", tk.END, values=row_with_total)
        else:
            result_table.insert("", tk.END, values=("No", "Results", "Found", "", "", ""))
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def on_result_select(event):
    global selected_product_id
    selected = result_table.focus()
    if not selected:
        return

    values = result_table.item(selected, "values")
    if values[0] in ["No", ""]:
        return

    selected_product_id = values[0]
    entry_pname.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_qty.delete(0, tk.END)

    entry_pname.insert(0, values[2])
    entry_price.insert(0, values[3])
    entry_qty.insert(0, values[4])

def edit_data():
    global selected_product_id
    if not selected_product_id:
        messagebox.showwarning("Select Product", "Please select a product to edit.")
        return

    pname = entry_pname.get()
    price = entry_price.get()
    qty = entry_qty.get()

    if pname == "" or price == "" or qty == "":
        messagebox.showwarning("Input Error", "All fields are required.")
        return

    try:
        connection = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cursor = connection.cursor()
        query = "UPDATE products SET name = %s, price = %s, quantity = %s WHERE id = %s"
        cursor.execute(query, (pname, price, qty, selected_product_id))
        connection.commit()
        connection.close()
        messagebox.showinfo("Updated", "Product updated successfully!")
        clear_form()
        search_data()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def delete_data():
    global selected_product_id
    if not selected_product_id:
        messagebox.showwarning("Select Product", "Please select a product to delete.")
        return

    confirm = messagebox.askyesno("Delete?", "Are you sure you want to delete this product?")
    if not confirm:
        return

    try:
        connection = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cursor = connection.cursor()
        query = "DELETE FROM products WHERE id = %s"
        cursor.execute(query, (selected_product_id,))
        connection.commit()
        connection.close()
        messagebox.showinfo("Deleted", "Product deleted successfully!")
        clear_form()
        search_data()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))

def export_all_data():
    try:
        connection = pymysql.connect(host="127.0.0.1", user="root", password="YourNewPassword", database="rohanhome")
        cursor = connection.cursor()
        cursor.execute("SELECT id, added_date, name, price, quantity FROM products")
        rows = cursor.fetchall()
        connection.close()

        if not rows:
            messagebox.showinfo("No Data", "No records to export.")
            return

        today = datetime.now().strftime("%Y-%m-%d")
        default_filename = f"product_backup_{today}.csv"
        file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                 filetypes=[("CSV files", "*.csv")],
                                                 initialfile=default_filename,
                                                 title="Save Backup As")
        if not file_path:
            return

        with open(file_path, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["ID", "Added Date", "Product Name", "Price", "Quantity", "Total Amount (₹)"])
            for row in rows:
                try:
                    total = float(row[3]) * float(row[4])
                except:
                    total = 0.0
                writer.writerow([row[0], row[1], row[2], row[3], row[4], f"{total:.2f}"])

        messagebox.showinfo("Success", f"Backup saved successfully at:\n{file_path}")

    except Exception as e:
        messagebox.showerror("Export Error", f"Failed to export data:\n{str(e)}")

def clear_form():
    global selected_product_id
    selected_product_id = None
    entry_pname.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_qty.delete(0, tk.END)
    entry_search.delete(0, tk.END)
    for row in result_table.get_children():
        result_table.delete(row)

def clear_inputs():
    global selected_product_id
    selected_product_id = None
    entry_pname.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_qty.delete(0, tk.END)

def exit_app():
    root.destroy()

# GUI Setup
root = tk.Tk()
root.title("Add Product - A and J ALEKA ENTERPRISES")
root.attributes('-fullscreen', True)
root.config(bg="white")
root.bind("<Escape>", lambda e: root.destroy())

heading_frame = tk.Frame(root, bg="#007777", pady=10)
heading_frame.pack(fill=tk.X)
heading_label = tk.Label(heading_frame, text="A and J Aleka Enterprises - Add Product", font=("Segoe UI", 18, "bold"), bg="#007777", fg="white")
heading_label.pack(anchor="center")

style = ttk.Style()
style.configure("TLabel", font=("Segoe UI", 11), background="#f4f6f7")
style.configure("TButton", font=("Segoe UI", 10), padding=5)
style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))

entry_frame = tk.Frame(root, bg="#f4f6f7")
entry_frame.pack(pady=20)

tk.Label(entry_frame, text="Product Name:", bg="#f4f6f7").grid(row=0, column=0, sticky="e", padx=5, pady=5)
entry_pname = tk.Entry(entry_frame, width=30)
entry_pname.grid(row=0, column=1, padx=5, pady=5)

tk.Label(entry_frame, text="Price:", bg="#f4f6f7").grid(row=0, column=2, sticky="e", padx=5, pady=5)
entry_price = tk.Entry(entry_frame, width=15)
entry_price.grid(row=0, column=3, padx=5, pady=5)

tk.Label(entry_frame, text="Quantity:", bg="#f4f6f7").grid(row=0, column=4, sticky="e", padx=5, pady=5)
entry_qty = tk.Entry(entry_frame, width=10)
entry_qty.grid(row=0, column=5, padx=5, pady=5)

btn_frame = tk.Frame(root, bg="#f4f6f7")
btn_frame.pack(pady=10)
ttk.Button(btn_frame, text="💾 Save", command=save_data).grid(row=0, column=0, padx=10)
ttk.Button(btn_frame, text="✏ Edit", command=edit_data).grid(row=0, column=1, padx=10)
ttk.Button(btn_frame, text="🗑 Delete", command=delete_data).grid(row=0, column=2, padx=10)
ttk.Button(btn_frame, text="🧹 Clear", command=clear_inputs).grid(row=0, column=3, padx=10)
ttk.Button(btn_frame, text="🚪 Exit", command=exit_app).grid(row=0, column=4, padx=10)
ttk.Button(btn_frame, text="📤 Export Backup", command=export_all_data).grid(row=0, column=5, padx=10)

search_frame = tk.Frame(root, bg="#f4f6f7")
search_frame.pack(pady=10)
tk.Label(search_frame, text="Search by Product Name:", bg="#f4f6f7").grid(row=0, column=0, padx=5)
entry_search = tk.Entry(search_frame, width=40)
entry_search.grid(row=0, column=1, padx=5)
ttk.Button(search_frame, text="Search", command=search_data).grid(row=0, column=2, padx=5)

table_frame = tk.Frame(root)
table_frame.pack(pady=10, fill=tk.BOTH, expand=True)

result_table = ttk.Treeview(table_frame, columns=("ID", "Date", "Name", "Price", "Qty", "Total"), show="headings")
result_table.heading("ID", text="ID")
result_table.heading("Date", text="Added Date")
result_table.heading("Name", text="Product Name")
result_table.heading("Price", text="Price (₹)")
result_table.heading("Qty", text="Quantity")
result_table.heading("Total", text="Total Amount (₹)")
result_table.pack(fill=tk.BOTH, expand=True)
result_table.bind("<<TreeviewSelect>>", on_result_select)

search_data()
create_footer(root)
root.mainloop()
