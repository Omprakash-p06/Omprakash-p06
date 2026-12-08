# Inline subset copies of Schibsted Grotesk and JetBrains Mono into each SVG so GitHub renders exact typography.
# Run: python3 build.py (requires fonttools + brotli). Reads src/*.svg, writes img/*.svg.
import base64
import glob
import io
import os
import re
from fontTools import subset
from fontTools.ttLib import TTFont

MEDIA = 'fonts'  # SIL Open Font License
FONTS = {'SG': 'SchibstedGrotesk.woff2', 'JB': 'JetBrainsMono.woff2'}
os.makedirs('img', exist_ok=True)


def face(name, text):
    """Subset a WOFF2 font to the characters used in an SVG and return an @font-face CSS rule."""
    font = TTFont(os.path.join(MEDIA, FONTS[name]))
    subsetter = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    subsetter.populate(text=text)
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = 'woff2'
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return (
        f"@font-face{{font-family:'{name}';"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');font-weight:100 900}}"
    )


for src in sorted(glob.glob('src/*.svg')):
    with open(src, 'r', encoding='utf-8') as f:
        svg = f.read()
    text = ''.join(re.findall(r'>([^<>]+)<', re.sub(r'<style>.*?</style>', '', svg, flags=re.S))) + ' '
    used = [name for name in FONTS if f"'{name}'" in svg]
    svg = svg.replace('/*FONTS*/', ''.join(face(name, text) for name in used))
    out = os.path.join('img', os.path.basename(src))
    with open(out, 'w', encoding='utf-8') as f:
        f.write(svg)
    print(f'{out} {round(len(svg) / 1024)} KB')
