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
class Pipa(ObjekGame):
    def __init__(self, x, celah_atas, tinggi_celah, kecepatan):
        self.x = x
        self.celah_atas = celah_atas
        self.tinggi_celah = tinggi_celah
        self.kecepatan = kecepatan
        self.sudah_dilewati = False

    def gerak(self):                    
        self.x -= self.kecepatan

    def sudah_keluar_layar(self):
        return self.x + LEBAR_PIPA < 0


class Game:
    def __init__(self):
        self.riwayat_skor = []          
        self.skor_tertinggi = 0
        self.tingkat = "Mudah"
        self.reset()

    def reset(self):
        self.burung = Burung(TINGGI / 2 - 40)
        self.antrean_pipa = deque()     # QUEUE pipa
        self.skor = 0
        self.mulai = False
        self.game_over = False
        self.tinggi_celah, self.kecepatan = KESULITAN[self.tingkat]
        self._tambah_pipa(LEBAR + 60)

    def set_tingkat(self, nama):
        self.tingkat = nama

    def _tambah_pipa(self, x):
        batas_atas = 60
        batas_bawah = Y_TANAH - self.tinggi_celah - 60
        celah_atas = random.randint(batas_atas, batas_bawah)
        pipa = Pipa(x, celah_atas, self.tinggi_celah, self.kecepatan)
        self.antrean_pipa.append(pipa)  # enqueue

    def lompat(self):
        if self.game_over:
            return
        self.mulai = True
        self.burung.lompat()
    def cek_tabrakan(self):
        y = self.burung.get_y()
        if y - RADIUS <= 0 or y + RADIUS >= Y_TANAH:
            return True
        
        for p in self.antrean_pipa:
            sejajar = (X_BURUNG + RADIUS > p.x and
                       X_BURUNG - RADIUS < p.x + LEBAR_PIPA)
            if sejajar:
                if y - RADIUS < p.celah_atas or \
                   y + RADIUS > p.celah_atas + p.tinggi_celah:
                    return True
        return False

    def update(self):
        if not self.mulai or self.game_over:
            return
        self.burung.gerak()
        for p in self.antrean_pipa:
            p.gerak()
            if not p.sudah_dilewati and p.x + LEBAR_PIPA < X_BURUNG - RADIUS:
                p.sudah_dilewati = True
                self.skor += 1

        if self.antrean_pipa and self.antrean_pipa[0].sudah_keluar_layar():
            self.antrean_pipa.popleft()

     
        if not self.antrean_pipa or \
           self.antrean_pipa[-1].x <= LEBAR - JARAK_PIPA:
            self._tambah_pipa(LEBAR)

        if self.cek_tabrakan():
            self.game_over = True
            self.riwayat_skor.append(self.skor)       
            if self.skor > self.skor_tertinggi:
                self.skor_tertinggi = self.skor

    def skor_terakhir(self, jumlah=5):
        """Ambil beberapa skor teratas stack (paling baru dulu)."""
        return list(reversed(self.riwayat_skor))[:jumlah]

class AsetGame:
    """Memuat gambar dari folder assets. Jika tidak ada, nilainya None
    dan game memakai bentuk bawaan."""

    def __init__(self):
        self.burung = None
        self.background = None
        self.tanah = None
        self.pipa_atas = None
        self.pipa_bawah = None
        if not ADA_PIL:
            return
        self.burung = self._muat("burung.png", UKURAN_BURUNG, jaga_rasio=True)
        self.background = self._muat("background.png", (LEBAR, Y_TANAH))
        self.tanah = self._muat("tanah.png", (LEBAR, TINGGI_TANAH))
        pipa = self._buka("pipa.png")
        if pipa is not None:
            pipa = pipa.resize((LEBAR_PIPA, Y_TANAH))
            self.pipa_bawah = ImageTk.PhotoImage(pipa)
            self.pipa_atas = ImageTk.PhotoImage(ImageOps.flip(pipa))

    def _buka(self, nama):
        path = os.path.join(FOLDER_ASET, nama)
        if not os.path.exists(path):
            return None
        try:
            return Image.open(path).convert("RGBA")
        except Exception:
            return None

    def _muat(self, nama, ukuran, jaga_rasio=False):
        gambar = self._buka(nama)
        if gambar is None:
            return None
        if jaga_rasio:
            gambar = ImageOps.contain(gambar, ukuran)   
        else:
            gambar = gambar.resize(ukuran)             
        return ImageTk.PhotoImage(gambar)
