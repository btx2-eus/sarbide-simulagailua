"""Inlines datuak.js into the template -> index.html (GitHub Pages) and artifact.html (Artifact)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = open(os.path.join(ROOT, 'src', 'index.template.html')).read()
data = open(os.path.join(ROOT, 'datuak.js')).read()
import base64
logo = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(ROOT, 'src', 'img', 'lasalle-donostia.webp'), 'rb').read()).decode()
body = tpl.replace('/*__DATA__*/', data.replace('</', '<\\/')).replace('__LOGO__', logo)
open(os.path.join(ROOT, 'artifact.html'), 'w').write(body)
head = ('<!doctype html>\n<html lang="eu">\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>\n')
open(os.path.join(ROOT, 'index.html'), 'w').write(head + body)
print('ok', len(body))
