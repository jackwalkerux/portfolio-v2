#!/usr/bin/env python3
"""Add an image to the site: convert it to assets/<key>.webp (at most 1800px on its long side) and register it in
ASSETS and ASSET_DIMS in src/site.html.

  python3 .claude/skills/portfolio-v2/scripts/add_image.py <file> <key> [--keep-alpha]

<file>: PNG, JPG, WebP, or a one-page PDF (rendered with pdftoppm). Transparent images are flattened onto white
unless --keep-alpha (use that for cut-out artwork, then add the key to CUTOUTS). Prints the block to paste.
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if len(args) != 2:
    sys.exit(__doc__)
src, key = args
keep_alpha = '--keep-alpha' in sys.argv
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', key):
    sys.exit('key must be short kebab-case, e.g. gd-daftpunk-pop')

repo = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
site = os.path.join(repo, 'src', 'site.html')

if src.lower().endswith('.pdf'):
    tmp = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '72', '-png', '-singlefile', src, os.path.join(tmp, 'p')], check=True)
    src = os.path.join(tmp, 'p.png')

im = Image.open(src)
im = im.convert('RGBA')
if not keep_alpha:
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
im.thumbnail((1800, 1800), Image.LANCZOS)
out = os.path.join(repo, 'assets', key + '.webp')
im.save(out, 'WEBP', quality=86, method=6)

s = open(site).read()
for name, value, sep in [('ASSETS', 'assets/%s.webp' % key, (', ', ': ')), ('ASSET_DIMS', list(im.size), (',', ':'))]:
    m = re.search(r'const %s = (\{.*?\});' % name, s)
    obj = json.loads(m.group(1)); obj[key] = value
    s = s[:m.start(1)] + json.dumps(obj, ensure_ascii=False, separators=sep) + s[m.end(1):]
open(site, 'w').write(s)

w, h = im.size
print(f'added assets/{key}.webp ({w}x{h}, {os.path.getsize(out) // 1024} KB)')
print(f'use it in a block, e.g.  {{ figs: [["{key}", "caption"]], kind: "{"landscape" if w > h else "posters2"}" }},')
