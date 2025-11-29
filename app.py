import requests
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk, ImageEnhance
import datetime
import io
import geocoder
import threading
import pyttsx3
import json
import os

# ----------------------------
# Search History
# ----------------------------
search_history = []

# ----------------------------
# Weather App Configuration
# ----------------------------
API_KEY = "ce03bba18b5419d6cad655d576e85fcc"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
ICON_URL = "https://openweathermap.org/img/wn/{}@2x.png"
search_history_file = "search_history.json"

# ----------------------------
# Voice Engine Setup
# ----------------------------
engine = pyttsx3.init()
def speak(text):
    engine.say(text)
    engine.runAndWait()

# ----------------------------
# Current Location
# ----------------------------
def get_current_location():
    g = geocoder.ip('me')
    return g.city

# ----------------------------
# Load / Save Search History
# ----------------------------
def load_search_history():
    global search_history
    if os.path.exists(search_history_file):
        with open(search_history_file, "r") as f:
            search_history = json.load(f)

def save_search_history():
    with open(search_history_file, "w") as f:
        json.dump(search_history, f)

# ----------------------------
# Fetch Weather
# ----------------------------
def get_weather(city=None):
    loading_label.config(text="Loading...")
    def task():
        nonlocal city
        if not city:
            city = city_input.get()
        if not city:
            messagebox.showerror("Error", "Please enter a city name.")
            loading_label.config(text="")
            return

        url = f"{BASE_URL}?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url).json()

        if response.get("cod") != 200:
            messagebox.showerror("Error", response.get("message", "City not found"))
            loading_label.config(text="")
            return

        # Save history
        if city not in search_history:
            search_history.append(city)
            save_search_history()

        weather = response['weather'][0]['main']
        desc = response['weather'][0]['description']
        temp = round(response['main']['temp'])
        feels_like = round(response['main']['feels_like'])
        humidity = response['main']['humidity']
        wind = response['wind']['speed']
        country = response['sys']['country']
        icon_code = response['weather'][0]['icon']

        # Weather Icon
        icon_url = ICON_URL.format(icon_code)
        icon_img = Image.open(io.BytesIO(requests.get(icon_url).content)).resize((120, 120))
        icon_img = ImageEnhance.Brightness(icon_img).enhance(1.2)
        icon_photo = ImageTk.PhotoImage(icon_img)
        icon_label.config(image=icon_photo)
        icon_label.image = icon_photo

        # Result Text
        result_label.config(
            text=f"City: {city}, {country}\nWeather: {weather} ({desc})\nTemperature: {temp}°C (Feels like {feels_like}°C)\nHumidity: {humidity}%\nWind Speed: {wind} m/s"
        )

        # Animated / Dynamic Background
        bg_folder = f"backgrounds/{weather.lower()}"
        try:
            images = [
                ImageTk.PhotoImage(Image.open(os.path.join(bg_folder, f)).resize((480, 720)))
                for f in os.listdir(bg_folder)
            ]
            def animate_bg(i=0):
                if images:
                    bg_label.config(image=images[i])
                    bg_label.image = images[i]
                    root.after(400, animate_bg, (i+1) % len(images))
            animate_bg()
        except:
            pass

        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        time_label.config(text=f"Last updated: {now}")

        get_forecast(city)
        speak(f"The weather in {city} is {desc} with temperature {temp} degrees Celsius")
        loading_label.config(text="")

    threading.Thread(target=task).start()

# ----------------------------
# Fetch 5-Day Forecast
# ----------------------------
def get_forecast(city):
    url = f"{FORECAST_URL}?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url).json()

    forecast_text = "5-Day Forecast:\n"
    for i in range(0, 40, 8):
        item = response['list'][i]
        date = item['dt_txt'].split(" ")[0]
        temp = round(item['main']['temp'])
        desc = item['weather'][0]['description']
        forecast_text += f"{date} → {temp}°C, {desc}\n"

    forecast_label.config(text=forecast_text)

# ----------------------------
# Toggle Dark Mode
# ----------------------------
dark_mode = False
def toggle_dark_mode():
    global dark_mode
    dark_mode = not dark_mode
    bg = "#212121" if dark_mode else "#FFFFFF"
    fg = "white" if dark_mode else "black"
    container.config(bg=bg)
    root.config(bg="#121212" if dark_mode else "#90CAF9")
    for widget in container.winfo_children():
        widget.config(bg=bg, fg=fg)

# ----------------------------
# UI Setup
# ----------------------------
root = tk.Tk()
root.title("weather applications")
root.geometry("480x720")
root.config(bg="#90CAF9")

# Background label for images
bg_label = tk.Label(root)
bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# Container
container = tk.Frame(root, bg="#FFFFFF", bd=4, relief="ridge")
container.pack(pady=15, padx=15, fill="both", expand=True)

# Title
title_label = tk.Label(container, text="🌦 Ultimate Weather App", font=("Arial", 24, "bold"), bg="#FFFFFF", fg="#0D47A1")
title_label.pack(pady=15)

# City Input
city_input = tk.Entry(container, font=("Arial", 16), width=24, bd=3, relief="solid")
city_input.pack(pady=10)

# Buttons
button_frame = tk.Frame(container, bg="#FFFFFF")
button_frame.pack(pady=10)
search_button = tk.Button(button_frame, text="Search", font=("Arial", 14, "bold"), bg="#1976D2", fg="white", relief="raised", bd=3, command=lambda: get_weather())
search_button.grid(row=0, column=0, padx=5)
location_button = tk.Button(button_frame, text="My Location", font=("Arial", 14, "bold"), bg="#00796B", fg="white", relief="raised", bd=3, command=lambda: get_weather(get_current_location()))
location_button.grid(row=0, column=1, padx=5)
dark_mode_button = tk.Button(button_frame, text="Toggle Dark Mode", font=("Arial", 14, "bold"), bg="#424242", fg="white", relief="raised", bd=3, command=toggle_dark_mode)
dark_mode_button.grid(row=0, column=2, padx=5)
voice_button = tk.Button(button_frame, text="Voice Search", font=("Arial", 14, "bold"), bg="#FF5722", fg="white", relief="raised", bd=3, command=lambda: speak(city_input.get()))
voice_button.grid(row=1, column=1, pady=5)

# Loading Label
loading_label = tk.Label(container, text="", font=("Arial", 12, "italic"), bg="#FFFFFF", fg="#0D47A1")
loading_label.pack()

# Weather Icon
icon_label = tk.Label(container, bg="#FFFFFF")
icon_label.pack(pady=10)

# Result Label
result_label = tk.Label(container, text="", font=("Arial", 15, "bold"), bg="#FFFFFF", fg="#0D47A1", justify="left")
result_label.pack(pady=10)

# Forecast Label
forecast_label = tk.Label(container, text="", font=("Arial", 13), bg="#FFFFFF", fg="#0D47A1", justify="left")
forecast_label.pack(pady=10)

# Last Update Time
time_label = tk.Label(container, text="", font=("Arial", 11, "italic"), bg="#FFFFFF", fg="#0D47A1")
time_label.pack(pady=5)

# Footer
footer = tk.Label(root, text="Made By padasht", font=("Arial", 10, "italic"), bg="#871A19", fg="#0D47A1")
footer.pack(side="bottom", pady=10)

# Load previous search history
load_search_history()

# Run the App
root.mainloop()
