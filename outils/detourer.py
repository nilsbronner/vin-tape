"""Détoure les photos du shooting marquées "detoure": true dans photos.json (fond blanc).

Le détourage (masque de l'objet) est calculé avec rembg et gardé en PNG dans
assets/photos-shooting/detoure/ (non versionné). outils/pipeline_shooting.py
compose ensuite l'objet sur fond blanc, avec une ombre douce, au même cadrage.

Usage : python3 outils/detourer.py   (puis python3 outils/pipeline_shooting.py)
Prérequis : pip install rembg onnxruntime pillow
(le modèle isnet-general-use, ~180 Mo, est téléchargé au premier lancement)
Relancer après remplacement des photos par les exports HD : les masques plus
anciens que leur photo source sont recalculés.
"""
import glob, json, os
from PIL import Image, ImageOps

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(RACINE, 'assets', 'photos-shooting')
MASQUES = os.path.join(SOURCES, 'detoure')

if __name__ == '__main__':
    from rembg import remove, new_session
    donnees = json.load(open(os.path.join(RACINE, 'photos.json'), encoding='utf-8'))
    a_faire = sorted({p['nbp'] for p in donnees['photos'] if p.get('detoure') and p.get('publier') is not False})
    os.makedirs(MASQUES, exist_ok=True)
    session = None
    for n in a_faire:
        src = glob.glob(os.path.join(SOURCES, f'*NBP-{n:02d}.jpg'))
        if not src:
            print(f'  absente : NBP-{n:02d}'); continue
        sortie = os.path.join(MASQUES, f'NBP-{n:02d}.png')
        if os.path.exists(sortie) and os.path.getmtime(sortie) >= os.path.getmtime(src[0]):
            continue
        session = session or new_session('isnet-general-use')
        im = ImageOps.exif_transpose(Image.open(src[0])).convert('RGB')
        remove(im, session=session, only_mask=True).save(sortie)
        print(f'  détourée : NBP-{n:02d}')
