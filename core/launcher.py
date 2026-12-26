import os
import subprocess
import sys
from tkinter import *
from tkinter import messagebox

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAMES_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "games"))

def open_game(game_name):
    file_path = os.path.join(GAMES_DIR, game_name + ".py")
    print("Uruchamiam:", file_path)

    if not os.path.exists(file_path):
        messagebox.showerror("Błąd", f"Nie znaleziono pliku:\n{file_path}")
        return

    # Uruchom w osobnym procesie – nie blokuje okna Tkintera
    subprocess.Popen([sys.executable, file_path])

window = Tk()
button = Button(window, text="GTA6", command=lambda: open_game("gta6"))
button.pack()
window.geometry("420x420")
window.mainloop()
