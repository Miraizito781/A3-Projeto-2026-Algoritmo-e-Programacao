# Deixa os testes rodarem sem abrir janela e sem placa de som, e acharem o FFI.py na pasta de cima.
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
