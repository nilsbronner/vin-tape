// Fiche technique réelle (contenu.json → ficheTechnique), partagée par la
// section « Fiche technique » et la fiche de chaque pièce.
const virgule = (n) => String(n).replace('.', ',');

export function texteDimensions(ft = {}) {
  const d = ft.dimensionsMm || {};
  return d.largeur && d.hauteur && d.profondeur
    ? `${d.largeur} × ${d.hauteur} × ${d.profondeur} mm (l × h × p)` : '';
}

export function textePoids(ft = {}) {
  return typeof ft.poidsKg === 'number' ? `${virgule(ft.poidsKg)} kg` : '';
}

// Lignes [libellé, valeur] dans l'ordre d'affichage. Une valeur absente
// s'affiche [À REMPLIR] ; une valeur marquée « …ATrouver » s'affiche [À VALIDER].
export function lignesFicheTechnique(ft = {}) {
  const l = ft.libelles || {};
  const valeur = (cle, texte) => {
    if (!texte) return '[À REMPLIR]';
    return ft[`${cle}ATrouver`] ? `${texte} [À VALIDER]` : texte;
  };
  return [
    ['dimensions', texteDimensions(ft)],
    ['poids', textePoids(ft)],
    ['puissance', ft.puissance],
    ['reponseFrequence', ft.reponseFrequence],
    ['hautParleurs', ft.hautParleurs],
    ['entrees', ft.entrees],
    ['reglages', ft.reglages],
    ['alimentation', ft.alimentation],
    ['faceArriere', ft.faceArriere],
    ['formats', ft.formats],
    ['versions', ft.versions],
    ['origine', ft.origine],
  ].map(([cle, texte]) => [l[cle] || cle, valeur(cle, texte)]);
}
