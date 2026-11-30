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

FOLDER_ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
UKURAN_BURUNG = (60, 60) 

KESULITAN = {
    "Mudah": (170, 2.5),
    "Sedang": (145, 3.0),
    "Sulit": (125, 3.8),
}

def batasi(nilai, kecil, besar):
    """Fungsi bantu: batasi nilai agar berada di antara kecil dan besar."""
    return max(kecil, min(besar, nilai))

class ObjekGame(ABC):
    """Abstract class: semua objek game wajib punya method gerak()."""

    @abstractmethod
    def gerak(self):
        pass

class Burung(ObjekGame):
    def __init__(self, y):
        self.__y = y                    
        self.__kecepatan = 0.0
    def get_y(self):
        return self.__y
    
    def set_y(self, y):
        self.__y = y
    
    def get_kecepatan(self):
        return self.__kecepatan
    
    def set_kecepatan(self, v):
        self.__kecepatan = v
    
    def lompat(self):
        self.__kecepatan = KEKUATAN_LOMPAT
    
    def gerak(self):                    
        self.__kecepatan += GRAVITASI
        self.__y += self.__kecepatan    


