"""Draws the pictures, makes the sounds and writes skin.json: uv run --no-project --with pillow --with resvg-py --with numpy python make.py"""
import json, io, wave, numpy as np, resvg_py
from PIL import Image, ImageDraw, ImageEnhance
def svg(w, h, body): return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')))).convert('RGBA')
def write(s): json.dump(s, open('skin.json', 'w'), indent=2)

# --- Elgee: slanted cards. The slant is a picture over every card, in the colour of the band behind them ---
CW, CH, SL, TOP, BAND = 224, 448, 28, 560, '#130e06'
sun = Image.open('source/sun.jpg').convert('RGB'); s, _ = sun.size; q = sun.crop((0, int(s * .37), s, int(s * .37) + s * 9 // 16)).resize((1920, 1080), Image.LANCZOS); q = ImageEnhance.Contrast(q).enhance(1.1); q = ImageEnhance.Brightness(q).enhance(1.25)
ImageDraw.Draw(q).rectangle((0, TOP - 18, 1920, TOP + CH + 17), fill=BAND); q.save('back.jpg', quality=90)
cut = f'<path d="M0 0H{SL}L0 {CH}zM{CW} 0V{CH}H{CW-SL}z" fill="{BAND}"/>'
svg(CW, CH, cut).save('card.png')
O = 14   # the outline of the chosen card stands outside it, so it covers no logo
svg(CW + 2 * O, CH + 2 * O, f'<g transform="translate({O} {O})">{cut}<path d="M{SL-5} -6H{CW+6}L{CW-SL+5} {CH+6}H-6z" fill="none" stroke="#ff2d7a" stroke-width="11"/></g>').save('card-on.png')
write({'name': 'Elgee', 'version': '1.0', 'background': {'image': 'back.jpg'}, 'effects': {'smooth': True, 'glass': True}, 'animations': {'move': 'smooth', 'moveSpeed': 1.4, 'open': 'zoom'},
  'clock': {'x': 60, 'y': 56, 'size': 50, 'weight': 500, 'color': '#ffffff', 'shadow': '#000000a0'},
  'decorations': [{'text': '{app}', 'x': 64, 'y': 462, 'size': 54, 'weight': 700, 'color': '#ffffff'}],
  'apps': {'layout': 'row', 'x': 60, 'y': TOP, 'width': CW, 'shape': .5, 'selected': {}, 'overlay': {'image': 'card.png'}, 'selectedOverlay': {'image': 'card-on.png', 'x': O, 'y': O}, 'name': {'show': 'never'}},
  'settingsButton': {'x': 1466, 'y': 50, 'size': 84, 'gap': 20, 'color': '#ffffff', 'background': '#1a1408b3', 'selected': {'background': '#d81060', 'grow': 1.1}, 'names': {'size': 28, 'color': '#ffffff'},
    'buttons': [{'does': 'inputs', 'image': 'inputs.png'}, {'does': 'store', 'image': 'store.png'}, {'does': 'skins', 'image': 'skins.png'}, {'does': 'settings'}]},
  'menu': {'x': 1000, 'y': 170, 'width': 860, 'rowHeight': 80, 'size': 36, 'color': '#ffffff', 'background': '#130e06cc', 'title': {'x': 80, 'y': 80, 'size': 58, 'weight': 700, 'color': '#ffffff'},
           'preview': {'x': 80, 'y': 330, 'width': 780, 'border': '#d81060', 'borderWidth': 5}, 'selected': {'color': '#ffffff', 'background': '#d81060'}},
  'options': {'x': 1260, 'y': 180, 'width': 600, 'background': '#130e06e6'}, 'sounds': {'forward': 'forward.wav', 'back': 'back.wav', 'open': 'open.wav'},
  'credits': {'Creator': 'hertn', 'Icons and sounds': 'hertn', 'Photo': 'NASA/SDO'}})

# --- sounds, all made here ---
R = 44100
def save(f, s, peak=.9):
    s = s / np.abs(s).max() * peak; s[-60:] *= np.linspace(1, 0, 60)
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((s * 32767).astype('<i2').tobytes())
def tone(f, long, fade, glide=1.): t = np.arange(int(R * long)) / R; return np.sin(2 * np.pi * f * (t + (glide - 1) * t * t / (2 * long))) * np.exp(-t / fade) * np.minimum(t / .0008, 1)
def after(*parts):   # (start in seconds, sound) laid over each other
    out = np.zeros(max(int(R * at) + len(x) for at, x in parts))
    for at, x in parts: k = int(R * at); out[k:k + len(x)] += x
    return out
def bip(f): return tone(f, .07, .018) + .15 * tone(f * 2, .07, .010)   # a round, short bip
save('forward.wav', bip(880), .7); save('back.wav', bip(740), .7)
save('open.wav', after((0, tone(587, .6, .10)), (.08, tone(740, .6, .10)), (.16, tone(1175, .6, .2))), .6)
