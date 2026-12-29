import importlib
import queue
import subprocess
import sys
import threading


STANDARD_MODULES = (
    "tkinter",
    "tkinter.messagebox",
    "tkinter.ttk",
    "pathlib",
    "json",
    "os",
    "subprocess",
    "sys",
    "threading",
    "time",
    "random",
)

PIP_MODULES = {
    "psutil": "psutil",
    "pygame": "pygame-ce",
}


def _show_native_error(message):
    try:
        import ctypes

        ctypes.windll.user32.MessageBoxW(
            None, message, "Brakujące moduły", 0x10
        )
    except (AttributeError, OSError):
        print(message)


def _is_importable(module_name):
    try:
        importlib.import_module(module_name)
    except (ImportError, OSError):
        return False
    return True


def _show_error(message):
    try:
        import tkinter as tk
    except ImportError:
        _show_native_error(message)
        return

    try:
        from tkinter import messagebox

        root = tk.Tk()
    except (ImportError, tk.TclError):
        _show_native_error(message)
        return

    root.withdraw()
    messagebox.showerror("Brakujące moduły", message, parent=root)
    root.destroy()


def _install_missing_modules(modules):
    try:
        import tkinter as tk
    except ImportError:
        _show_native_error(
            "Nie można wyświetlić postępu instalacji, ponieważ Tkinter nie jest "
            "dostępny. Zainstaluj Pythona z obsługą Tkintera."
        )
        return False

    try:
        from tkinter import messagebox, ttk

        root = tk.Tk()
    except (ImportError, tk.TclError) as error:
        _show_native_error(f"Nie można otworzyć okna instalacji:\n{error}")
        return False

    root.title("Pobieranie modułów")
    root.resizable(False, False)
    tk.Label(root, text="Pobieranie modułów", padx=20, pady=12).pack()
    status = tk.Label(root, text="Przygotowanie instalacji...", width=42)
    status.pack(padx=20, pady=6)
    progress = ttk.Progressbar(
        root, mode="determinate", maximum=len(modules), length=320
    )
    progress.pack(padx=20, pady=(6, 20))
    root.protocol("WM_DELETE_WINDOW", lambda: None)

    events = queue.Queue()
    result = {"success": False}

    def install():
        for index, module_name in enumerate(modules):
            package_name = PIP_MODULES[module_name]
            events.put(("status", f"Pobieranie modułu {module_name}..."))
            try:
                completed = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pip",
                        "install",
                        "--disable-pip-version-check",
                        package_name,
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            except OSError as error:
                events.put(
                    ("error", f"Nie udało się uruchomić pip:\n{error}")
                )
                return

            if completed.returncode != 0:
                details = (completed.stderr or completed.stdout or "").strip()
                events.put(
                    (
                        "error",
                        f"Nie udało się zainstalować {package_name}."
                        + (f"\n\n{details[-2000:]}" if details else ""),
                    )
                )
                return

            try:
                importlib.import_module(module_name)
            except (ImportError, OSError) as error:
                events.put(
                    (
                        "error",
                        f"Moduł {module_name} został pobrany, ale nie można go "
                        f"zaimportować:\n{error}",
                    )
                )
                return

            events.put(("progress", index + 1))

        events.put(("done", None))

    def check_events():
        try:
            while True:
                event, value = events.get_nowait()
                if event == "status":
                    status.config(text=value)
                elif event == "progress":
                    progress["value"] = value
                elif event == "error":
                    messagebox.showerror(
                        "Błąd instalacji", value, parent=root
                    )
                    root.destroy()
                    return
                elif event == "done":
                    result["success"] = True
                    root.destroy()
                    return
        except queue.Empty:
            pass

        root.after(100, check_events)

    threading.Thread(target=install, daemon=True).start()
    root.after(100, check_events)
    root.mainloop()
    return result["success"]


def ensure_dependencies():
    missing_standard = [
        module_name
        for module_name in STANDARD_MODULES
        if not _is_importable(module_name)
    ]
    if missing_standard:
        _show_error(
            "Brak wymaganych modułów biblioteki standardowej: "
            + ", ".join(missing_standard)
            + ". Zainstaluj Pythona z obsługą Tkintera i uruchom launcher ponownie."
        )
        return False

    missing_pip = [
        module_name
        for module_name in PIP_MODULES
        if not _is_importable(module_name)
    ]
    if not missing_pip:
        return True

    return _install_missing_modules(missing_pip)
