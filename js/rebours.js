// Compte à rebours jusqu'au lancement des commandes (contenu.json → lancement).
// lancement.date vide : le bloc devient une simple annonce (titre + texte).
import { creer, ecrire } from './contenu.js';

const deux = (n) => String(n).padStart(2, '0');

export function initRebours({ contenu }) {
  const bloc = document.querySelector('[data-rebours]');
  const compteur = bloc?.querySelector('[data-rebours-compteur]');
  const l = contenu.lancement;
  const cible = Date.parse(l?.date || '');
  if (!bloc || !compteur) return;
  // Sans date : simple annonce (titre + texte), sans compte à rebours.
  if (Number.isNaN(cible)) {
    if (!l?.titre) { bloc.remove(); return; }
    compteur.remove();
    bloc.classList.add('rebours--annonce');
    return;
  }

  compteur.hidden = false;
  // Cases jours / heures / minutes / secondes
  const cases = {};
  compteur.textContent = '';
  for (const cle of ['jours', 'heures', 'minutes', 'secondes']) {
    const c = creer('span', 'rebours__case');
    const v = creer('span', 'rebours__valeur', '00');
    c.append(v, creer('span', 'rebours__unite', l.unites[cle]));
    compteur.append(c);
    cases[cle] = v;
  }

  let minuteur = null;
  const maj = () => {
    const reste = cible - Date.now();
    if (reste <= 0) {
      clearInterval(minuteur);
      // Date passée mais vente pas encore ouverte : on n'annonce rien.
      if (contenu.venteOuverte !== true) { bloc.remove(); return; }
      compteur.remove();
      bloc.classList.add('rebours--ouvert');
      ecrire(bloc.querySelector('.rebours__titre'), l.ouvert);
      return;
    }
    const s = Math.floor(reste / 1000);
    const valeurs = { jours: Math.floor(s / 86400), heures: Math.floor(s / 3600) % 24, minutes: Math.floor(s / 60) % 60, secondes: s % 60 };
    for (const [k, v] of Object.entries(valeurs)) cases[k].textContent = k === 'jours' ? String(v) : deux(v);
    // Version lisible pour les lecteurs d'écran (sans annonce à chaque seconde)
    compteur.setAttribute('aria-label', `${valeurs.jours} jours, ${valeurs.heures} heures et ${valeurs.minutes} minutes avant le lancement`);
  };
  maj();
  minuteur = setInterval(maj, 1000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) maj(); });
}
