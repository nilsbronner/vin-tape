// Sections simples remplies depuis contenu.json : artiste,
// fiche technique, avis, contact, pied de page.
import { creer, contientMarqueur, ecrire } from './contenu.js';
import { lignesFicheTechnique } from './fiche-technique.js';
import { trouver, imageShooting } from './photos.js';

export function remplirPortrait(contenu, photos) {
  const figure = document.querySelector('[data-portrait]');
  if (!figure) return;
  const { src, alt, nbp } = contenu.histoire.portrait || {};
  figure.textContent = '';
  const shooting = nbp && trouver(photos, nbp);
  if (shooting) {
    figure.append(imageShooting(shooting, { sizes: '(min-width: 900px) 40vw, 92vw', alt }));
  } else if (src) {
    const img = document.createElement('img');
    img.src = src;
    img.alt = alt || '';
    img.loading = 'lazy';
    img.decoding = 'async';
    img.width = 800;
    img.height = 1000;
    figure.append(img);
  } else {
    const vide = creer('div', 'portrait-vide');
    vide.setAttribute('role', 'img');
    vide.setAttribute('aria-label', alt || 'Portrait à venir');
    vide.append(creer('span', 'portrait-vide__eaz', 'EAZ'), creer('span', 'portrait-vide__note', '[À REMPLIR] Portrait'));
    figure.append(vide);
  }
}

export function remplirFiche(contenu) {
  const dl = document.querySelector('[data-fiche]');
  if (!dl) return;
  dl.textContent = '';
  for (const [libelle, valeur] of lignesFicheTechnique(contenu.ficheTechnique)) {
    const bloc = creer('div', 'fiche__ligne');
    bloc.append(creer('dt', null, libelle), creer('dd', null, valeur));
    dl.append(bloc);
  }
}

export function remplirAvis(contenu) {
  const ul = document.querySelector('[data-avis]');
  if (!ul) return;
  ul.textContent = '';
  // Seuls les vrais avis s'affichent ; sans aucun, la section reste masquée.
  const vrais = contenu.avis.liste.filter((a) => a.texte && !contientMarqueur(a.texte) && !contientMarqueur(a.auteur || ''));
  ul.closest('section').hidden = !vrais.length;
  vrais.forEach((avis, i) => {
    const li = creer('li', 'avis__carte revele');
    li.style.setProperty('--i', i);
    if (avis.video) {
      const video = document.createElement('video');
      video.src = avis.video;
      video.controls = true;
      video.preload = 'none';
      video.playsInline = true;
      if (avis.poster) video.poster = avis.poster;
      video.setAttribute('aria-label', `Avis vidéo de ${avis.auteur}`);
      li.append(video);
    }
    const bq = creer('blockquote');
    bq.append(creer('p', null, avis.texte));
    li.append(bq, creer('p', 'avis__auteur', avis.auteur));
    ul.append(li);
  });
}

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function remplirContact(contenu) {
  const cible = document.querySelector('[data-contact]');
  if (!cible) return;
  const email = contenu.appel.contactEmail;
  cible.textContent = '';
  if (EMAIL.test(email)) {
    const a = creer('a', 'lien', email);
    a.href = `mailto:${email}`;
    cible.append(a);
  } else {
    ecrire(cible, email);
  }
}

export function remplirPied(contenu) {
  const liens = document.querySelector('[data-pied-liens]');
  const reseaux = document.querySelector('[data-pied-reseaux]');
  if (liens) {
    liens.textContent = '';
    for (const { texte, url } of contenu.piedDePage.liens || []) {
      const li = creer('li');
      const a = creer('a', 'lien', texte);
      a.href = url;
      li.append(a);
      liens.append(li);
    }
  }
  if (reseaux) {
    reseaux.textContent = '';
    for (const { nom, url } of contenu.piedDePage.reseaux || []) {
      if (!url || contientMarqueur(url)) continue;
      const li = creer('li');
      const a = creer('a', 'lien', nom);
      a.href = url;
      a.rel = 'noopener';
      li.append(a);
      reseaux.append(li);
    }
  }
}

export function remplirLivraison(contenu, donneesPhotos) {
  const l = contenu.livraison;
  const dl = document.querySelector('[data-livraison-liste]');
  const photos = document.querySelector('[data-livraison-photos]');
  if (!l || !dl) return;
  dl.textContent = '';
  for (const { libelle, valeur } of l.lignes || []) {
    const bloc = creer('div', 'fiche__ligne');
    bloc.append(creer('dt', null, libelle), creer('dd', null, valeur));
    dl.append(bloc);
  }
  if (!photos) return;
  photos.textContent = '';
  for (const { src, alt, nbp } of l.photos || []) {
    const figure = creer('figure', 'livraison__photo');
    const shooting = nbp && trouver(donneesPhotos, nbp);
    if (shooting) {
      figure.append(imageShooting(shooting, { sizes: '(min-width: 900px) 25vw, 46vw', alt }));
    } else if (src) {
      const img = document.createElement('img');
      img.src = src;
      img.alt = alt || '';
      img.loading = 'lazy';
      img.decoding = 'async';
      img.width = 1200;
      img.height = 900;
      figure.append(img);
    } else {
      figure.classList.add('livraison__photo--vide');
      figure.append(creer('span', 'a-remplir', '[À REMPLIR]'), creer('span', null, l.photoAVenir));
    }
    photos.append(figure);
  }
}

// Galerie « Détails » : gros plans du shooting (photos.json, selection.details).
export function remplirDetails(contenu, photos) {
  const cible = document.querySelector('[data-details]');
  const liste = document.querySelector('[data-details-liste]');
  const choix = (photos.selection?.details || []).map((n) => trouver(photos, n)).filter(Boolean);
  if (!cible || !liste) return;
  if (!choix.length) { cible.hidden = true; return; }
  liste.textContent = '';
  liste.setAttribute('aria-label', contenu.savoirFaire.detailsLegende || '');
  for (const p of choix) {
    const li = creer('li', 'details__photo');
    li.append(imageShooting(p, { sizes: '(min-width: 900px) 18vw, 60vw' }));
    liste.append(li);
  }
  cible.hidden = false;
}

// Bandeau du haut : infos clés pour l'achat (défilent une par une sur mobile).
export function remplirBandeau(contenu) {
  const ul = document.querySelector('[data-bandeau]');
  const elements = contenu.bandeau?.elements || [];
  if (!ul || !elements.length) { ul?.remove(); return; }
  ul.textContent = '';
  elements.forEach(({ texte, lien }, i) => {
    const li = creer('li', i === 0 ? 'est-active' : null);
    if (lien) { const a = creer('a', null, texte); a.href = lien; li.append(a); } else ecrire(li, texte);
    ul.append(li);
  });
  if (elements.length < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let i = 0;
  setInterval(() => {
    const items = ul.children;
    items[i].classList.remove('est-active');
    i = (i + 1) % items.length;
    items[i].classList.add('est-active');
  }, 4000);
}

// Engagements avant le pied de page.
export function remplirEngagements(contenu) {
  const ul = document.querySelector('[data-engagements-liste]');
  const liste = contenu.engagements?.liste || [];
  if (!ul) return;
  if (!liste.length) { ul.closest('section').hidden = true; return; }
  ul.textContent = '';
  for (const { titre, texte } of liste) {
    const li = creer('li', 'engagement');
    li.append(creer('h3', 'engagement__titre', titre), creer('p', 'engagement__texte', texte));
    ul.append(li);
  }
}
