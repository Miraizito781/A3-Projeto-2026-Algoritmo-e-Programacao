# Gera o executável do Windows: python scripts/compilar.py
import os
import shutil

import PyInstaller.__main__

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)

PyInstaller.__main__.run([
    "jogar.py",
    "--name", "FootballFrontier",
    "--onefile",          # um arquivo só
    "--windowed",         # sem a janela preta do terminal
    "--noconfirm",
    "--icon", os.path.join("assets", "sprites", "objetos", "icone.ico"),
    "--add-data", "assets" + os.pathsep + "assets",
    # coisas que o jogo não usa (deixam o .exe maior)
    "--exclude-module", "PIL",
    "--exclude-module", "numpy",
    "--exclude-module", "pytest",
    "--exclude-module", "tkinter",
])

os.makedirs("executavel", exist_ok=True)
shutil.copy(os.path.join("dist", "FootballFrontier.exe"), os.path.join("executavel", "FootballFrontier.exe"))
print("Pronto: executavel/FootballFrontier.exe")
