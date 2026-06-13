


import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import pymysql
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta

class SalesDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Sales Dashboard")
        self.root.geometry("1100x800")  # Overridden by fullscreen

        self.dark_mode = False
        self.view_mode = 'monthly'  # 'monthly' or 'yearly'

        # Database connection (update with your credentials)
        try:
            self.conn = pymysql.connect(
                host="localhost",
                user="root",
                password="YourNewPassword",
                database="Rohanhome"
            )
        except pymysql.MySQLError as e:
            messagebox.showerror("Database Connection Error", f"Failed to connect to database:\n{e}")
            self.root.destroy()
            return

        # Filters frame
        filter_frame = ttk.Frame(self.root)
        filter_frame.pack(fill='x', padx=10, pady=5)

        # Filter labels and widgets in pairs for easier loop
        labels = ["From Date:", "To Date:", "Product:", "Customer:", "Payment Mode:"]
        self.from_date = DateEntry(filter_frame, width=20)
        self.to_date = DateEntry(filter_frame, width=20)
        self.product_cb = ttk.Combobox(filter_frame, width=20)
        self.customer_cb = ttk.Combobox(filter_frame, width=20)
        self.payment_cb = ttk.Combobox(filter_frame, width=20)
        widgets = [self.from_date, self.to_date, self.product_cb, self.customer_cb, self.payment_cb]

        # Place label-widget pairs with better padding and sticky alignment
        for i, label_text in enumerate(labels):
            ttk.Label(filter_frame, text=label_text).grid(row=0, column=i*2, sticky='w', padx=10, pady=5)
            widgets[i].grid(row=0, column=i*2 + 1, sticky='w', padx=10, pady=5)

        # Apply button
        self.apply_btn = ttk.Button(filter_frame, text="Apply Filters", command=self.update_dashboard)
        self.apply_btn.grid(row=0, column=10, padx=10, pady=5)

        # Exit button with confirmation
        self.exit_btn = ttk.Button(filter_frame, text="Exit", command=self.confirm_exit)
        self.exit_btn.grid(row=0, column=11, padx=10, pady=5)

        # View mode toggle buttons
        toggle_frame = ttk.Frame(self.root)
        toggle_frame.pack(fill='x', padx=10, pady=5)

        self.monthly_btn = ttk.Button(toggle_frame, text="Monthly View", command=self.set_monthly)
        self.monthly_btn.pack(side='left', padx=5)
        self.yearly_btn = ttk.Button(toggle_frame, text="Yearly View", command=self.set_yearly)
        self.yearly_btn.pack(side='left', padx=5)

        # Dark/Light mode toggle button
        self.theme_btn = ttk.Button(toggle_frame, text="Toggle Dark/Light Mode", command=self.toggle_theme)
        self.theme_btn.pack(side='right', padx=5)

        # Summary labels
        summary_frame = ttk.Frame(self.root)
        summary_frame.pack(fill='x', padx=10, pady=5)

        self.total_lbl = ttk.Label(summary_frame, text="Total Sales: 0")
        self.total_lbl.pack(side='left', padx=10)

        self.paid_lbl = ttk.Label(summary_frame, text="Total Paid: 0")
        self.paid_lbl.pack(side='left', padx=10)

        self.due_lbl = ttk.Label(summary_frame, text="Total Due: 0")
        self.due_lbl.pack(side='left', padx=10)

        # Chart frame
        self.chart_frame = ttk.Frame(self.root)
        self.chart_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Detailed report frame with Treeview
        report_frame = ttk.Frame(self.root)
        report_frame.pack(fill='both', expand=True, padx=10, pady=10)

        ttk.Label(report_frame, text="Detailed Report:").pack(anchor='w')

        columns = ("period", "total_sales", "total_paid", "total_due")
        self.report_tree = ttk.Treeview(report_frame, columns=columns, show='headings', height=8)
        self.report_tree.heading("period", text="Period")
        self.report_tree.heading("total_sales", text="Total Sales")
        self.report_tree.heading("total_paid", text="Total Paid")
        self.report_tree.heading("total_due", text="Total Due")

        for col in columns:
            self.report_tree.column(col, anchor='center', width=180)
        self.report_tree.pack(fill='both', expand=True)

        # Initialize dates (last 30 days)
        self.from_date.set_date(datetime.now() - timedelta(days=30))
        self.to_date.set_date(datetime.now())

        # Load filter options from DB
        self.load_filter_options()

        # Initial load
        self.update_dashboard()

    def load_filter_options(self):
        try:
            cursor = self.conn.cursor()

            cursor.execute("SELECT DISTINCT product_name FROM saless ORDER BY product_name")
            products = [row[0] for row in cursor.fetchall()]
            self.product_cb['values'] = ['All'] + products if products else ['All']
            self.product_cb.current(0)

            cursor.execute("SELECT DISTINCT customer_name FROM saless ORDER BY customer_name")
            customers = [row[0] for row in cursor.fetchall()]
            self.customer_cb['values'] = ['All'] + customers if customers else ['All']
            self.customer_cb.current(0)

            cursor.execute("SELECT DISTINCT payment_mode FROM saless ORDER BY payment_mode")
            payments = [row[0] for row in cursor.fetchall()]
            self.payment_cb['values'] = ['All'] + payments if payments else ['All']
            self.payment_cb.current(0)
        except pymysql.MySQLError as e:
            messagebox.showerror("Database Error", f"Failed to load filter options:\n{e}")
        finally:
            cursor.close()

    def set_monthly(self):
        self.view_mode = 'monthly'
        self.update_dashboard()

    def set_yearly(self):
        self.view_mode = 'yearly'
        self.update_dashboard()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        style = ttk.Style()
        if self.dark_mode:
            bg = "#2e2e2e"
            fg = "white"
            style.theme_use('clam')
            style.configure('.', background=bg, foreground=fg)
            style.configure('TButton', background=bg, foreground=fg)
            style.configure('TLabel', background=bg, foreground=fg)
            self.root.configure(bg=bg)
        else:
            style.theme_use('default')
            self.root.configure(bg='white')

    def update_dashboard(self):
        filters = []
        params = []

        from_date = self.from_date.get_date()
        to_date = self.to_date.get_date()
        filters.append("date BETWEEN %s AND %s")
        params.extend([from_date, to_date])

        if self.product_cb.get() != 'All':
            filters.append("product_name=%s")
            params.append(self.product_cb.get())

        if self.customer_cb.get() != 'All':
            filters.append("customer_name=%s")
            params.append(self.customer_cb.get())

        if self.payment_cb.get() != 'All':
            filters.append("payment_mode=%s")
            params.append(self.payment_cb.get())

        where_clause = " AND ".join(filters)

        try:
            cursor = self.conn.cursor()

            if self.view_mode == 'monthly':
                group_format = "%%Y-%%m"
            else:
                group_format = "%%Y"

            product_query = f"""
                SELECT product_name, SUM(total_amount)
                FROM saless
                WHERE {where_clause}
                GROUP BY product_name
                ORDER BY SUM(total_amount) DESC
            """
            cursor.execute(product_query, params)
            product_data = cursor.fetchall()

            period_query = f"""
                SELECT DATE_FORMAT(date, '{group_format}') as period,
                       SUM(total_amount), SUM(payment), SUM(due)
                FROM saless
                WHERE {where_clause}
                GROUP BY period
                ORDER BY period
            """
            cursor.execute(period_query, params)
            period_data = cursor.fetchall()

            customer_query = f"""
                SELECT customer_name, SUM(total_amount)
                FROM saless
                WHERE {where_clause}
                GROUP BY customer_name
                ORDER BY SUM(total_amount) DESC
                LIMIT 10
            """
            cursor.execute(customer_query, params)
            customer_data = cursor.fetchall()

            # Update summary labels
            total_sales = sum(row[1] for row in period_data) if period_data else 0
            total_paid = sum(row[2] for row in period_data) if period_data else 0
            total_due = sum(row[3] for row in period_data) if period_data else 0

            self.total_lbl.config(text=f"Total Sales: {total_sales:.2f}")
            self.paid_lbl.config(text=f"Total Paid: {total_paid:.2f}")
            self.due_lbl.config(text=f"Total Due: {total_due:.2f}")

            # Clear previous charts
            for widget in self.chart_frame.winfo_children():
                widget.destroy()

            fig, axs = plt.subplots(2, 2, figsize=(14, 10))
            fig.tight_layout(pad=4)
            fig.subplots_adjust(bottom=0.2)  # Extra bottom padding for rotated labels

            periods = [row[0] for row in period_data]
            totals = [row[1] for row in period_data]
            axs[0,0].bar(periods, totals, color='dodgerblue')
            axs[0,0].set_title(f"Total Sales by {self.view_mode.capitalize()}")
            axs[0,0].tick_params(axis='x', rotation=45)

            if product_data:
                products = [row[0] for row in product_data]
                product_totals = [row[1] for row in product_data]
                axs[0,1].pie(product_totals, labels=products, autopct='%1.1f%%', startangle=140)
                axs[0,1].set_title("Sales Distribution by Product")
            else:
                axs[0,1].text(0.5, 0.5, "No product data", ha='center', va='center')

            paid = [row[2] for row in period_data]
            due = [row[3] for row in period_data]
            axs[1,0].plot(periods, paid, label='Paid', marker='o', color='green')
            axs[1,0].plot(periods, due, label='Due', marker='x', color='red')
            axs[1,0].set_title(f"Paid vs Due by {self.view_mode.capitalize()}")
            axs[1,0].legend()
            axs[1,0].tick_params(axis='x', rotation=45)

            if customer_data:
                customers = [row[0] for row in customer_data]
                cust_totals = [row[1] for row in customer_data]
                axs[1,1].bar(customers, cust_totals, color='orange')
                axs[1,1].set_title("Top 10 Customers by Sales")
                axs[1,1].tick_params(axis='x', rotation=45)
            else:
                axs[1,1].text(0.5, 0.5, "No customer data", ha='center', va='center')

            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)

            # Update detailed report Treeview
            for i in self.report_tree.get_children():
                self.report_tree.delete(i)

            for row in period_data:
                period_label = row[0]
                self.report_tree.insert('', 'end', values=(period_label, f"{row[1]:.2f}", f"{row[2]:.2f}", f"{row[3]:.2f}"))
        except pymysql.MySQLError as e:
            messagebox.showerror("Database Error", f"Failed to update dashboard:\n{e}")
        finally:
            cursor.close()

    def confirm_exit(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    root.attributes('-fullscreen', True)  # Start fullscreen
    app = SalesDashboard(root)
    root.mainloop()

