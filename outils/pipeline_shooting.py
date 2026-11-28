"""Génère les images web du shooting à partir des photos sources.

Sources : assets/photos-shooting/*.jpg (exports web ~2048 px aujourd'hui, HD plus tard :
il suffit de remplacer les fichiers en gardant les MÊMES NOMS, puis de relancer ce script).
Ces sources ne sont pas versionnées (voir .gitignore).

Sortie : img/shooting/nbp-XX-640.webp, -1280.webp, -2048.webp (jamais d'agrandissement)
et mise à jour des tailles (largeur, hauteur) dans photos.json.
Les photos marquées "publier": false dans photos.json ne sont pas générées.

Usage : python3 outils/pipeline_shooting.py
Prérequis : pip install pillow
"""
import glob, json, os, re
from PIL import Image, ImageOps

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(RACINE, 'assets', 'photos-shooting')
SORTIE = os.path.join(RACINE, 'img', 'shooting')
LARGEURS = (640, 1280, 2048)
QUALITE = {640: 80, 1280: 78, 2048: 76}

def numero(nom):
    m = re.search(r'NBP-(\d+)', nom)
    return int(m.group(1)) if m else None

if __name__ == '__main__':
    chemin_json = os.path.join(RACINE, 'photos.json')
    donnees = json.load(open(chemin_json, encoding='utf-8'))
    par_nbp = {p['nbp']: p for p in donnees['photos']}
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
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        fiche['largeur'], fiche['hauteur'] = im.size
        fiche['tailles'] = []
        for w in LARGEURS:
            if w > im.width and w != LARGEURS[0]:
                continue
            copie = im.copy()
            if copie.width > w:
                copie = copie.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            p = os.path.join(SORTIE, f'nbp-{n:02d}-{w}.webp')
            copie.save(p, 'WEBP', quality=QUALITE[w], method=6)
            fiche['tailles'].append(w)
            total += os.path.getsize(p)
    json.dump(donnees, open(chemin_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(chemin_json, 'a').write('\n')
    print(f'{len(glob.glob(os.path.join(SORTIE, "*.webp")))} images, {total // 1024 // 1024} Mo')
