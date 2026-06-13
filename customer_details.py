import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pymysql
import os
import csv
import sys
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.ui_utils import create_header, create_footer

selected_sale_id = None
root = tk.Tk()
root.title("Sales Records - A and J ALEKA ENTERPRISES")
root.attributes('-fullscreen', True)
root.config(bg="white")

create_header(root, "Sales Records")

# 🔍 Search Frame
search_frame = tk.Frame(root, bg="white")
search_frame.pack(pady=10)

tk.Label(search_frame, text="Customer Name:", bg="white").grid(row=0, column=0, padx=5)
entry_cust = tk.Entry(search_frame, width=20)
entry_cust.grid(row=0, column=1, padx=5)

tk.Label(search_frame, text="Mobile:", bg="white").grid(row=0, column=2, padx=5)
entry_mobile = tk.Entry(search_frame, width=20)
entry_mobile.grid(row=0, column=3, padx=5)

tk.Label(search_frame, text="Product:", bg="white").grid(row=0, column=4, padx=5)
entry_product = tk.Entry(search_frame, width=20)
entry_product.grid(row=0, column=5, padx=5)

tk.Label(search_frame, text="SL:", bg="white").grid(row=1, column=0, padx=5)
entry_sl = tk.Entry(search_frame, width=20)
entry_sl.grid(row=1, column=1, padx=5)

tk.Label(search_frame, text="From Date (YYYY-MM-DD):", bg="white").grid(row=1, column=2, padx=5)
entry_from = tk.Entry(search_frame, width=20)
entry_from.grid(row=1, column=3, padx=5)

tk.Label(search_frame, text="To Date:", bg="white").grid(row=1, column=4, padx=5)
entry_to = tk.Entry(search_frame, width=20)
entry_to.grid(row=1, column=5, padx=5)

tk.Label(search_frame, text="Amount:", bg="white").grid(row=2, column=0, padx=5, pady=5)
entry_amount = tk.Entry(search_frame, width=20)
entry_amount.grid(row=2, column=1, padx=5, pady=5)

tk.Label(search_frame, text="Paid:", bg="white").grid(row=2, column=2, padx=5, pady=5)
entry_paid = tk.Entry(search_frame, width=20)
entry_paid.grid(row=2, column=3, padx=5, pady=5)

tk.Label(search_frame, text="Due:", bg="white").grid(row=2, column=4, padx=5, pady=5)
entry_due = tk.Entry(search_frame, width=20)
entry_due.grid(row=2, column=5, padx=5, pady=5)


def search_sales():
    for row in result_table.get_children():
        result_table.delete(row)

    conditions = []
    params = []

    if entry_cust.get():
        conditions.append("customer_name LIKE %s")
        params.append(f"%{entry_cust.get()}%")
    if entry_mobile.get():
        conditions.append("mobile LIKE %s")
        params.append(f"%{entry_mobile.get()}%")
    if entry_product.get():
        conditions.append("product_name LIKE %s")
        params.append(f"%{entry_product.get()}%")
    if entry_sl.get():
        conditions.append("id = %s")
        params.append(entry_sl.get())
    if entry_from.get() and entry_to.get():
        conditions.append("date BETWEEN %s AND %s")
        params.append(entry_from.get())
        params.append(entry_to.get())

    query = "SELECT * FROM saless"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    try:
        conn = pymysql.connect(host="localhost", user="root", password="YourNewPassword", database="Rohanhome")
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()

        total_amount = 0
        total_paid = 0
        total_due = 0

        for row in rows:
            result_table.insert("", tk.END, values=row)
            try:
                total_amount += float(row[6])
                total_paid += float(row[7])
                total_due += float(row[9])
            except:
                pass

        lbl_totals.config(
            text=f"Total Amount: ₹{total_amount:.2f}   Paid: ₹{total_paid:.2f}   Due: ₹{total_due:.2f}"
        )

        conn.close()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def clear_input_fields():
    entry_cust.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)
    entry_product.delete(0, tk.END)
    entry_sl.delete(0, tk.END)
    entry_from.delete(0, tk.END)
    entry_to.delete(0, tk.END)
    entry_amount.delete(0, tk.END)
    entry_paid.delete(0, tk.END)
    entry_due.delete(0, tk.END)


def generate_invoice():
    rows = result_table.get_children()
    if not rows:
        messagebox.showwarning("No Data", "No records to generate invoice.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    current_datetime = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    file_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile=f"Invoice_{timestamp}.pdf",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if not file_path:
        return

    total_amount = 0
    total_paid = 0
    total_due = 0

    doc = SimpleDocTemplate(file_path, pagesize=A4, leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    title = ParagraphStyle(name="Title", fontSize=18, leading=22, spaceAfter=10, alignment=1, textColor=colors.HexColor("#003366"))
    subtitle = ParagraphStyle(name="SubTitle", fontSize=12, leading=14, spaceAfter=6)

    content = []

    content.append(Paragraph("<b>A and J ALEKA ENTERPRISES</b>", title))
    content.append(Paragraph("<b>INVOICE</b>", title))
    content.append(Spacer(1, 8))

    content.append(Paragraph("Sovaganj, Garalbari, Jalpaiguri, 735132", normal))
    content.append(Paragraph("Phone: 8172047086 | Email: divrohan3@gmail.com", normal))
    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>TO:</b>", subtitle))
    sample_row = result_table.item(rows[0], "values")
    customer_name = sample_row[1]
    customer_mobile = sample_row[2]
    content.append(Paragraph(f"{customer_name}", normal))
    content.append(Paragraph(f"Mobile: {customer_mobile}", normal))
    content.append(Spacer(1, 10))

    data = [["SL", "Name", "Mobile", "Product", "Price", "Qty", "Amount", "Paid", "Payment", "Due", "Date"]]
    for row in rows:
        values = result_table.item(row, "values")
        data.append(list(values))
        try:
            total_amount += float(values[6])
            total_paid += float(values[7])
            total_due += float(values[9])
        except:
            pass

    table = Table(data, repeatRows=1, colWidths=[20, 55, 55, 50, 35, 30, 45, 45, 45, 45, 55])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#003366")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
    ]))
    content.append(table)
    content.append(Spacer(1, 12))

    summary_data = [
        ["Total Amount:", f"₹{total_amount:.2f}"],
        ["Total Paid:", f"₹{total_paid:.2f}"],
        ["Total Due:", f"₹{total_due:.2f}"],
    ]
    summary_table = Table(summary_data, colWidths=[100, 100], hAlign='RIGHT')
    summary_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#003366')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    content.append(summary_table)
    content.append(Spacer(1, 20))

    content.append(Paragraph("<b>PAYMENT METHOD:</b>", subtitle))
    content.append(Paragraph("A/c Name: A and J ALEKA ENTERPRISES", normal))
    content.append(Paragraph("Account No: 43219930291", normal))
    content.append(Paragraph("IFSC Code: SBINN0018133", normal))
    content.append(Spacer(1, 12))

    content.append(Paragraph("<b>TERMS AND CONDITIONS</b>", subtitle))
    content.append(Paragraph("Goods once sold will not be taken back or exchanged. Please check the items before leaving the store.", normal))
    content.append(Spacer(1, 24))
    content.append(Paragraph("", normal))
    content.append(Paragraph("     (Shop Seal Here)", styles['Italic']))
    content.append(Spacer(1, 20))

    footer_text = f"Proprietor: Adil | Sovaganj, Garalbari, Jalpaiguri, 735132 | {current_datetime}"
    footer = Paragraph(footer_text, ParagraphStyle('Footer', fontSize=8, alignment=1, textColor=colors.grey))
    content.append(footer)

    bordered_content = Table([[content]], colWidths=[doc.width])
    bordered_content.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.75, colors.grey),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))

    try:
        doc.build([bordered_content])
        messagebox.showinfo("Success", f"Invoice saved to:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate invoice:\n{e}")

import csv

def export_backup():
    rows = result_table.get_children()
    if not rows:
        messagebox.showwarning("No Data", "No records to export.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile=f"Sales_Backup_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.csv"
    )
    if not file_path:
        return

    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            # Write header
            writer.writerow(columns)
            # Write each row
            for row_id in rows:
                row = result_table.item(row_id)["values"]
                writer.writerow(row)
        messagebox.showinfo("Success", f"Backup exported to:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Export Failed", str(e))

def on_row_select(event):
    global selected_sale_id
    selected = result_table.focus()
    if not selected:
        return
    values = result_table.item(selected, "values")
    selected_sale_id = values[0]

    entry_cust.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)
    entry_product.delete(0, tk.END)
    entry_sl.delete(0, tk.END)
    entry_amount.delete(0, tk.END)
    entry_paid.delete(0, tk.END)
    entry_due.delete(0, tk.END)

    entry_cust.insert(0, values[1])
    entry_mobile.insert(0, values[2])
    entry_product.insert(0, values[3])
    entry_sl.insert(0, values[0])
    entry_amount.insert(0, values[6])
    entry_paid.insert(0, values[7])
    entry_due.insert(0, values[9])


def update_sale():
    global selected_sale_id
    if not selected_sale_id:
        messagebox.showwarning("No Selection", "Please select a record to update.")
        return

    try:
        amount = float(entry_amount.get())
        paid = float(entry_paid.get())
        due = amount - paid
        entry_due.delete(0, tk.END)
        entry_due.insert(0, f"{due:.2f}")

        conn = pymysql.connect(host="localhost", user="root", password="YourNewPassword", database="Rohanhome")
        cursor = conn.cursor()
        query = """
        UPDATE saless 
        SET customer_name=%s, mobile=%s, product_name=%s, total_amount=%s, payment=%s, due=%s 
        WHERE id=%s
        """
        cursor.execute(query, (
            entry_cust.get(),
            entry_mobile.get(),
            entry_product.get(),
            amount,
            paid,
            due,
            selected_sale_id
        ))
        conn.commit()
        conn.close()
        messagebox.showinfo("Updated", "Sale record updated successfully.")
        search_sales()
    except ValueError:
        messagebox.showerror("Invalid Input", "Amount and Paid must be numbers.")
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def delete_sale():
    global selected_sale_id
    if not selected_sale_id:
        messagebox.showwarning("No Selection", "Please select a record to delete.")
        return

    confirm = messagebox.askyesno("Delete", "Are you sure you want to delete this record?")
    if not confirm:
        return

    try:
        conn = pymysql.connect(host="localhost", user="root", password="YourNewPassword", database="Rohanhome")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM saless WHERE id = %s", (selected_sale_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "Sale record deleted successfully.")
        selected_sale_id = None
        search_sales()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


# 🔘 Buttons
btn_frame = tk.Frame(root, bg="white")
btn_frame.pack(pady=5)

ttk.Button(btn_frame, text="Search", command=search_sales).grid(row=0, column=0, padx=5)
ttk.Button(btn_frame, text="Clear", command=clear_input_fields).grid(row=0, column=1, padx=5)
ttk.Button(btn_frame, text="Generate Invoice", command=generate_invoice).grid(row=0, column=2, padx=5)
ttk.Button(btn_frame, text="Edit", command=update_sale).grid(row=0, column=3, padx=5)
ttk.Button(btn_frame, text="Delete", command=delete_sale).grid(row=0, column=4, padx=5)
ttk.Button(btn_frame, text="Exit", command=root.destroy).grid(row=0, column=5, padx=5)
ttk.Button(btn_frame, text="Export Backup", command=export_backup).grid(row=0, column=6, padx=5)

# 📋 Result Table
columns = ("ID", "Name", "Mobile", "Product", "Price", "Qty", "Amount", "Paid", "Payment_mode", "Due", "Date")
result_table = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    result_table.heading(col, text=col)
    result_table.column(col, width=90)

result_table.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
result_table.bind("<<TreeviewSelect>>", on_row_select)

# Totals
lbl_totals = tk.Label(root, text="Total Amount: ₹0.00   Paid: ₹0.00   Due: ₹0.00", bg="white", fg="black", font=("Arial", 12, "bold"))
lbl_totals.pack(pady=5)

create_footer(root)
root.mainloop()
