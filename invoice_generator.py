import os
from tkinter import messagebox
import mysql.connector
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime

import sys
import sys
import os



sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))

from db_config import get_connection

def generate_invoice(filtered_sales, customer_name=None):
    if not filtered_sales:
        messagebox.showwarning("No Data", "No sales data to generate invoice.")
        return

    try:
        filename = f"Invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join("invoices", filename)
        os.makedirs("invoices", exist_ok=True)

        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4

        # Store logo
        logo_path = os.path.join("assets", "logo.png")
        if os.path.exists(logo_path):
            c.drawImage(logo_path, 40, height - 100, width=80, preserveAspectRatio=True)

        # Store Header
        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(width / 2, height - 50, "A and J ALEKA ENTERPRISES")
        c.setFont("Helvetica", 10)
        c.drawCentredString(width / 2, height - 65, "Sovaganj, Garalbari, Jalpaiguri, 735132")

        # Invoice Details
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, height - 120, f"Invoice Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        if customer_name:
            c.drawString(40, height - 140, f"Customer: {customer_name}")

        # Table Headers
        headers = ["Sl", "Product", "Price", "Qty", "Amount", "Paid", "Due", "Date"]
        x_positions = [40, 100, 230, 280, 330, 400, 460, 520]
        y = height - 160
        c.setFont("Helvetica-Bold", 10)
        for i, header in enumerate(headers):
            c.drawString(x_positions[i], y, header)

        # Table Data
        c.setFont("Helvetica", 10)
        total_amount = total_paid = total_due = 0
        y -= 20
        for idx, row in enumerate(filtered_sales, 1):
            product, price, qty, amount, paid, due, sale_date = row
            row_data = [str(idx), product, f"{price:.2f}", str(qty), f"{amount:.2f}", f"{paid:.2f}", f"{due:.2f}", sale_date.strftime("%Y-%m-%d")]
            for i, data in enumerate(row_data):
                c.drawString(x_positions[i], y, data)
            total_amount += amount
            total_paid += paid
            total_due += due
            y -= 18
            if y < 80:
                c.showPage()
                y = height - 80

        # Totals
        c.setFont("Helvetica-Bold", 10)
        y -= 10
        c.line(40, y, 560, y)
        y -= 20
        c.drawString(40, y, f"Total Amount: {total_amount:.2f}")
        c.drawString(200, y, f"Total Paid: {total_paid:.2f}")
        c.drawString(360, y, f"Total Due: {total_due:.2f}")

        # Footer
        y -= 50
        c.setFont("Helvetica", 9)
        c.drawString(40, y, "Thank you for your purchase!")

        # Seal Area
        y -= 40
        c.drawString(400, y, "Shop Owner Seal:")
        c.line(490, y - 5, 560, y - 5)

        c.save()

        messagebox.showinfo("Success", f"Invoice saved as {filename}")
        os.startfile(filepath)  # Opens the PDF (Windows only)

    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate invoice:\n{e}")
        