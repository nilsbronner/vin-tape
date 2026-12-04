"""Génère, à partir des photos de la pièce, la texture de façade (JPEG)
(WebP, pour la page) et le modèle 3D (.glb) utilisé par le module « Voir chez moi » (3D + réalité augmentée).

Usage : python3 outils/generer_modeles.py
Prérequis : pip install opencv-python-headless pillow numpy
Sources (non versionnées) : photos du shooting dans assets/photos-shooting/ (« NBP-xx »),
sinon photos du 6 novembre dans /originals/. Voir outils/pieces-photos.json.
"""
import glob, io, json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from glb import Scene, face_boite, fusion, cylindre, boite_arrondie, prisme

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(RACINE, 'originals')
SHOOTING = os.path.join(RACINE, 'assets', 'photos-shooting')
SORTIE_TEX = os.path.join(RACINE, 'assets', 'pieces')
SORTIE_GLB = os.path.join(RACINE, 'assets', 'modeles')
VERSION = 'v10'

# Dimensions réelles (fiche technique) : 412 × 235 × 200 mm.
# Mesure sur les 22 photos de face du shooting (prises de face, à hauteur) : la plaque
# de façade est 1,845 fois plus large que haute, soit 223 mm de haut, plus 11 mm de pieds
# = 234 mm. Les 235 mm sont donc la hauteur pieds compris, SANS les boutons du dessus
# (qui ajoutent environ 20 mm).
ENCOMBREMENT = (0.412, 0.235, 0.200)
LARGEUR = ENCOMBREMENT[0]
PROFONDEUR = ENCOMBREMENT[2] - 0.004   # moins le relief du trapèze de façade (4 mm)
EPAISSEUR_FACADE = 0.045        # plaque de façade épaisse (≈ 1/4 de la profondeur, photos de côté du 2/12)
RAYON_FACADE = 0.004
RELIEF_TRAPEZE = 0.004          # trapèze du bas, encore plus en avant

# Zones de la façade, en fraction de la largeur (u) et de la hauteur (v, depuis le haut),
# mesurées sur les photos redressées (même dessin pour toutes les pièces).
ETIQUETTE = {'u': (0.05, 0.95), 'v': (0.085, 0.735)}
TRAPEZE = [(0.225, 0.746), (0.775, 0.746), (0.80, 1.0), (0.20, 1.0)]
EVENT = {'u': 0.5, 'v': 0.64}      # centre de l'évent (trou de 69 mm de diamètre)
ECHANCRURE = 0.037                 # rayon de l'arc du trapèze autour de l'évent (m)
PIEDS = 0.011
HAUTEUR = ENCOMBREMENT[1] - PIEDS   # façade et caisson (0,224 m)
TEX_L = 1536
TEX_H = round(TEX_L * HAUTEUR / LARGEUR)   # texture aux proportions réelles de la façade

TEINTES = {'blanc': (0.91, 0.90, 0.87), 'noir': (0.11, 0.11, 0.11)}
FACES_CAISSON = ('dessus', 'cotes', 'dos', 'dessous')

def lineaire(c):
    c = np.asarray(c, float)
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))

def hex_rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def teinte(nom, facade):
    """'blanc', 'noir', 'assorti' (= couleur de façade) ou '#rrggbb'."""
    if nom == 'assorti': return facade
    if nom in TEINTES: return TEINTES[nom]
    if isinstance(nom, str) and nom.startswith('#'): return hex_rgb(nom)
    raise ValueError(f'couleur de caisson inconnue : {nom}')

def caisson_par_face(config):
    """« caisson » de pieces.json : un nom (une seule couleur) ou un objet
    { "dessus": …, "cotes": …, "dos": …, "dessous": … } pour un caisson bicolore."""
    if isinstance(config, dict):
        base = config.get('cotes', 'blanc')
        return {f: config.get(f, base) for f in FACES_CAISSON}
    return {f: config for f in FACES_CAISSON}

def source(photo):
    if photo.startswith('NBP-'):
        return glob.glob(os.path.join(SHOOTING, f'*{photo}.jpg'))[0]
    return os.path.join(ORIG, photo + '.jpg')

REF_LARGEUR = {}

def redresser(photo, coins, w, h):
    im = np.array(ImageOps.exif_transpose(Image.open(source(photo))).convert('RGB'))
    ref = REF_LARGEUR.get('shooting') if photo.startswith('NBP-') else None
    if ref and im.shape[1] != ref:  # exports HD : coins repérés sur la version 2048 px
        coins = [[x * im.shape[1] / ref, y * im.shape[1] / ref] for x, y in coins]
    M = cv2.getPerspectiveTransform(np.array(coins, np.float32),
                                    np.array([(0, 0), (w, 0), (w, h), (0, h)], np.float32))
    return cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_LANCZOS4)

def rogner_bords(face, seuil=40, maxi=0.04):
    """Retire les bandes sombres (ombre, support, bord de photo) collées aux bords de la
    façade redressée, puis remet l'image à sa taille : sinon elles se plaquent sur les arêtes."""
    h, w = face.shape[:2]
    a = face.astype(float)
    def compter(lignes, ref):
        n = 0
        for l in lignes:
            if np.linalg.norm(l - ref) <= seuil: break
            n += 1
        return n
    bandes_x = [(int(w * .05), int(w * .18)), (int(w * .82), int(w * .95))]
    k_bas = max(compter([a[h - 1 - k, x0:x1].mean(0) for k in range(int(h * maxi))], a[int(h * .93), x0:x1].mean(0)) for x0, x1 in bandes_x)
    k_haut = max(compter([a[k, x0:x1].mean(0) for k in range(int(h * maxi))], a[int(h * .07), x0:x1].mean(0)) for x0, x1 in bandes_x)
    y0, y1 = int(h * .3), int(h * .7)
    k_g = compter([a[y0:y1, k].mean(0) for k in range(int(w * maxi))], a[y0:y1, int(w * .03)].mean(0))
    k_d = compter([a[y0:y1, w - 1 - k].mean(0) for k in range(int(w * maxi))], a[y0:y1, w - 1 - int(w * .03)].mean(0))
    if not (k_bas or k_haut or k_g or k_d):
        return face
    return cv2.resize(face[k_haut:h - k_bas, k_g:w - k_d], (w, h), interpolation=cv2.INTER_LANCZOS4)

def jpeg(arr, qualite=86):
    tampon = io.BytesIO()
    Image.fromarray(arr).save(tampon, 'JPEG', quality=qualite, optimize=True, progressive=False)
    return tampon.getvalue()

def couleur_facade(face):
    h, w = face.shape[:2]
    bande = face[int(h * .45):int(h * .6), int(w * .008):int(w * .025)].reshape(-1, 3)
    return tuple(np.median(bande, axis=0) / 255)

def modele(cle, config_caisson, donnees):
    f = donnees['faces'][cle]
    face = rogner_bords(redresser(f['photo'], f['coins'], TEX_L, TEX_H))
    octets_face = jpeg(face)
    apercu = Image.fromarray(face); apercu.thumbnail((1400, 1400))
    apercu.save(os.path.join(SORTIE_TEX, f'face-{cle}-v3.webp'), 'WEBP', quality=82, method=6)
    couleur = couleur_facade(face)
    faces_caisson = caisson_par_face(config_caisson)

    s = Scene()
    m_face = s.materiau('facade-photo', texture=s.image(octets_face), rugosite=0.55)
    m_tranche = s.materiau('facade', lineaire(couleur), rugosite=0.5)
    m_noir = s.materiau('noir', lineaire((0.07, 0.07, 0.07)), rugosite=0.6, double=True)
    materiaux = {}
    def mat(nom_couleur):
        if nom_couleur not in materiaux:
            materiaux[nom_couleur] = s.materiau(f'caisson-{nom_couleur}', lineaire(teinte(nom_couleur, couleur)), rugosite=0.5)
        return materiaux[nom_couleur]

    W, H, D, e = LARGEUR, HAUTEUR, PROFONDEUR, EPAISSEUR_FACADE
    yc = PIEDS + H / 2
    # Façade : plaque épaisse aux bords arrondis, photo sur le devant
    plaque = boite_arrondie((0, yc, D / 2 - e / 2), (W, H, e), RAYON_FACADE)
    s.maillage('facade', [
        (*plaque['avant'], m_face),
        (*fusion([plaque[n] for n in ('arriere', 'gauche', 'droite', 'dessus', 'dessous')]), m_tranche),
    ])
    # Relief de la façade : cadre surélevé (l'étiquette paraît en retrait) et trapèze en avant
    z0 = D / 2
    mu, mv = RAYON_FACADE / W, RAYON_FACADE / H
    x_de = lambda u: -W / 2 + u * W
    y_de = lambda v: yc + H / 2 - v * H
    uv_de = lambda x, y: ((x + W / 2) / W, (yc + H / 2 - y) / H)
    # Trapèze du bas, en avant, échancré en arc autour de l'évent (comme sur la pièce) :
    # deux moitiés en miroir, chacune triangulée depuis son coin bas (forme étoilée).
    m_flanc = s.materiau('facade-flanc', lineaire(tuple(c * 0.8 for c in couleur)), rugosite=0.6)
    avants, flancs = [], []
    (u_hg, v_h), (u_hd, _), (u_bd, _), (u_bg, _) = TRAPEZE
    xc, yc_evt = x_de(EVENT['u']), y_de(EVENT['v'])
    r = ECHANCRURE
    dy = yc_evt - y_de(v_h)
    dx = math.sqrt(max(r * r - dy * dy, 0))
    a0 = math.atan2(-dy, -dx)          # point de l'arc sur le bord haut, côté gauche
    arc = [(xc + r * math.cos(t), yc_evt + r * math.sin(t))
           for t in np.linspace(a0, -math.pi / 2, 10)]
    y_bas = y_de(1 - mv)
    gauche = [(x_de(u_bg), y_bas), (x_de(u_hg), y_de(v_h))] + arc + [(xc, y_bas)]
    droite = [(-x, y) for x, y in gauche]
    for contour in (gauche, droite):
        a, f = prisme(contour, z0, z0 + RELIEF_TRAPEZE, uv_de); avants.append(a); flancs.append(f)
    s.maillage('facade-relief', [(*fusion(avants), m_face), (*fusion(flancs), m_flanc)])
    # Caisson, couleur réglable face par face
    # Caisson à fleur de la façade : même largeur, même hauteur, même arrondi
    lc, hc, pc = W, H, D - e
    caisson = boite_arrondie((0, yc, -D / 2 + pc / 2), (lc, hc, pc), RAYON_FACADE)
    groupes = {}
    for nom_face, cle_face in (('dessus', 'dessus'), ('gauche', 'cotes'), ('droite', 'cotes'), ('dessous', 'dessous'), ('avant', 'cotes')):
        groupes.setdefault(faces_caisson[cle_face], []).append(caisson[nom_face])
    prims = [(*fusion(morceaux), mat(nom)) for nom, morceaux in groupes.items()]
    # Dos : photo de cette pièce si elle existe, sinon photo d'un dos de même couleur
    dos = donnees.get('dos', {}).get(cle) or donnees.get('dos_par_couleur', {}).get(faces_caisson['dos'])
    if dos:
        t_dos = s.image(jpeg(rogner_bords(redresser(dos['photo'], dos['coins'], 1024, round(1024 * HAUTEUR / LARGEUR))), 82))
        prims.append((*caisson['arriere'], s.materiau('dos-photo', texture=t_dos, rugosite=0.5)))
    else:
        prims.append((*caisson['arriere'], mat(faces_caisson['dos'])))
    s.maillage('caisson', prims)
    # Module de réglages sur le dessus, d'après les photos (NBP-32, NBP-59) : platine noire
    # 80 × 26 mm, trois boutons moletés noirs à liseré alu ; vus de face : basses (petit),
    # aigus (moyen), volume (gros, 19 mm) de gauche à droite.
    haut = PIEDS + H / 2 + hc / 2
    zr = -D / 2 + pc / 2
    m_platine = s.materiau('platine', lineaire((0.035, 0.035, 0.038)), rugosite=0.45, metal=0.3)
    m_bouton = s.materiau('bouton', lineaire((0.05, 0.05, 0.055)), rugosite=0.32, metal=0.7)
    m_alu = s.materiau('alu', lineaire((0.80, 0.80, 0.82)), rugosite=0.22, metal=1.0)
    m_repere = s.materiau('repere', lineaire((0.92, 0.92, 0.92)), rugosite=0.4)
    platine = boite_arrondie((0, haut + 0.00125, zr), (0.080, 0.0025, 0.026), 0.003)
    corps, alus, reperes = [], [], []
    y0 = haut + 0.0025
    for x, d, h in ((-0.0166, 0.0136, 0.0095), (0.0007, 0.0145, 0.010), (0.0185, 0.019, 0.011)):
        r = d / 2
        corps.append(molette(x, y0, zr, r, h - 0.0016))
        alus.append(cylindre(x, y0 + h - 0.0016, zr, r * 0.985, 0.0012, seg=48))
        corps.append(cylindre(x, y0 + h - 0.0004, zr, r * 0.90, 0.0004, seg=48))
        reperes.append(face_boite((x, y0 + h + 0.00005, zr + r * 0.55), (0.0008, 0.0001, r * 0.6), 'dessus'))
    pieds = [cylindre(sx * (W / 2 - 0.04), 0, -D / 2 + pc / 2 + sz * (pc / 2 - 0.04), 0.012, PIEDS)
             for sx in (-1, 1) for sz in (-1, 1)]
    def groupe(morceaux, mat):
        pos, nor, ind = [], [], []
        for p, n, _uv, i in morceaux:
            base = len(pos); pos += p; nor += n; ind += [base + k for k in i]
        return (pos, nor, None, ind, mat)
    s.maillage('reglages', [
        (*fusion(list(platine.values())), m_platine),
        groupe(corps, m_bouton), groupe(alus, m_alu), groupe(reperes, m_repere),
    ])
    s.maillage('pieds', [groupe(pieds, m_noir)])
    chemin = os.path.join(SORTIE_GLB, f'{cle}-{VERSION}.glb')
    s.ecrire(chemin)
    return chemin, os.path.getsize(chemin)

FACES_TOUTES = ('avant', 'arriere', 'gauche', 'droite', 'dessus', 'dessous')

def molette(cx, cy, cz, r, h, stries=40):
    """Bouton moleté : cylindre vertical à stries (rayon alterné), sans dessus."""
    pos, nor, ind = [], [], []
    n = stries * 2
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        rr = r if k % 2 == 0 else r * 0.93
        x, z = math.cos(a), math.sin(a)
        pos += [(cx + rr * x, cy, cz + rr * z), (cx + rr * x, cy + h, cz + rr * z)]
        nor += [(x, 0, z), (x, 0, z)]
    for k in range(n):
        a, b = 2 * k, 2 * k + 2
        ind += [a, a + 1, b, b, a + 1, b + 1]
    return pos, nor, None, ind

if __name__ == '__main__':
    os.makedirs(SORTIE_TEX, exist_ok=True); os.makedirs(SORTIE_GLB, exist_ok=True)
    donnees = json.load(open(os.path.join(os.path.dirname(__file__), 'pieces-photos.json')))
    REF_LARGEUR['shooting'] = donnees.get('referenceLargeur')
    catalogue = json.load(open(os.path.join(RACINE, 'pieces.json')))
    for piece in catalogue['pieces']:
        cle = f"{piece['couleur']}-{piece['version'].replace('-', '')}"
        if cle not in donnees['faces']:
            continue  # pas encore de photo de façade repérée
        chemin, taille = modele(cle, piece['caisson'], donnees)
        print(f'{os.path.relpath(chemin, RACINE)}  {taille // 1024} Ko')
