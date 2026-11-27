import random
import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod
from collections import deque

try:
    from PIL import Image, ImageOps, ImageTk
    ADA_PIL = True
except ImportError:
    ADA_PIL = False


LEBAR, TINGGI = 400, 560
TINGGI_TANAH = 60
Y_TANAH = TINGGI - TINGGI_TANAH
X_BURUNG = 90
RADIUS = 14
GRAVITASI = 0.5
KEKUATAN_LOMPAT = -8.0
LEBAR_PIPA = 60
JARAK_PIPA = 210    