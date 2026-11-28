// Photos du shooting (photos.json) : chargement et balises <img> responsives.
const LARGEURS = [640, 1280, 2048];
let cache = null;

export async function chargerPhotos() {
  if (!cache) {
    cache = fetch('/photos.json', { cache: 'no-cache' })
      .then((r) => (r.ok ? r.json() : { photos: [], selection: {} }))
      .catch(() => ({ photos: [], selection: {} }));
  }
  return cache;
}

const publiee = (p) => p && p.publier !== false && Array.isArray(p.tailles) && p.tailles.length;
// cle : recadrage (ex. « 60-bobines ») ; sinon le numéro NBP sur 2 chiffres.
const cle = (p) => p.cle || String(p.nbp).padStart(2, '0');
const chemin = (p, w) => `/img/shooting/nbp-${cle(p)}-${w}.webp`;

// ref : numéro NBP (photo entière) ou clé de recadrage (« 60-vis »).
export function trouver(donnees, ref) {
  const ok = (p) => (typeof ref === 'string' ? p.cle === ref : p.nbp === ref && !p.cle);
  return (donnees.photos || []).find((p) => ok(p) && publiee(p)) || null;
}

// Photos d'une pièce, dans l'ordre : 3/4, face, arrière, ambiance, portrait.
const ORDRE = ['produit-3-4', 'face', 'arriere', 'detail-macro', 'ambiance', 'portrait-artiste'];
export function photosDePiece(donnees, pieceId) {
  return (donnees.photos || [])
    .filter((p) => p.pieceId === pieceId && !p.cle && publiee(p))
    .sort((a, b) => ORDRE.indexOf(a.type) - ORDRE.indexOf(b.type) || a.nbp - b.nbp);
}

export function attributsImage(p) {
  const tailles = p.tailles.filter((w) => LARGEURS.includes(w));
  const max = Math.max(...tailles);
  const largeurReelle = (w) => Math.min(w, p.largeur);
  return {
    src: chemin(p, tailles.includes(1280) ? 1280 : max),
    srcset: tailles.map((w) => `${chemin(p, w)} ${largeurReelle(w)}w`).join(', '),
    width: p.largeur,
    height: p.hauteur,
  };
}

export function imageShooting(p, { sizes = '100vw', eager = false, classe = '', alt } = {}) {
  const img = document.createElement('img');
  const a = attributsImage(p);
  img.src = a.src;
  img.srcset = a.srcset;
  img.sizes = sizes;
  img.width = a.width;
  img.height = a.height;
  img.alt = alt ?? p.alt ?? '';
  img.decoding = 'async';
  if (eager) img.fetchPriority = 'high'; else img.loading = 'lazy';
  if (classe) img.className = classe;
  return img;
}
