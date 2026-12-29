import os
import subprocess
import sys

import dependency_checker

if not dependency_checker.ensure_dependencies():
    raise SystemExit(1)

from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import json
from pathlib import Path

import sniffer
import theme
# Profile użytkowników zapisujemy poza katalogiem projektu.
PLIK_UZYTKOWNIKOW = Path.home() / ".pwi_launcher" / "users.json"


def wczytaj_uzytkownikow():
    if not PLIK_UZYTKOWNIKOW.exists():
        return []

    with PLIK_UZYTKOWNIKOW.open("r", encoding="utf-8") as plik:
        dane = json.load(plik)

    if not isinstance(dane, dict) or not isinstance(dane.get("users"), list):
        raise ValueError("Plik użytkowników ma nieprawidłowy format.")

    uzytkownicy = dane["users"]
    if any(not isinstance(nazwa, str) or not nazwa.strip() for nazwa in uzytkownicy):
        raise ValueError("Plik użytkowników zawiera nieprawidłową nazwę.")

    return [nazwa.strip() for nazwa in uzytkownicy]


def zapisz_uzytkownikow(uzytkownicy):
    PLIK_UZYTKOWNIKOW.parent.mkdir(parents=True, exist_ok=True)
    with PLIK_UZYTKOWNIKOW.open("w", encoding="utf-8") as plik:
        json.dump({"users": uzytkownicy}, plik, ensure_ascii=False, indent=2)


# Import listy gier
PLIK = Path(__file__).resolve().parent / "games.json"
with open(PLIK, "r", encoding="utf-8") as f:
    games = json.load(f)

# Funkcja odpalająca plik gry
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAMES_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "games"))


def open_game(game_name):
    if sniffer.is_running(game_name):
        messagebox.showinfo("Info", f"Gra '{game_name}' jest już uruchomiona.")
        return
    file_path = os.path.join(GAMES_DIR, game_name, "main.py")
    print("Uruchamiam:", file_path)

    if not os.path.exists(file_path):
        messagebox.showerror("Błąd", f"Nie znaleziono pliku:\n{file_path}")
        return
    subprocess.Popen([sys.executable, file_path], cwd=os.path.dirname(file_path))


# GUI
window = Tk()
window.title("PyGame Arcade Hub")

screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()

width = 960
height = 640
x = (screen_width - width) // 2
y = (screen_height - height) // 2

window.geometry(f"{width}x{height}+{x}+{y}")
window.minsize(820,560)
window.configure(bg=theme.BG_MAIN)
try:
    uzytkownicy = wczytaj_uzytkownikow()
except (OSError, json.JSONDecodeError, ValueError) as blad:
    messagebox.showerror(
        "Błąd użytkowników",
        f"Nie udało się odczytać użytkowników:\n{blad}",
        parent=window,
    )
    window.destroy()
    raise SystemExit(1)

def wyczysc_okno():
    for widget in window.winfo_children():
        widget.destroy()


def dodaj_uzytkownika(pole_nazwy):
    nazwa = pole_nazwy.get().strip()
    if not nazwa:
        messagebox.showerror(
            "Nieprawidłowa nazwa", "Nazwa użytkownika nie może być pusta.", parent=window
        )
        pole_nazwy.focus_set()
        return

    if any(zapisana.casefold() == nazwa.casefold() for zapisana in uzytkownicy):
        messagebox.showerror(
            "Użytkownik istnieje",
            "Użytkownik o tej nazwie jest już zapisany.",
            parent=window,
        )
        pole_nazwy.focus_set()
        return

    uzytkownicy.append(nazwa)
    try:
        zapisz_uzytkownikow(uzytkownicy)
    except OSError as blad:
        uzytkownicy.pop()
        messagebox.showerror(
            "Błąd zapisu", f"Nie udało się zapisać użytkownika:\n{blad}", parent=window
        )
        return
    uruchom_launcher(nazwa)


def pokaz_dodawanie_uzytkownika():
    wyczysc_okno()
    window.title("Nowy użytkownik")
    Label(window, text="Podaj nazwę nowego użytkownika:").pack(padx=16, pady=(24, 8))
    pole_nazwy = Entry(window, width=30)
    pole_nazwy.pack(padx=16, pady=8)
    pole_nazwy.focus_set()
    Button(
        window,
        text="Zapisz i wejdź",
        command=lambda: dodaj_uzytkownika(pole_nazwy),
    ).pack(pady=8)
    if uzytkownicy:
        Button(window, text="Wróć", command=pokaz_wybor_uzytkownika).pack(pady=4)
    pole_nazwy.bind("<Return>", lambda _event: dodaj_uzytkownika(pole_nazwy))


def pokaz_wybor_uzytkownika():
    wyczysc_okno()
    window.title("Wybór użytkownika")
    Label(window, text="Wybierz zapisanego użytkownika:").pack(
        padx=16, pady=(24, 8)
    )
    wybor = StringVar(value=uzytkownicy[0])
    ttk.Combobox(
        window, textvariable=wybor, values=uzytkownicy, state="readonly", width=28
    ).pack(padx=16, pady=8)
    Button(
        window,
        text="Wejdź",
        command=lambda: uruchom_launcher(wybor.get()),
    ).pack(pady=8)
    Button(
        window, text="Dodaj nowego", command=pokaz_dodawanie_uzytkownika
    ).pack(pady=4)


def uruchom_launcher(nazwa_uzytkownika):
    wyczysc_okno()
    window.title(f"Launcher - {nazwa_uzytkownika}")

    # Uruchom sniffer dopiero po wybraniu użytkownika.
    klucze = [gra["key"] for gra in games]
    sniffer.start(klucze, interwal=2.0)

    label = Label(window, text=f"Użytkownik: {nazwa_uzytkownika}")
    label.place(x=0, y=0)

    przyciski = []
    ty = 20
    for gra in games:
        nazwa = gra["name"]
        wykonywalny = gra["key"]
        button = Button(
            window,
            text=nazwa,
            width=25,
            command=lambda executable=wykonywalny: open_game(executable),
        )
        button.place(x=10, y=ty)
        domyslny_kolor = button.cget("bg")
        przyciski.append((button, nazwa, wykonywalny, domyslny_kolor))
        ty += 40

    def odswiez_statusy():
        for button, nazwa, klucz, domyslny_kolor in przyciski:
            if sniffer.is_running(klucz):
                nowy = f"{nazwa} - Uruchomione"
                kolor = "lightgreen"
            else:
                nowy = nazwa
                kolor = domyslny_kolor

            if button.cget("text") != nowy:
                button.config(text=nowy, bg=kolor)

        window.after(500, odswiez_statusy)

    window.after(500, odswiez_statusy)


if uzytkownicy:
    pokaz_wybor_uzytkownika()
else:
    pokaz_dodawanie_uzytkownika()

window.mainloop()