"""Génère les images web du shooting à partir des photos sources.

Sources : assets/photos-shooting/*.jpg (exports web ~2048 px aujourd'hui, HD plus tard :
il suffit de remplacer les fichiers en gardant les MÊMES NOMS, puis de relancer ce script).
Ces sources ne sont pas versionnées (voir .gitignore).

Sortie : img/shooting/nbp-XX-640.webp, -1280.webp, -2048.webp (jamais d'agrandissement)
et mise à jour des tailles (largeur, hauteur) dans photos.json.
Les photos marquées "publier": false dans photos.json ne sont pas générées.

Recadrages (plans serrés) : une entrée de photos.json avec "cle" (ex. "60-bobines") et
"recadrage": {"source": 60, "zone": [x0, y0, x1, y1]} (zone en fractions de la photo source,
donc valable aussi pour les exports HD) produit img/shooting/nbp-60-bobines-640.webp, etc.

Usage : python3 outils/pipeline_shooting.py
Prérequis : pip install pillow
"""
import glob, json, os, re
from PIL import Image, ImageFilter, ImageOps

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(RACINE, 'assets', 'photos-shooting')
SORTIE = os.path.join(RACINE, 'img', 'shooting')
LARGEURS = (640, 1280, 2048)
QUALITE = {640: 80, 1280: 78, 2048: 76}

def numero(nom):
    m = re.search(r'NBP-(\d+)', nom)
    return int(m.group(1)) if m else None

MASQUES = os.path.join(SOURCES, 'detoure')

def sans_sol(im, masque, boite):
    """Vue de face ou de dos : sous le bas du caisson, ne garder que les pieds (sombres),
    pas la bande de table visible entre eux."""
    import numpy as np
    a = np.asarray(im).astype(float)
    m = np.asarray(masque).copy()
    x0, y0, x1, y1 = boite
    xa, xb = x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4          # milieu (hors pieds)
    ref = np.median(a[y0 + (y1 - y0) * 88 // 100, xa:xb], axis=0)  # couleur du bas du panneau
    bas = None
    for y in range(y1 - 1, y0 + (y1 - y0) * 3 // 4, -1):        # on remonte depuis le bas
        if np.median(np.linalg.norm(a[y, xa:xb] - ref, axis=1)) < 16:
            bas = y; break
    if bas is None or bas >= y1 - 2:
        return masque
    zone = a[bas + 1:y1 + 1, x0:x1]
    clair = zone.mean(axis=2) > 90                               # tout ce qui n'est pas un pied
    m[bas + 1:y1 + 1, x0:x1][clair] = 0
    return Image.fromarray(m)

def fond_blanc(im, n, vue=''):
    """Objet détouré (masque de outils/detourer.py) sur fond blanc, même cadrage,
    avec une ombre douce sous l'objet pour qu'il ne flotte pas."""
    chemin = os.path.join(MASQUES, f'NBP-{n:02d}.png')
    if not os.path.exists(chemin):
        print(f'  masque absent pour NBP-{n:02d} : lancer outils/detourer.py'); return im
    masque = Image.open(chemin).convert('L').resize(im.size)
    boite = masque.point(lambda v: 255 if v > 128 else 0).getbbox()
    if boite and vue in ('face', 'arriere'):
        masque = sans_sol(im, masque, boite)
    fond = Image.new('RGB', im.size, (255, 255, 255))
    if boite and boite[3] < im.height - 2 and vue == 'produit-3-4':
        # Vue de trois-quarts : ombre de contact qui suit la silhouette (pieds, bas du caisson)
        decal = max(2, round(im.height * 0.006))
        ombre = Image.new('L', im.size, 0)
        ombre.paste(masque.point(lambda v: 60 if v > 128 else 0), (0, decal))
        ombre = ombre.filter(ImageFilter.GaussianBlur(im.height * 0.005))
        fond.paste((60, 55, 50), (0, 0), ombre)
    elif boite and boite[3] < im.height - 2:  # vue de face, de dos, livraison : ombre ovale au sol
        x0, y0, x1, y1 = boite
        ombre = Image.new('L', im.size, 0)
        l, h = (x1 - x0) * 0.98, max(8, im.height * 0.035)
        cx = (x0 + x1) / 2
        from PIL import ImageDraw
        ImageDraw.Draw(ombre).ellipse((cx - l / 2, y1 - h * 0.6, cx + l / 2, y1 + h * 0.4), fill=70)
        ombre = ombre.filter(ImageFilter.GaussianBlur(im.height * 0.012))
        fond.paste((60, 55, 50), (0, 0), ombre)
    fond.paste(im, (0, 0), masque)
    return fond

def exporter(im, fiche, cle):
    fiche['largeur'], fiche['hauteur'] = im.size
    fiche['tailles'] = []
    poids = 0
    for w in LARGEURS:
        if w > im.width and w != LARGEURS[0]:
            continue
        copie = im.copy()
        if copie.width > w:
            copie = copie.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        p = os.path.join(SORTIE, f'nbp-{cle}-{w}.webp')
        copie.save(p, 'WEBP', quality=QUALITE[w], method=6)
        fiche['tailles'].append(w)
        poids += os.path.getsize(p)
    return poids

if __name__ == '__main__':
    chemin_json = os.path.join(RACINE, 'photos.json')
    donnees = json.load(open(chemin_json, encoding='utf-8'))
    par_nbp = {p['nbp']: p for p in donnees['photos'] if not p.get('recadrage')}
    sources = {}
    os.makedirs(SORTIE, exist_ok=True)
    total = 0
    for src in sorted(glob.glob(os.path.join(SOURCES, '*.jpg'))):
        n = numero(os.path.basename(src))
        fiche = par_nbp.get(n)
        if fiche is None:
            print(f'  ignorée (absente de photos.json) : {os.path.basename(src)}')
            continue
        if fiche.get('publier') is False:
            for w in LARGEURS:  # au cas où une version aurait été générée avant
                p = os.path.join(SORTIE, f'nbp-{n:02d}-{w}.webp')
                if os.path.exists(p): os.remove(p)
            print(f'  non publiée : NBP-{n:02d} ({fiche.get("raison", "")})')
            continue
        sources[n] = src
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        if fiche.get('detoure'):
            im = fond_blanc(im, n, fiche.get('type', ''))
        total += exporter(im, fiche, f'{n:02d}')
    for fiche in donnees['photos']:
        r = fiche.get('recadrage')
        if not r or r['source'] not in sources:
            continue
        im = ImageOps.exif_transpose(Image.open(sources[r['source']])).convert('RGB')
        x0, y0, x1, y1 = r['zone']
        im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
        total += exporter(im, fiche, fiche['cle'])
    json.dump(donnees, open(chemin_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(chemin_json, 'a').write('\n')
    print(f'{len(glob.glob(os.path.join(SORTIE, "*.webp")))} images, {total // 1024 // 1024} Mo')
