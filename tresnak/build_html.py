"""Inlines datuak.js into the template -> index.html (GitHub Pages) and artifact.html (Artifact)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = open(os.path.join(ROOT, 'src', 'index.template.html')).read()
data = open(os.path.join(ROOT, 'datuak.js')).read()
import base64
logo = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(ROOT, 'src', 'img', 'lasalle-donostia.webp'), 'rb').read()).decode()
img = lambda f, t: f'data:{t};base64,' + base64.b64encode(open(os.path.join(ROOT, 'src', 'img', f), 'rb').read()).decode()
# favicon: the app's ruler (src/img/favicon.svg); PNGs rendered from it for browsers without SVG icons and for iOS
icons = (f'<link rel="icon" type="image/svg+xml" href="{img("favicon.svg", "image/svg+xml")}">\n'
         f'<link rel="icon" type="image/png" sizes="32x32" href="{img("favicon-32.png", "image/png")}">\n'
         f'<link rel="apple-touch-icon" href="{img("apple-touch-icon.png", "image/png")}">')
body = tpl.replace('/*__DATA__*/', data.replace('</', '<\\/')).replace('__LOGO__', logo).replace('__ICONS__', icons)
open(os.path.join(ROOT, 'artifact.html'), 'w').write(body)
head = ('<!doctype html>\n<html lang="eu">\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>\n')
open(os.path.join(ROOT, 'index.html'), 'w').write(head + body)
print('ok', len(body))
