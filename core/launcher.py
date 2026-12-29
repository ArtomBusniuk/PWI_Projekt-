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
ICONS_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"
ikony_cache = {}


def wczytaj_ikone(nazwa_pliku):
    if not nazwa_pliku:
        return None
    if nazwa_pliku not in ikony_cache:
        sciezka = ICONS_DIR / nazwa_pliku
        if sciezka.exists():
            ikony_cache[nazwa_pliku] = PhotoImage(file=str(sciezka))
        else:
            ikony_cache[nazwa_pliku] = None
    return ikony_cache[nazwa_pliku]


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

width = 1020
height = 700
x = (screen_width - width) // 2
y = (screen_height - height) // 2

window.geometry(f"{width}x{height}+{x}+{y}")
window.minsize(880, 620)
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

odswiezanie_id = None
sniffer_uruchomiony = False


def wyczysc_okno():
    global odswiezanie_id
    if odswiezanie_id is not None:
        window.after_cancel(odswiezanie_id)
        odswiezanie_id = None
    window.unbind_all("<MouseWheel>")
    window.unbind_all("<Button-4>")
    window.unbind_all("<Button-5>")
    for widget in window.winfo_children():
        widget.destroy()

def stworz_przycisk(parent, tekst, komenda,bg=theme.ACCENT, hover_bg=theme.ACCENT_HOVER, fg=theme.TEXT_PRIMARY):
    btn = Label(parent,text=tekst,bg=bg,fg=fg,font=theme.FONT_BUTTON,padx=20, pady=10, cursor="hand2")
    btn.bind("<Button-1>", lambda _e: komenda())
    btn.bind("<Enter>", lambda _e: btn.config(bg=hover_bg) )
    btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
    return btn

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
    window.title("PyGame Arcade Hub - Nowy profil")

    karta = Frame(
        window,
        bg=theme.BG_SURFACE,
        highlightbackground=theme.BORDER,
        highlightthickness=1,
        padx=40,
        pady=36,
    )
    karta.place(relx=0.5, rely=0.5, anchor="center")

    Label(
        karta,
        text="PyGame Arcade Hub",
        bg=theme.BG_SURFACE,
        fg=theme.TEXT_PRIMARY,
        font=theme.FONT_TITLE,
    ).pack(pady=(0, 6))

    Label(
        karta,
        text="Utwórz nowy profil gracza",
        bg=theme.BG_SURFACE,
        fg=theme.TEXT_MUTED,
        font=theme.FONT_BODY,
    ).pack(pady=(0, 18))

    pole_nazwy = Entry(
        karta,
        width=28,
        bg=theme.BG_CARD,
        fg=theme.TEXT_PRIMARY,
        insertbackground=theme.TEXT_PRIMARY,
        relief="flat",
        font=theme.FONT_BODY,
        highlightbackground=theme.BORDER,
        highlightcolor=theme.ACCENT,
        highlightthickness=1,
    )
    pole_nazwy.pack(ipady=8, pady=(0, 18))
    pole_nazwy.focus_set()
    pole_nazwy.bind("<Return>", lambda _event: dodaj_uzytkownika(pole_nazwy))

    stworz_przycisk(
        karta,
        "Zapisz i wejdź",
        lambda: dodaj_uzytkownika(pole_nazwy),
    ).pack(fill="x", pady=(0, 10))

    if uzytkownicy:
        stworz_przycisk(
            karta,
            "Wróć do listy profili",
            pokaz_wybor_uzytkownika,
            bg=theme.BG_CARD,
            hover_bg=theme.BG_CARD_HOVER,
            fg=theme.TEXT_MUTED,
        ).pack(fill="x")


def pokaz_wybor_uzytkownika():
    wyczysc_okno()
    window.title("PyGame Arcade Hub - Wybór profilu")

    karta = Frame(
        window,
        bg=theme.BG_SURFACE,
        highlightbackground=theme.BORDER,
        highlightthickness=1,
        padx=40,
        pady=36,
    )
    karta.place(relx=0.5, rely=0.5, anchor="center")

    Label(
        karta,
        text="PyGame Arcade Hub",
        bg=theme.BG_SURFACE,
        fg=theme.TEXT_PRIMARY,
        font=theme.FONT_TITLE,
    ).pack(pady=(0, 6))

    Label(
        karta,
        text="Wybierz profil gracza",
        bg=theme.BG_SURFACE,
        fg=theme.TEXT_MUTED,
        font=theme.FONT_BODY,
    ).pack(pady=(0, 18))

    wybor = StringVar(value=uzytkownicy[0])
    ttk.Combobox(
        karta, textvariable=wybor, values=uzytkownicy, state="readonly", width=28
    ).pack(pady=(0, 18))

    stworz_przycisk(
        karta,
        "Wejdź do Huba",
        lambda: uruchom_launcher(wybor.get()),
    ).pack(fill="x", pady=(0, 10))

    stworz_przycisk(
        karta,
        "+ Dodaj nowy profil",
        pokaz_dodawanie_uzytkownika,
        bg=theme.BG_CARD,
        hover_bg=theme.BG_CARD_HOVER,
        fg=theme.TEXT_MUTED,
    ).pack(fill="x")


def uruchom_launcher(nazwa_uzytkownika):
    global sniffer_uruchomiony, odswiezanie_id
    wyczysc_okno()
    window.title(f"PyGame Arcade Hub - {nazwa_uzytkownika}")

    if not sniffer_uruchomiony:
        klucze = [gra["key"] for gra in games]
        sniffer.start(klucze, interwal=2.0)
        sniffer_uruchomiony = True

    pasek = Frame(window, bg=theme.BG_SURFACE, padx=24, pady=14)
    pasek.pack(fill="x")
    Frame(window, bg=theme.BORDER, height=1).pack(fill="x")

    Label(
        pasek,
        text="PyGame Arcade Hub",
        bg=theme.BG_SURFACE,
        fg=theme.TEXT_PRIMARY,
        font=theme.FONT_TITLE,
    ).pack(side="left")

    prawa_strona = Frame(pasek, bg=theme.BG_SURFACE)
    prawa_strona.pack(side="right")

    Label(
        prawa_strona,
        text=f"Gracz: {nazwa_uzytkownika}",
        bg=theme.BG_CARD,
        fg=theme.TEXT_PRIMARY,
        font=theme.FONT_BODY,
        padx=14,
        pady=8,
    ).pack(side="left", padx=(0, 10))

    stworz_przycisk(
        prawa_strona,
        "Zmień użytkownika",
        pokaz_wybor_uzytkownika,
        bg=theme.BG_CARD,
        hover_bg=theme.BG_CARD_HOVER,
        fg=theme.TEXT_MUTED,
    ).pack(side="left")

    kontener_scroll = Frame(window, bg=theme.BG_MAIN)
    kontener_scroll.pack(fill="both", expand=True)

    canvas = Canvas(kontener_scroll, bg=theme.BG_MAIN, highlightthickness=0)
    scrollbar = ttk.Scrollbar(kontener_scroll, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    tresc = Frame(canvas, bg=theme.BG_MAIN, padx=28, pady=18)
    okno_canvas = canvas.create_window((0, 0), window=tresc, anchor="nw")

    def aktualizuj_scroll(_e=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def dopasuj_szerokosc(event):
        canvas.itemconfig(okno_canvas, width=event.width)

    tresc.bind("<Configure>", aktualizuj_scroll)
    canvas.bind("<Configure>", dopasuj_szerokosc)

    def przewin(event):
        if sys.platform == "darwin":
            krok = -int(event.delta)
        else:
            krok = -int(event.delta / 120)
        if krok != 0:
            canvas.yview_scroll(krok, "units")

    window.bind_all("<MouseWheel>", przewin)
    window.bind_all("<Button-4>", lambda _e: canvas.yview_scroll(-1, "units"))
    window.bind_all("<Button-5>", lambda _e: canvas.yview_scroll(1, "units"))

    naglowek = Frame(tresc, bg=theme.BG_MAIN)
    naglowek.pack(fill="x", pady=(0, 12))

    Label(
        naglowek,
        text="Biblioteka gier",
        bg=theme.BG_MAIN,
        fg=theme.TEXT_PRIMARY,
        font=theme.FONT_SUBTITLE,
    ).pack(side="left")

    Label(
        naglowek,
        text=f"({len(games)} gier)",
        bg=theme.BG_MAIN,
        fg=theme.TEXT_MUTED,
        font=theme.FONT_SMALL,
    ).pack(side="left", padx=(8, 0))

    siatka = Frame(tresc, bg=theme.BG_MAIN)
    siatka.pack(fill="both", expand=True)

    kolumny = 3
    for col in range(kolumny):
        siatka.columnconfigure(col, weight=1, uniform="gry")

    przyciski = []
    for idx, gra in enumerate(games):
        nazwa = gra["name"]
        wykonywalny = gra["key"]
        opis = gra.get("description", "")
        akcent = gra.get("accent", theme.ACCENT)
        ikona = wczytaj_ikone(gra.get("icon"))

        wiersz = idx // kolumny
        kolumna = idx % kolumny

        karta = Frame(
            siatka,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
        )
        karta.grid(row=wiersz, column=kolumna, padx=10, pady=8, sticky="nsew")

        Frame(karta, bg=akcent, height=4).pack(fill="x")

        wnetrze = Frame(karta, bg=theme.BG_CARD, padx=16, pady=12)
        wnetrze.pack(fill="both", expand=True)

        if ikona is not None:
            etykieta_ikony = Label(wnetrze, image=ikona, bg=theme.BG_CARD, cursor="hand2")
            etykieta_ikony.pack(pady=(0, 8))
            etykieta_ikony.bind("<Button-1>", lambda _e, ex=wykonywalny: open_game(ex))

        Label(
            wnetrze,
            text=nazwa,
            bg=theme.BG_CARD,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_SUBTITLE,
        ).pack(pady=(0, 4))

        Label(
            wnetrze,
            text=opis,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            font=theme.FONT_SMALL,
            wraplength=240,
            justify="center",
        ).pack(pady=(0, 10))

        przycisk_graj = Label(
            wnetrze,
            text="▶  Graj",
            bg=akcent,
            fg=theme.TEXT_PRIMARY,
            font=theme.FONT_BUTTON,
            padx=16,
            pady=8,
            cursor="hand2",
        )
        przycisk_graj.pack(side="bottom", fill="x")
        przycisk_graj.bind("<Button-1>", lambda _e, ex=wykonywalny: open_game(ex))

        karta.bind("<Enter>", lambda _e, k=karta, c=akcent: k.config(highlightbackground=c))
        karta.bind("<Leave>", lambda _e, k=karta: k.config(highlightbackground=theme.BORDER))

        przyciski.append((przycisk_graj, wykonywalny, akcent))

    def odswiez_statusy():
        global odswiezanie_id
        for przycisk, klucz, akcent in przyciski:
            if sniffer.is_running(klucz):
                nowy_tekst = "●  Uruchomione"
                nowy_kolor = theme.SUCCESS
            else:
                nowy_tekst = "▶  Graj"
                nowy_kolor = akcent

            if przycisk.cget("text") != nowy_tekst:
                przycisk.config(text=nowy_tekst, bg=nowy_kolor)

        odswiezanie_id = window.after(500, odswiez_statusy)

    odswiezanie_id = window.after(500, odswiez_statusy)


if uzytkownicy:
    pokaz_wybor_uzytkownika()
else:
    pokaz_dodawanie_uzytkownika()

window.mainloop()