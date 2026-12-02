
import os
import time
import random
import tkinter as tk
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
JEDA_RESTART = 0.6        

FOLDER_ASET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
UKURAN_BURUNG = (46, 46)

KESULITAN = {
    "Mudah": (170, 2.5),
    "Sedang": (145, 3.0),
    "Sulit": (125, 3.8),
}
TEMA = {
    "Mudah": dict(langit="#70c5ce", pipa="#2ecc71", pipa_garis="#1e8449",
                  tanah="#ded895", tanah_garis="#a39a5a",
                  burung="#f1c40f", burung_garis="#b7950b", aksen="#22a06b"),
    "Sedang": dict(langit="#f4a261", pipa="#c8742a", pipa_garis="#7a4210",
                   tanah="#c9a66b", tanah_garis="#8a6d3b",
                   burung="#e74c3c", burung_garis="#922b21", aksen="#e67e22"),
    "Sulit": dict(langit="#1b1f3b", pipa="#8e44ad", pipa_garis="#5b2c6f",
                  tanah="#2c2c54", tanah_garis="#14142e",
                  burung="#ecf0f1", burung_garis="#95a5a6", aksen="#d64550"),
}

def batasi(nilai, kecil, besar):
    return max(kecil, min(besar, nilai))


def kotak_terlihat(gambar):
    alpha = gambar.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    return alpha.getbbox()

class ObjekGame(ABC):
    @abstractmethod
    def gerak(self):
        pass


class Burung(ObjekGame):
    def __init__(self, y):
        self.__y = y                    # private (encapsulation)
        self.__kecepatan = 0.0

    # getter dan setter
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

    def gerak(self):                    # polymorphism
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
        self.di_menu = True 
        self.reset()

    def reset(self):
        self.burung = Burung(TINGGI / 2 - 40)
        self.antrean_pipa = deque()   
        self.skor = 0
        self.mulai = False
        self.game_over = False
        self.waktu_mati = 0
        self.geser_tanah = 0.0         
        self.tinggi_celah, self.kecepatan = KESULITAN[self.tingkat]
        self._tambah_pipa(LEBAR + 60)

    def set_tingkat(self, nama):
        self.tingkat = nama

    def _tambah_pipa(self, x):
        batas_atas = 60
        batas_bawah = Y_TANAH - self.tinggi_celah - 60
        celah_atas = random.randint(batas_atas, batas_bawah)
        pipa = Pipa(x, celah_atas, self.tinggi_celah, self.kecepatan)
        self.antrean_pipa.append(pipa)
    def lompat(self):
        if self.game_over or self.di_menu:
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
        self.geser_tanah += self.kecepatan 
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
            self.waktu_mati = time.time()
            self.riwayat_skor.append(self.skor)      
            if self.skor > self.skor_tertinggi:
                self.skor_tertinggi = self.skor

    def skor_terakhir(self, jumlah=5):
        return list(reversed(self.riwayat_skor))[:jumlah]

class AsetGame:
    def __init__(self, level):
        self.folder_level = os.path.join(FOLDER_ASET, level.lower())
        self.burung = None
        self.background = None
        self.tanah = None
        self.pipa_atas = None
        self.pipa_bawah = None
        if not ADA_PIL:
            return
        self.burung = self._muat_burung("burung.png")
        self.background = self._muat_isi("background.png", (LEBAR, TINGGI),
         titik=(0.5, 1.0))  
        self.lebar_tanah = LEBAR
        self.tanah = self._muat_tanah("tanah.png")
        self._muat_pipa("pipa.png")

    def _buka(self, nama):
        for folder in (self.folder_level, FOLDER_ASET):
            path = os.path.join(folder, nama)
            if os.path.exists(path):
                try:
                    return Image.open(path).convert("RGBA")
                except Exception:
                    return None
        return None

    def _muat_burung(self, nama):
        gambar = self._buka(nama)
        if gambar is None:
            return None
        kotak = kotak_terlihat(gambar)
        if kotak:
            gambar = gambar.crop(kotak)
        gambar = ImageOps.contain(gambar, UKURAN_BURUNG)
        return ImageTk.PhotoImage(gambar)

    def _muat_isi(self, nama, ukuran, titik=(0.5, 0.5), rapikan=False):
        """Isi penuh area 'ukuran' tanpa gambar jadi melar (diskalakan lalu dipotong)."""
        gambar = self._buka(nama)
        if gambar is None:
            return None
        if rapikan:
            kotak = kotak_terlihat(gambar)
            if kotak:
                gambar = gambar.crop(kotak)
        gambar = ImageOps.fit(gambar, ukuran, Image.NEAREST, centering=titik)
        return ImageTk.PhotoImage(gambar)

    def _muat_tanah(self, nama):
        """Buat ubin tanah yang bisa diulang mulus (gambar + bayangan cerminnya)."""
        gambar = self._buka(nama)
        if gambar is None:
            return None
        kotak = kotak_terlihat(gambar)
        if kotak:
            gambar = gambar.crop(kotak)
        w, h = gambar.size
        sisi = int(w * 0.015)
        gambar = gambar.crop((sisi, 0, w - sisi, int(h * 0.94)))
        lebar = max(LEBAR, int(gambar.width * TINGGI_TANAH / gambar.height))
        gambar = gambar.resize((lebar, TINGGI_TANAH), Image.LANCZOS)
        ubin = Image.new("RGBA", (lebar * 2, TINGGI_TANAH))
        ubin.paste(gambar, (0, 0))
        ubin.paste(ImageOps.mirror(gambar), (lebar, 0)) 
        self.lebar_tanah = lebar * 2
        return ImageTk.PhotoImage(ubin)

    def _muat_pipa(self, nama):
        """Pipa di-skala ke lebar LEBAR_PIPA, dipotong dari ujung (tutup pipa) ke bawah."""
        gambar = self._buka(nama)
        if gambar is None:
            return
        tinggi = int(gambar.height * LEBAR_PIPA / gambar.width)
        gambar = gambar.resize((LEBAR_PIPA, tinggi), Image.LANCZOS)
        gambar = gambar.crop((0, 0, LEBAR_PIPA, min(tinggi, Y_TANAH)))
        self.pipa_bawah = ImageTk.PhotoImage(gambar)
        self.pipa_atas = ImageTk.PhotoImage(ImageOps.flip(gambar))

GLYPH = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".###./#...#/#..../#..../#..../#...#/.###.",
    "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".###./#...#/#..../#.###/#...#/#...#/.###.",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "#####/...#./..#../...#./....#/#...#/.###.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": "..##./.#.../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/...#./.##..",
    ":": "...../..#../..#../...../..#../..#../.....",
    "/": "....#/....#/...#./..#../.#.../#..../#....",
    ".": "...../...../...../...../...../.##../.##..",
    "-": "...../...../...../#####/...../...../.....",
    "!": "..#../..#../..#../..#../..#../...../..#..",
}


class FontPiksel:
  
    def __init__(self):
        self.cache = {}

    def gambar(self, teks, skala, warna):
        teks = teks.upper()
        kunci = (teks, skala, warna)
        if kunci in self.cache:
            return self.cache[kunci]
        lebar = sum((3 if ch == " " else 5) + 1 for ch in teks) - 1
        img = tk.PhotoImage(width=max(1, lebar), height=7)
        x = 0
        for ch in teks:
            if ch in GLYPH:
                for y, baris in enumerate(GLYPH[ch].split("/")):
                    for i, titik in enumerate(baris):
                        if titik == "#":
                            img.put(warna, (x + i, y))
            x += (3 if ch == " " else 5) + 1
        besar = img.zoom(skala)
        self.cache[kunci] = besar
        return besar

TOMBOL_W, TOMBOL_H, TOMBOL_JARAK, TOMBOL_Y = 220, 52, 14, 240
KOTAK_GANTI = (110, 336, 290, 378)      
PIKSEL_SUDUT = 4                         
TOMBOL_KUNING = dict(garis="#3b2a14", badan="#f4b61c", sorot="#ffd24a",
                     terang="#ffe27a", gelap="#d98a0b",
                     teks="#5a3a0a", teks_timbul="#ffe9a0")


def kotak_tombol_level(i):
    x0 = (LEBAR - TOMBOL_W) / 2
    y0 = TOMBOL_Y + i * (TOMBOL_H + TOMBOL_JARAK)
    return x0, y0, x0 + TOMBOL_W, y0 + TOMBOL_H

def di_dalam(kotak, x, y):
    x0, y0, x1, y1 = kotak
    return x0 <= x <= x1 and y0 <= y <= y1

def titik_sudut_piksel(x0, y0, x1, y1, p):
    return [x0 + 2*p, y0,       x1 - 2*p, y0,
            x1 - 2*p, y0 + p,   x1 - p, y0 + p,
            x1 - p, y0 + 2*p,   x1, y0 + 2*p,
            x1, y1 - 2*p,       x1 - p, y1 - 2*p,
            x1 - p, y1 - p,     x1 - 2*p, y1 - p,
            x1 - 2*p, y1,       x0 + 2*p, y1,
            x0 + 2*p, y1 - p,   x0 + p, y1 - p,
            x0 + p, y1 - 2*p,   x0, y1 - 2*p,
            x0, y0 + 2*p,       x0 + p, y0 + 2*p,
            x0 + p, y0 + p,     x0 + 2*p, y0 + p]


class AplikasiFlappy:
    def __init__(self, root):
        self.root = root
        root.title("Flappy Bird")
        root.resizable(False, False)

        self.game = Game()
        self.nama_level = list(KESULITAN)
        self.aset_level = {nama: AsetGame(nama) for nama in KESULITAN}
        self.fp = FontPiksel()
        self.hover_level = None 
        self.hover_ganti = False 
        self.warna_langit = None

        self.canvas = tk.Canvas(root, width=LEBAR, height=TINGGI,
                                highlightthickness=0)
        self.canvas.pack()

        root.bind("<space>", self.lompat)
        for i, nama in enumerate(self.nama_level, 1):
            root.bind(str(i), lambda e, n=nama: self.pilih_level(n))
        self.canvas.bind("<Button-1>", self.klik)
        self.canvas.bind("<Motion>", self.gerak_mouse)
        self.canvas.bind("<Leave>", self.mouse_keluar)

        self.loop()

    def pilih_level(self, nama):
        if not self.game.di_menu:
            return
        self.game.set_tingkat(nama)
        self.game.di_menu = False
        self.hover_level = None
        self.canvas.config(cursor="")
        self.restart()

    def ke_menu(self):
        self.game.reset()
        self.game.di_menu = True
        self.hover_ganti = False
        self.canvas.config(cursor="")

    def restart(self):
        self.game.reset()

    def lompat(self, event=None):
        g = self.game
        if g.di_menu:
            return
        if g.game_over:
            if time.time() - g.waktu_mati > JEDA_RESTART:
                self.restart()
            return
        g.lompat()

    def klik(self, event):
        g = self.game
        if g.di_menu:
            i = self.indeks_tombol(event.x, event.y)
            if i is not None:
                self.pilih_level(self.nama_level[i])
            return
        if g.game_over:
            if time.time() - g.waktu_mati <= JEDA_RESTART:
                return
            if di_dalam(KOTAK_GANTI, event.x, event.y):
                self.ke_menu()
            else:
                self.restart()
            return
        g.lompat()

    def indeks_tombol(self, x, y):
        for i in range(len(self.nama_level)):
            if di_dalam(kotak_tombol_level(i), x, y):
                return i
        return None

    def gerak_mouse(self, event):
        g = self.game
        if g.di_menu:
            self.hover_level = self.indeks_tombol(event.x, event.y)
            aktif = self.hover_level is not None
        elif g.game_over:
            self.hover_ganti = di_dalam(KOTAK_GANTI, event.x, event.y)
            aktif = self.hover_ganti
        else:
            aktif = False
        self.canvas.config(cursor="hand2" if aktif else "")

    def mouse_keluar(self, event):
        self.hover_level = None
        self.hover_ganti = False

    def loop(self):
        if self.game.di_menu:
            self.game.geser_tanah += 1.5
        self.game.update()
        self.gambar()
        self.root.after(20, self.loop)

    # ---- alat gambar
    def _teks(self, x, y, teks, skala, warna="white", anchor="center", bayangan=True):
        """Teks pixel; skala = besar tiap kotak.
        bayangan=True  -> bayangan hitam miring (supaya terbaca di semua background)
        bayangan="#rrggbb" -> garis timbul tipis di bawah huruf dengan warna itu"""
        if bayangan is True:
            self.canvas.create_image(x + skala, y + skala, anchor=anchor,
                                     image=self.fp.gambar(teks, skala, "#000000"))
        elif bayangan:
            self.canvas.create_image(x, y + skala, anchor=anchor,
                                     image=self.fp.gambar(teks, skala, bayangan))
        self.canvas.create_image(x, y, anchor=anchor,
                                 image=self.fp.gambar(teks, skala, warna))

    def _kotak(self, x0, y0, x1, y1, **opsi):
        """Persegi dengan sudut membulat gaya pixel."""
        self.canvas.create_polygon(
            titik_sudut_piksel(x0, y0, x1, y1, PIKSEL_SUDUT),
            joinstyle="miter", **opsi)

    def _tombol_kuning(self, x0, y0, x1, y1, teks, skala, sorot=False):
        """Tombol bergaya game pixel: garis luar gelap, badan kuning, kilau di atas,
        bayangan gelap di bawah, sudut berundak."""
        c = self.canvas
        w = TOMBOL_KUNING
        x0, y0, x1, y1 = (int(v) for v in (x0, y0, x1, y1))
        c.create_polygon(titik_sudut_piksel(x0 + 2, y0 + 4, x1 + 2, y1 + 4, 4),
                         fill="black", stipple="gray50", outline="")
        c.create_polygon(titik_sudut_piksel(x0, y0, x1, y1, 4),
                         fill=w["garis"], outline="")
        ix0, iy0, ix1, iy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
        c.create_polygon(titik_sudut_piksel(ix0, iy0, ix1, iy1, 3),
                         fill=w["sorot"] if sorot else w["badan"], outline="")
        c.create_rectangle(ix0 + 9, iy0 + 3, ix1 - 9, iy0 + 7,
                           fill=w["terang"], outline="")
        c.create_rectangle(ix0 + 9, iy1 - 7, ix1 - 9, iy1 - 3,
                           fill=w["gelap"], outline="")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 1
        self._teks(cx, cy, teks, skala, w["teks"], bayangan=w["teks_timbul"])
        c.create_image(cx + 1, cy, anchor="center",
                       image=self.fp.gambar(teks, skala, w["teks"]))

    def gambar(self):
        c = self.canvas
        g = self.game

        tingkat = g.tingkat
        if g.di_menu and self.hover_level is not None:
            tingkat = self.nama_level[self.hover_level]
        tema = TEMA[tingkat]
        a = self.aset_level[tingkat]
        if self.warna_langit != tema["langit"]:
            self.warna_langit = tema["langit"]
            c.configure(bg=tema["langit"])
        c.delete("all")

        if a.background:
            c.create_image(0, 0, image=a.background, anchor="nw")

        if not g.di_menu:
            for p in g.antrean_pipa:
                bawah = p.celah_atas + p.tinggi_celah
                if a.pipa_atas and a.pipa_bawah:
                    c.create_image(p.x, p.celah_atas, image=a.pipa_atas, anchor="sw")
                    c.create_image(p.x, bawah, image=a.pipa_bawah, anchor="nw")
                else:
                    c.create_rectangle(p.x, 0, p.x + LEBAR_PIPA, p.celah_atas,
                                       fill=tema["pipa"], outline=tema["pipa_garis"],
                                       width=2)
                    c.create_rectangle(p.x, bawah, p.x + LEBAR_PIPA, Y_TANAH,
                                       fill=tema["pipa"], outline=tema["pipa_garis"],
                                       width=2)

        if a.tanah:
            x = -(g.geser_tanah % a.lebar_tanah)
            while x < LEBAR:
                c.create_image(x, Y_TANAH, image=a.tanah, anchor="nw")
                x += a.lebar_tanah
        else:
            c.create_rectangle(0, Y_TANAH, LEBAR, TINGGI,
                               fill=tema["tanah"], outline=tema["tanah_garis"])

        if g.di_menu:
            self._gambar_menu()
            return

        y = g.burung.get_y()
        if a.burung:
            c.create_image(X_BURUNG, y, image=a.burung)
        else:
            c.create_oval(X_BURUNG - RADIUS, y - RADIUS,
                          X_BURUNG + RADIUS, y + RADIUS,
                          fill=tema["burung"], outline=tema["burung_garis"], width=2)
            c.create_oval(X_BURUNG + 4, y - 8, X_BURUNG + 10, y - 2,
                          fill="white", outline="black")
            c.create_polygon(X_BURUNG + RADIUS, y - 2, X_BURUNG + RADIUS + 9, y + 2,
                             X_BURUNG + RADIUS, y + 6, fill="#e67e22")

        self._teks(LEBAR / 2, 52, str(g.skor), 5)
        self._teks(LEBAR - 12, 18, f"BEST: {g.skor_tertinggi}", 2, anchor="e")

        if not g.mulai:
            self._teks(LEBAR / 2, TINGGI / 2 + 40, "TEKAN SPASI UNTUK MULAI", 2)

        if g.game_over:
            c.create_rectangle(0, 0, LEBAR, TINGGI, fill="black",
                               stipple="gray50", outline="")
            self._kotak(66, 158, LEBAR - 54, 404, fill="#000000",
                        stipple="gray50", outline="")                  # bayangan kartu
            self._kotak(60, 150, LEBAR - 60, 396, fill="#fdf6e3",
                        outline=tema["aksen"], width=4)
            self._teks(LEBAR / 2, 194, "GAME OVER", 4, tema["aksen"], bayangan=False)
            self._teks(LEBAR / 2, 246, f"SKOR: {g.skor}", 4, "#1f2937", bayangan=False)
            self._teks(LEBAR / 2, 284, f"TERBAIK: {g.skor_tertinggi}", 3, "#4b5563",
                       bayangan=False)
            self._teks(LEBAR / 2, 318, "SPASI: MAIN LAGI", 2, "#6b7280", bayangan=False)
            x0, y0, x1, y1 = KOTAK_GANTI
            self._tombol_kuning(x0, y0, x1, y1, "GANTI LEVEL", 2, self.hover_ganti)

    def _gambar_menu(self):
        """Layar pilih level, ditampilkan sebelum game dimulai."""
        self._teks(LEBAR / 2, 120, "FLAPPY BIRD", 5)
        self._teks(LEBAR / 2, 196, "PILIH LEVEL", 3)

        for i, nama in enumerate(self.nama_level):
            x0, y0, x1, y1 = kotak_tombol_level(i)
            self._tombol_kuning(x0, y0, x1, y1, nama, 3, i == self.hover_level)

        self._teks(LEBAR / 2, 450, "ATAU TEKAN 1 / 2 / 3", 2)


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiFlappy(root)
    root.mainloop()