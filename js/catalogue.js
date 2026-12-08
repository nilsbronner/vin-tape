// Catalogue des 24 pièces : galerie horizontale, statut, réservation.
import {
  estDisponible, numeroAffiche, nomCouleur, nomEtiquette, nomCaisson, couleurHex, resume, aUnVisuel, aUn3D,
} from './donnees.js';
import { creer, typo } from './contenu.js';
import { choisir, surChoix } from './selection.js';

const LIEN_VALIDE = /^https:\/\/\S+$/;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Réglages de vente (contenu.json) : fixés une fois au démarrage.
const vente = { ouverte: false, email: '', sujet: '' };
export function configurerVente(contenu) {
  vente.ouverte = contenu.venteOuverte === true;
  vente.email = EMAIL.test(contenu.appel?.contactEmail || '') ? contenu.appel.contactEmail : '';
  vente.sujet = contenu.catalogue?.sujetPrevenu || '';
}

// Bouton d'une pièce :
// - « Vendue » si la pièce est vendue ;
// - « Acheter — 850 € TTC » seulement si la vente est ouverte ET le lien Stripe rempli ;
// - sinon « Commander cette pièce » (e-mail au contact avec le numéro, ou section contact).
export function boutonReserver(piece, textes, { description = '' } = {}) {
  if (!estDisponible(piece)) {
    const span = creer('span', 'bouton', textes.vendue);
    span.setAttribute('aria-disabled', 'true');
    return span;
  }
  const detail = `n° ${numeroAffiche(piece)}${description ? `, ${description}` : ''}`;
  if (vente.ouverte && LIEN_VALIDE.test(piece.lienPaiement || '')) {
    const a = creer('a', 'bouton', textes.acheter);
    a.href = piece.lienPaiement;
    a.rel = 'noopener';
    a.setAttribute('aria-label', typo(`${textes.acheter} : ${detail}`));
    return a;
  }
  const a = creer('a', 'bouton bouton--contour bouton--prevenir', textes.etrePrevenu);
  a.href = vente.email
    ? `mailto:${vente.email}?subject=${encodeURIComponent(`${vente.sujet} (n° ${numeroAffiche(piece)})`)}`
    : '#reserver';
  a.setAttribute('aria-label', typo(`${textes.etrePrevenu} : ${detail}`));
  return a;
}

function carte(piece, index, { catalogue, textes, ouvrirFiche }) {
  const dispo = estDisponible(piece);
  const li = creer('li', `carte revele${dispo ? '' : ' carte--vendue'}`);
  li.style.setProperty('--i', index % 4);
  li.style.setProperty('--facade', couleurHex(catalogue, piece));
  li.dataset.numero = piece.numero;

  const article = creer('article', 'carte__article');
  const idTitre = `carte-${piece.numero}`;
  article.setAttribute('aria-labelledby', idTitre);

  const visuel = creer('div', 'carte__visuel');
  if (aUnVisuel(piece)) {
    const img = document.createElement('img');
    img.src = piece.images.packshot;
    img.alt = `Enceinte Vin’tape n° ${numeroAffiche(piece)} : ${resume(catalogue, piece)}`;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.width = 897;
    img.height = 690;
    visuel.append(img);
  } else {
    visuel.classList.add('carte__visuel--vide');
    visuel.append(creer('span', 'carte__a-venir', textes.photoAVenir));
  }
  if (!dispo) visuel.append(creer('span', 'carte__tampon', textes.vendue));
  // Le visuel ouvre la fiche de la pièce
  const ouvrir = creer('button', 'carte__ouvrir');
  ouvrir.type = 'button';
  ouvrir.setAttribute('aria-label', typo(`${textes.voirFiche} : pièce n° ${numeroAffiche(piece)}, ${resume(catalogue, piece)}`));
  ouvrir.append(visuel);
  ouvrir.addEventListener('click', () => ouvrirFiche?.(piece));

  const corps = creer('div', 'carte__corps');
  const titre = creer('h3', 'carte__titre');
  titre.id = idTitre;
  titre.append('N° ', numeroAffiche(piece), creer('span', null, '/24'));
  const entete = creer('div', 'carte__entete');
  entete.append(titre);
  if (piece.format) entete.append(creer('p', 'carte__format', piece.format));

  const statut = creer('p', `carte__statut carte__statut--${dispo ? 'dispo' : 'vendue'}`, dispo ? textes.disponible : textes.vendue);

  const details = creer('ul', 'carte__details');
  const ligneCouleur = creer('li', 'pastille');
  const rond = creer('span', 'pastille__rond');
  rond.setAttribute('aria-hidden', 'true');
  ligneCouleur.append(rond, creer('span', null, nomCouleur(catalogue, piece)));
  details.append(ligneCouleur, creer('li', null, `Étiquette ${nomEtiquette(catalogue, piece)}`));
  if (nomCaisson(catalogue, piece)) details.append(creer('li', null, nomCaisson(catalogue, piece)));

  const actions = creer('div', 'carte__actions');
  actions.append(boutonReserver(piece, textes, { description: resume(catalogue, piece) }));
  if (dispo && aUn3D(piece)) {
    const voir = creer('button', 'bouton bouton--contour bouton--petit', textes.voir3d);
    voir.type = 'button';
    voir.setAttribute('aria-label', typo(`${textes.voir3d} : pièce n° ${numeroAffiche(piece)}`));
    voir.addEventListener('click', () => {
      choisir(piece, 'catalogue');
      document.getElementById('chez-moi')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    actions.append(voir);
  }

  corps.append(entete, statut, details, actions);
  article.append(ouvrir, corps);
  li.append(article);
  return li;
}

export function initCatalogue({ contenu, pieces, catalogue, ouvrirFiche }) {
  const piste = document.querySelector('[data-catalogue]');
  if (!piste) return;
  const textes = contenu.catalogue;

  const fragment = document.createDocumentFragment();
  pieces.forEach((piece, i) => fragment.append(carte(piece, i, { catalogue, textes, ouvrirFiche })));
  piste.textContent = '';
  piste.append(fragment);

  const prec = document.querySelector('[data-cat-prec]');
  const suiv = document.querySelector('[data-cat-suiv]');
  const progression = document.querySelector('[data-cat-progression]');
  const pas = () => (piste.querySelector('.carte')?.getBoundingClientRect().width || 300) + 16;
  prec?.addEventListener('click', () => piste.scrollBy({ left: -pas() * 2, behavior: 'smooth' }));
  suiv?.addEventListener('click', () => piste.scrollBy({ left: pas() * 2, behavior: 'smooth' }));

  let enAttente = false;
  const maj = () => {
    enAttente = false;
    const max = piste.scrollWidth - piste.clientWidth;
    const ratio = max > 0 ? piste.scrollLeft / max : 0;
    if (progression) progression.style.transform = `scaleX(${Math.max(0.04, ratio)})`;
    if (prec) prec.disabled = piste.scrollLeft <= 2;
    if (suiv) suiv.disabled = piste.scrollLeft >= max - 2;
  };
  piste.addEventListener('scroll', () => { if (!enAttente) { enAttente = true; requestAnimationFrame(maj); } }, { passive: true });
  window.addEventListener('resize', maj);
  maj();

  surChoix((piece) => {
    piste.querySelectorAll('.carte').forEach((c) => c.classList.toggle('est-choisie', Number(c.dataset.numero) === piece.numero));
  });

  // Appel à l'action final : réserver la pièce sélectionnée
  const actionsAppel = document.querySelector('[data-appel-actions]');
  if (actionsAppel) {
    const emplacement = creer('div', 'appel__selection');
    actionsAppel.append(emplacement);
    surChoix((piece) => {
      emplacement.textContent = '';
      if (estDisponible(piece)) {
        emplacement.append(boutonReserver(piece, textes, { description: resume(catalogue, piece) }));
      }
    });
  }

  const premiere = pieces.find((p) => estDisponible(p) && aUn3D(p)) || pieces.find(estDisponible) || pieces[0];
  if (premiere) choisir(premiere, 'defaut');
}
