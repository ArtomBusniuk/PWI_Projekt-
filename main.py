import subprocess
import os
import sys

def uruchom_launcher():
    # Ścieżka do folderu core (względem lokalizacji tego skryptu)
    skrypt_dir = os.path.dirname(os.path.abspath(__file__))
    core_dir = os.path.join(skrypt_dir, "core")
    launcher_path = os.path.join(core_dir, "launcher.py")
    
    # Sprawdzenie, czy folder i plik istnieją
    if not os.path.isdir(core_dir):
        print(f"Błąd: Folder 'core' nie istnieje: {core_dir}")
        sys.exit(1)
    
    if not os.path.isfile(launcher_path):
        print(f"Błąd: Plik 'launcher.py' nie istnieje: {launcher_path}")
        sys.exit(1)
    
    # Uruchomienie launcher.py jako osobny proces
    try:
        subprocess.run([sys.executable, launcher_path], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Błąd podczas uruchamiania launcher.py: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nPrzerwano przez użytkownika.")

if __name__ == "__main__":
    uruchom_launcher()
