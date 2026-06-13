from tkinter import *
from datetime import datetime

def create_header(root, title_text):
    header_frame = Frame(root, bg="#007777", height=80)
    header_frame.pack(fill=X)

    # Centered title label with matching bg color
    title_label = Label(header_frame, text=title_text, font=("Arial", 20, "bold"), fg="white", bg="#007777")
    title_label.pack(expand=True, pady=20)  # expand centers the label horizontally

def create_footer(root):
    footer_frame = Frame(root, bg="#007777", height=30)
    footer_frame.pack(fill=X, side=BOTTOM)

    owner_name = "Proprietor: Adil"
    shop_address = "Sovaganj, Garalbari, Jalpaiguri, 735132"
    current_date = datetime.now().strftime("%d-%m-%Y")

    content = f"{owner_name}    |    {shop_address}    |    Date: {current_date}"

    footer_label = Label(footer_frame, text=content, font=("Arial", 10), bg="#007777", fg="white")
    footer_label.pack(pady=5)
