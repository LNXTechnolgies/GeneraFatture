# -*- coding: utf-8 -*-
"""
Rigenera favicon e icone della Web App dal logo del cliente.

Uso:
  1. Metti il logo del cliente in questa cartella come "logo.jpg"
     (consigliato: immagine quadrata, almeno 512x512 px).
     Se il logo ha un altro nome, aggiornalo anche in index.html
     nel blocco AZIENDA (campo logo) e rinomina qui sotto la variabile LOGO.
  2. Esegui:  python genera-icon.py
     (serve Python con Pillow:  pip install pillow)
  3. Carica tutta la cartella sul hosting.

Genera: favicon.ico, favicon-16x16.png, favicon-32x32.png,
        apple-touch-icon.png, icon-192.png, icon-512.png, maskable-512.png
"""
import os
import sys
from collections import Counter

try:
    from PIL import Image
except ImportError:
    print("ERRORE: manca Pillow. Installala con:  pip install pillow")
    sys.exit(1)

CAR = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(CAR, "logo.jpg")
if not os.path.exists(LOGO):
    for nome in ("logo.png", "logo.jpeg", "logo.webp"):
        if os.path.exists(os.path.join(CAR, nome)):
            LOGO = os.path.join(CAR, nome)
            break
if not os.path.exists(LOGO):
    print("ERRORE: nessun logo.jpg trovato in", CAR)
    sys.exit(1)

im = Image.open(LOGO).convert("RGB")

# Ritaglia sul contenuto (scarta i margini bianchi) e rendi quadrato
px = im.load()
w, h = im.size
min_x, min_y, max_x, max_y = w, h, -1, -1
for y in range(h):
    for x in range(w):
        r, g, b = px[x, y]
        if r + g + b < 720:  # non bianco
            min_x = min(min_x, x); max_x = max(max_x, x)
            min_y = min(min_y, y); max_y = max(max_y, y)
if max_x < 0:  # immagine tutta bianca: usa tutta l'immagine
    min_x, min_y, max_x, max_y = 0, 0, w - 1, h - 1

crop = im.crop((min_x, min_y, max_x + 1, max_y + 1))
cw, ch = crop.size
s = max(cw, ch)
sq = Image.new("RGB", (s, s), (255, 255, 255))
sq.paste(crop, ((s - cw) // 2, (s - ch) // 2))


def salva(nome, size):
    sq.resize((size, size), Image.LANCZOS).save(os.path.join(CAR, nome), optimize=True)
    print("  creato", nome)


salva("favicon-16x16.png", 16)
salva("favicon-32x32.png", 32)
salva("apple-touch-icon.png", 180)
salva("icon-192.png", 192)
salva("icon-512.png", 512)
sq.resize((48, 48), Image.LANCZOS).save(
    os.path.join(CAR, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
print("  creato favicon.ico")

# Icona maskable: sfondo = colore dominante non-bianco del logo, logo all'80%
piccola = sq.resize((48, 48), Image.LANCZOS)
colori = Counter()
dati_px = piccola.get_flattened_data() if hasattr(piccola, "get_flattened_data") else piccola.getdata()
for p in dati_px:
    if sum(p) < 700:  # esclude bianchi
        colori[p] += 1
sfondo = colori.most_common(1)[0][0] if colori else (22, 140, 230)
maskable = Image.new("RGB", (512, 512), sfondo)
interna = sq.resize((415, 415), Image.LANCZOS)
maskable.paste(interna, ((512 - 415) // 2, (512 - 415) // 2))
maskable.save(os.path.join(CAR, "maskable-512.png"), optimize=True)
print("  creato maskable-512.png  (sfondo", sfondo, ")")

print("\nFatto. Ora carica tutta la cartella sul hosting (https).")
