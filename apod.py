import requests
import tkinter as tk
from tkinter import scrolledtext, messagebox
from PIL import Image, ImageTk
from io import BytesIO

# === NASA APOD API ===
API_URL = "https://api.nasa.gov/planetary/apod"
API_KEY = "DEMO_KEY"  # Replace with your own API key from https://api.nasa.gov/

def fetch_apod(date=None):
    """Fetch Astronomy Picture of the Day (APOD) data from NASA API"""
    params = {"api_key": API_KEY}
    if date:
        params["date"] = date  # format: YYYY-MM-DD
    
    response = requests.get(API_URL, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API request failed: {response.status_code}")

def show_apod(date=None):
    """Display APOD image, title, and description in Tkinter window"""
    try:
        data = fetch_apod(date)
    except Exception as e:
        messagebox.showerror("Error", str(e))
        return

    title = data.get("title", "No Title")
    date = data.get("date", "No Date")
    explanation = data.get("explanation", "No Description")
    img_url = data.get("url")

    # Check if the APOD is an image (sometimes it's a video)
    if "youtube" in img_url or img_url.endswith(".mp4"):
        messagebox.showinfo("NASA APOD", f"Today's APOD is a video.\n\nTitle: {title}\nDate: {date}\nURL: {img_url}")
        return

    # --- Fetch and prepare image ---
    img_response = requests.get(img_url)
    img_data = img_response.content
    img = Image.open(BytesIO(img_data))
    img.thumbnail((700, 500))  # resize
    tk_img = ImageTk.PhotoImage(img)

    # --- Update GUI ---
    title_label.config(text=f"{title} ({date})")
    panel.config(image=tk_img)
    panel.image = tk_img  # keep a reference!
    text_box.config(state=tk.NORMAL)
    text_box.delete(1.0, tk.END)
    text_box.insert(tk.END, explanation)
    text_box.config(state=tk.DISABLED)

def on_fetch():
    """Handler for fetch button"""
    date = date_entry.get().strip()
    show_apod(date if date else None)

# --- Tkinter GUI ---
root = tk.Tk()
root.title("NASA Astronomy Picture of the Day")

# Date input
frame = tk.Frame(root)
frame.pack(pady=5)
tk.Label(frame, text="Enter Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=5)
date_entry = tk.Entry(frame, width=12)
date_entry.pack(side=tk.LEFT, padx=5)
fetch_button = tk.Button(frame, text="Fetch APOD", command=on_fetch)
fetch_button.pack(side=tk.LEFT)

# Title
title_label = tk.Label(root, text="Astronomy Picture of the Day", font=("Arial", 16, "bold"))
title_label.pack(pady=10)

# Image
panel = tk.Label(root)
panel.pack()

# Scrollable text box for description
text_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=10, font=("Arial", 12))
text_box.config(state=tk.DISABLED)
text_box.pack(pady=10)

# Show today’s APOD by default
show_apod()

root.mainloop()
