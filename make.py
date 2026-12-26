"""Draws the pictures, makes the sounds and writes skin.json: uv run --no-project --with pillow --with resvg-py --with numpy python make.py"""
import json, io, wave, numpy as np, resvg_py
from PIL import Image, ImageEnhance
def svg(w, h, body): return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')))).convert('RGBA')

W, SL, GROW = 184, 20, 1.14   # a card, how far it leans, and how much taller the chosen one is
H = W * 2
sun = Image.open('source/sun.jpg').convert('RGB'); s, _ = sun.size; t = int(s * .30)
q = ImageEnhance.Brightness(ImageEnhance.Contrast(sun.crop((0, t, s, t + s * 9 // 16)).resize((1920, 1080), Image.LANCZOS)).enhance(1.1)).enhance(1.25); q.save('back.jpg', quality=91)
# Tiles are upright. A shade over two corners makes them lean, and is the edge between two cards
def lean(w, h, sl, line=''): return svg(w, h, f'<path d="M0 0H{sl}L0 {h}zM{w} 0V{h}H{w-sl}z" fill="#000" fill-opacity=".62"/>{line}')
lean(W, H, SL).save('card.png')
w, h, sl = round(W * GROW), round(H * GROW), round(SL * GROW)
lean(w, h, sl, f'<path d="M{sl+1} 3H{w-4}L{w-sl-1} {h}H4z" fill="none" stroke="#fff" stroke-width="6"/>').save('card-on.png')

json.dump({'name': 'Elgee', 'version': '1.1', 'background': {'image': 'back.jpg'}, 'effects': {'smooth': True, 'glass': True}, 'animations': {'move': 'instant'},
  'clock': {'x': 1862, 'y': 150, 'size': 38, 'weight': 700, 'color': '#ffffff', 'align': 'right', 'shadow': '#000000a0'},
  'decorations': [{'text': '{app}', 'x': 64, 'y': 50, 'size': 66, 'weight': 700, 'color': '#ffffff'}],
  'apps': {'layout': 'row', 'x': 0, 'y': 1080 - H, 'width': W, 'shape': .5, 'spread': True, 'selected': {'grow': GROW}, 'overlay': {'image': 'card.png'}, 'selectedOverlay': {'image': 'card-on.png'}, 'name': {'show': 'never'}},
  'settingsButton': {'x': 1490, 'y': 52, 'size': 78, 'gap': 20, 'color': '#3a3a40', 'background': '#f2f2f4', 'selected': {'background': '#ffffff', 'border': '#d81060', 'borderWidth': 9, 'grow': 1.08}, 'names': {'size': 28, 'color': '#ffffff'},
    'buttons': [{'does': 'inputs', 'image': 'inputs.png'}, {'does': 'store', 'image': 'store.png'}, {'does': 'skins', 'image': 'skins.png'}, {'does': 'settings'}]},
  'menu': {'x': 1000, 'y': 170, 'width': 860, 'rowHeight': 80, 'size': 36, 'color': '#ffffff', 'background': '#1c1c22d9', 'title': {'x': 80, 'y': 80, 'size': 58, 'weight': 700, 'color': '#ffffff'},
           'preview': {'x': 80, 'y': 330, 'width': 780, 'border': '#d81060', 'borderWidth': 5}, 'selected': {'color': '#ffffff', 'background': '#d81060'}},
  'options': {'x': 1260, 'y': 180, 'width': 600, 'background': '#1c1c22e6'},
  'sounds': {'forward': 'forward.wav', 'back': 'back.wav', 'open': 'open.wav'},
  'credits': {'Creator': 'hertn', 'Icons and sounds': 'hertn', 'Photo': 'NASA/SDO'}}, open('skin.json', 'w'), indent=2)

# --- sounds: a dull little tap with two fading echoes for every move, a soft beep when an app opens ---
R = 44100
def save(f, s, peak):
    s = s / np.abs(s).max() * peak; s[-200:] *= np.linspace(1, 0, 200)
    with wave.open(f, 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((s * 32767).astype('<i2').tobytes())
def tap(): t = np.arange(int(R * .012)) / R; return (np.sin(2 * np.pi * 650 * t) + .9 * np.sin(2 * np.pi * 884 * t) + .3 * np.sin(2 * np.pi * 1005 * t)) * np.minimum(t / .0008, 1) * np.minimum((.012 - t) / .005, 1)
move = np.zeros(int(R * .08))
for at, loud in ((0, 1), (.028, .55), (.056, .13)): k = int(R * at); move[k:k + len(tap())] += loud * tap()
save('forward.wav', move, .5); save('back.wav', move, .5)
t = np.arange(int(R * .16)) / R; save('open.wav', (np.sin(2 * np.pi * 1053 * t) + .16 * np.sin(2 * np.pi * 2107 * t)) * np.minimum(t / .002, 1) * np.where(t < .055, .6 + .4 * np.exp(-t / .006), .6 * np.exp(-(t - .055) / .038)), .35)
