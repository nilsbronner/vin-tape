# Vin'tape

Site one-page de **Vin'tape**, première édition de 24 enceintes-cassettes uniques, œuvre de l'artiste plasticien EAZ.

Site 100 % statique : HTML, CSS et JavaScript vanilla, sans build ni dépendance. Vercel le déploie tel quel.

## Lancer en local

```bash
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000. Un serveur est nécessaire car le site charge `contenu.json` et `pieces.json` ; ouvrir `index.html` en double-cliquant ne marche pas.

## Modifier les textes

Tous les textes sont dans **`contenu.json`** : accroche, histoire, savoir-faire, fiche technique, avis, contact, pied de page, pages légales.

- `[À REMPLIR]` : texte manquant. `[À VALIDER]` : info à confirmer. Les deux s'affichent en surbrillance jaune sur le site tant qu'ils sont là.
- **Accroche** : un seul champ, `"accroche"`. Pour en changer, y copier l'une des phrases de `"accrochesPossibles"` (et la recopier aussi dans `index.html` : dans le hero, où elle est écrite en dur pour un affichage immédiat, et dans `og:description`).
- **Origine** : `"savoirFaire.origine"` et la ligne « Origine » de la fiche technique. « Made in France » validé le 4 décembre 2026 (dernière transformation en France ; ampli et connectique importés) : il figure dans l'origine, la fiche technique, le bandeau et les engagements.
- **Phrase d'ouverture de « L'idée »** : `"idee.phraseOuverture.version"` vaut `"question"` ou `"affirmation"`.
- **Vraies dimensions et poids** : voir « Fiche d'une pièce et vraies photos » plus bas.
- **Repères de la section « L'idée »** : `"idee.facade.reperes"` (positions en % sur la photo de façade).
- **Portrait** : `"histoire.portrait.src"` (par exemple `/assets/img/portrait-eaz-v1.webp`).
- **Avis vidéo** : `"video"` et `"poster"` de chaque avis (chemins vers des fichiers du dépôt).
- **Contact** : `"appel.contactEmail"`. Dès qu'il s'agit d'une vraie adresse, il devient un lien mailto.
- **Réseaux** : `"piedDePage.reseaux"`. Un réseau dont l'URL est vide n'est pas affiché.

Les balises du `<head>` de `index.html` (titre, description, Open Graph) sont à modifier à la main si l'accroche change.

## Compte à rebours du lancement

Dans le hero, sous le bouton : « Précommande disponible pour réserver », un compte à rebours, et « Lancement des commandes définitives le 1er décembre ». Tout se règle dans `contenu.json` → `"lancement"` :

- `date` : moment du lancement, avec le fuseau (`"2026-12-01T00:00:00+01:00"` = 1er décembre à minuit, heure de Paris) ;
- `titre`, `texte` : les deux phrases ;
- `ouvert` : la phrase affichée à la place du compte à rebours une fois la date passée.

## Changer le statut d'une pièce

Voir « Après une vente : passer la pièce en « vendue » » plus bas.

Les 24 pièces ont été identifiées sur les photos du 6 novembre : 8 couleurs (menthe, sauge, orange, vert, bleu, rouge, violet, jaune) × 3 versions (`"chrome"` caisson blanc, `"alga"` étiquette Super Colour caisson noir, `"low-noise"` caisson assorti). Format, étiquette (`marque`) et caisson viennent des photos. **La numérotation reste provisoire** : corriger `numero` avant le lancement.

## Vérifier les données avant de publier

```bash
python3 outils/valider.py
```

Le script contrôle `pieces.json` sans rien modifier : 24 pièces, numéros uniques de 1 à 24, couleurs et versions connues, statut `disponible` ou `vendue`, `lienPaiement` vide ou en `https://`, fichiers d'images et de modèles présents. Il signale aussi les formats manquants, les pièces sans lien Stripe et les dimensions non renseignées. À lancer après chaque modification de `pieces.json`, en particulier quand la vraie numérotation arrive.

## Fiche d'une pièce et vraies photos

Un clic sur une pièce du catalogue ouvre sa fiche : galerie (photos du shooting en 3/4, face et dos d'abord, puis les autres photos, puis le rendu 3D), étiquette, caisson, format, dimensions, poids, prix, réservation et accès à la 3D. Chaque fiche a un lien direct partageable : `https://…/#piece-07`.

Les vraies photos sont dans le champ `"photos"` de chaque pièce (`pieces.json`) :

```json
"photos": [
  { "src": "/assets/pieces/photos/rouge-alga-face-v1.webp", "alt": "Photo de face" }
]
```

Pour en ajouter : original dans `/originals/`, puis `python3 outils/optimiser_photos.py --dossier assets/pieces/photos originals/IMG_1234.jpg`, puis ajouter la ligne dans `"photos"`. Les photos de face et de dos actuelles sont recadrées depuis les photos du 6 novembre par `outils/extraire_photos.py`.

**Dimensions et poids** : `contenu.json` → `"ficheTechnique.dimensionsMm"` (412 × 235 × 200 mm) et `"ficheTechnique.poidsKg"` (6,3). Ils remplissent la fiche technique et les fiches des pièces. Les modèles 3D `-v10.glb` sont construits à cette taille réelle (échelle 1, indispensable pour Scene Viewer sur Android) à partir des photos de face et de dos du shooting ; les `-v5` restent dans le dépôt en secours. Les 235 mm sont la hauteur pieds compris, sans les boutons du dessus (+ 20 mm), d'après la mesure des photos de face. Une valeur à confirmer porte `"<champ>ATrouver": true` et s'affiche avec [À VALIDER].

## Photos du shooting (24 novembre 2026)

- Originaux : `assets/photos-shooting/NBP-xx.jpg`, **jamais commités** (ignorés par git).
- `photos.json` (racine) : une entrée par photo (`nbp`, `type`, `pieceId` ou `null`, `aValider`, `alt` en français). `"publier": false` exclut une photo (ex. NBP-59, où une marque de composant est lisible). `selection` choisit le hero, le portrait, la galerie « Détails », la livraison et la réserve du calendrier de l'Avent.
- Générer les WebP (640 / 1280 / 2048 px, sans agrandissement) dans `/img/shooting/` :

```bash
python3 outils/pipeline_shooting.py
```

**Fond blanc** : les photos produit (3/4, face, dos) et de livraison sont détourées (`"detoure": true` dans `photos.json`) : `python3 outils/detourer.py` calcule les masques (rembg), puis `pipeline_shooting.py` compose l'objet sur fond blanc avec une ombre douce. Les bandes sombres au bord des façades 3D sont retirées automatiquement par `generer_modeles.py`.

Pour passer aux **exports HD** (relancer aussi `detourer.py`), remplacer les JPEG sous les mêmes noms et relancer la commande : les noms des WebP ne changent pas, et `/img/` n'est pas en cache long, donc rien d'autre à modifier.

**Plans serrés** : un recadrage se déclare dans `photos.json` avec `"cle"` (ex. `"60-vis"`) et `"recadrage": {"source": 60, "zone": [x0, y0, x1, y1]}` (fractions de la photo, donc valables pour les exports HD) ; le même script le génère.

Une photo s'affiche dans la fiche d'une pièce si son `pieceId` correspond à l'`id` de la pièce et que son type est `produit-3-4`, `face` ou `arriere`.

## Livraison et paiement

Textes dans `contenu.json` → `"livraison"` : une ligne par sujet (prix, paiement, expédition, emballage, transporteur, frais). Frais : **53 € TTC en France**, rappelés sur chaque fiche (`fichePiece.livraisonValeur`). Rien n'est affirmé pour l'étranger tant que ce n'est pas fixé.

La page `/livraison-retours` (`livraison-retours.html`, textes dans `legal.livraisonRetours`) détaille expédition, transporteur, frais et retours ; elle est liée dans le pied de page avec les mentions légales et les CGV. Les passages [À COMPLÉTER] attendent les informations du vendeur.

**Photos du carton** : ce sont les photos du shooting NBP-75 et NBP-81, référencées par `"nbp"` dans `"livraison.photos"` (voir « Photos du shooting »). Pour une autre photo, mettre son numéro `nbp`, ou un chemin `src` produit par `outils/optimiser_photos.py`.

## Vidéos (démo et artiste)

Deux emplacements dans `contenu.json` → `"videos"` : `"videoDemo"` (sous « L'idée ») et `"videoArtiste"` (dans « L'artiste »).

```json
"videoDemo": { "titre": "Écoute-la jouer", "url": "https://vimeo.com/123456789", "vignette": "/assets/img/video-demo-v1.webp", "alt": "…" }
```

- `url` : lien Vimeo (`https://vimeo.com/123456789`, ou `https://vimeo.com/123456789/abcdef` pour une vidéo non répertoriée). Vide = emplacement « Vidéo à venir ».
- `vignette` : image **locale** affichée avant le clic (capture de la vidéo passée par `outils/optimiser_photos.py`). Sans vignette, un fond sombre avec le bouton lecture.
- Tant que le visiteur ne clique pas, aucune connexion à Vimeo : pas de cookie, pas d'appel externe. Au clic, le lecteur Vimeo se charge avec `dnt=1` (« ne pas suivre »). La politique de sécurité (`vercel.json`) n'autorise que `player.vimeo.com` en cadre.
- Dans Vimeo, autoriser l'intégration de la vidéo sur le domaine du site (Paramètres de la vidéo → Intégration).

## Pinterest et partage

- **Épingles** : une image verticale 1000 × 1500 par pièce (fond beige, pièce centrée, « Vin'tape · N° xx »), dans `assets/epingles/`. À régénérer après tout changement de numérotation ou de packshot :

```bash
python3 outils/generer_epingles.py
```

  En épinglant, mettre comme lien la fiche de la pièce : `https://<adresse du site>/#piece-07`.
- **Vérification du domaine** : dans `index.html`, remplacer `[À REMPLIR]` dans `<meta name="p:domain_verify" …>` par le code donné par Pinterest (Paramètres → Comptes revendiqués → Site web).
- **Image de partage** (Open Graph, Twitter) : `assets/img/og-v4.png`, 1200 × 630.

## Ajouter une boutique (section « Où le voir »)

La section « Où le voir » s'affiche après le catalogue dès que **`boutiques.json`** contient au moins une boutique. Tant que la liste est vide, elle reste invisible.

Ajouter un objet dans la liste `"boutiques"` :

```json
{
  "boutiques": [
    {
      "nom": "Nom de la boutique",
      "ville": "Strasbourg",
      "adresse": "12 rue Exemple\n67000 Strasbourg",
      "lien": "https://site-de-la-boutique.fr",
      "logo": "/assets/boutiques/nom-de-la-boutique-v1.webp",
      "statut": "en vente",
      "datesDebut": "2026-12-02"
    }
  ]
}
```

| Champ | Obligatoire | Règle |
| --- | --- | --- |
| `nom` | oui | Nom affiché |
| `statut` | oui | `"expose"` (badge « Exposé ici ») ou `"en vente"` (badge « En vente ici ») ; toute autre valeur masque la boutique |
| `ville`, `adresse` | non | `\n` dans l'adresse = retour à la ligne |
| `lien` | non | Doit commencer par `https://` ; s'ouvre dans un nouvel onglet |
| `logo` | non | Fichier **du site** uniquement, dans `/assets/boutiques/` (WebP ou PNG carré, environ 128 px, moins de 50 Ko). Un logo hébergé ailleurs est ignoré. Sans logo, l'initiale s'affiche |
| `datesDebut` | non | Format `AAAA-MM-JJ`, affiché « Depuis le 2 décembre 2026 » |

Les textes de la section (titre, intro, badges) sont dans `contenu.json` → `"ouLeVoir"`. Les numéros de piste (B1, B2…) se recalculent seuls selon les sections visibles.

## Paiement : un lien Stripe par pièce

Chaque pièce a son propre **Payment Link** Stripe, collé dans `"lienPaiement"` de `pieces.json`. Il n'y a aucune clé Stripe dans le dépôt, et il ne doit jamais y en avoir : le site se contente d'envoyer vers la page de paiement hébergée par Stripe.

Créer le lien dans le tableau de bord Stripe (Liens de paiement → Nouveau) :

1. Produit : « Vin'tape n° 07 » (un produit par pièce), prix 850 € TTC.
2. Dans les options du lien, **limiter le nombre de paiements à 1** (« Limit the number of payments » / « Limiter le nombre de paiements »). Après le premier paiement, Stripe désactive le lien : une pièce unique ne peut pas être vendue deux fois.
3. Activer la collecte de l'adresse de livraison et du téléphone (nécessaires pour DHL ou UPS).
4. Copier l'URL (`https://buy.stripe.com/…`) dans la pièce :

```json
"lienPaiement": "https://buy.stripe.com/xxxxxxxx"
```

Le bouton « Acheter — 850 € TTC » n'apparaît que si **les deux** conditions sont réunies : `"venteOuverte": true` dans `contenu.json` **et** un lien rempli. Sinon la pièce affiche « Être prévenu de l'ouverture » (un e-mail vers `appel.contactEmail`, ou la section Réserver tant que l'adresse n'est pas renseignée). `python3 outils/valider.py` vérifie que chaque lien commence par `https://`.

### Après une vente : passer la pièce en « vendue »

Le site ne reçoit aucune notification de Stripe : la mise à jour est **manuelle**. Dès qu'un paiement arrive, dans `pieces.json`, passer la pièce en `"statut": "vendue"`, puis :

```bash
python3 outils/valider.py
git add pieces.json
git commit -m "Passe la pièce 07 en vendue"
git push origin main
```

Le compteur « x/24 disponibles », le catalogue (pièce grisée, tampon « Vendue ») et la fiche se mettent à jour au déploiement suivant. Le lien Stripe limité à un paiement protège entre-temps contre une double vente.

## Photos, visuels et modèles 3D

Chaque pièce a, dans `pieces.json` :
- `"images.packshot"` : le visuel détouré du catalogue et du hero (WebP transparent) ;
- `"modele3d"` : le modèle 3D (`.glb`) utilisé par « Chez toi, en vrai » et la réalité augmentée.

Ils sont fabriqués à partir des vraies photos par `outils/generer_modeles.py` (façade redressée et plaquée sur un caisson aux bonnes proportions). Les coins des façades et des dos sont dans `outils/pieces-photos.json` (photos du shooting `NBP-xx`, détectés automatiquement ; ils s'adaptent seuls aux exports HD). Pour ajouter une pièce : noter les 4 coins de sa façade dans ce fichier, l'ajouter à `PIECES` dans le script, puis :

```bash
python3 outils/generer_modeles.py
```

Les packshots (`packshot-<pièce>-v10.webp`) sont des rendus du modèle 3D : `node outils/packshots.js` avec un serveur local, puis `python3 outils/generer_epingles.py` (changer `VERSION` dans les deux scripts pour que le cache se renouvelle) (voir `assets/pieces/LISEZMOI.md`). Sans visuel, la carte affiche « Photo à venir ».

La réalité augmentée marche sur iPhone (Quick Look) et Android (Scene Viewer ou WebXR). Sur ordinateur, on fait tourner la pièce en 3D. La bibliothèque `assets/vendor/model-viewer-4.4.0.min.js` (Google, licence Apache 2.0) n'est chargée qu'à l'approche de la section.

## Publier

```bash
git add -A
git commit -m "Passe la pièce 07 en vendue"
git push origin main
```

Chaque push sur `main` déploie en production. Chaque branche ou pull request a sa propre URL de preview Vercel.

## Changer l'adresse du site

L'adresse est écrite à un seul endroit : `contenu.json` → `"urlSite"` (sans `/` final). Après l'avoir changée :

```bash
python3 outils/appliquer_domaine.py
```

Le script recopie l'adresse dans `index.html` (canonical, `og:url`, images de partage, données produit), régénère `sitemap.xml` et `robots.txt`. Elle pointe pour l'instant vers l'adresse Vercel de la branche `main`.

## À faire avant le lancement

```bash
python3 outils/valider.py
grep -rn "À REMPLIR\|À VALIDER\|À DÉFINIR\|À COMPLÉTER" contenu.json pieces.json index.html
```

- Vraie numérotation, dimensions et poids, puis `outils/generer_epingles.py`.
- Un Payment Link Stripe (limité à 1 paiement) par pièce.
- Textes [À REMPLIR] / [À VALIDER] / [À DÉFINIR] / [À COMPLÉTER] : origine, livraison hors France, pages légales (mentions légales, CGV, livraison et retours), pied de page, contact.
- Passer `"venteOuverte": true` dans `contenu.json` le jour de l'ouverture.
- Vérifier que l'offre Vercel permet un usage commercial (l'offre Hobby ne le permet pas).
- Adresse définitive (`urlSite`) et code de vérification Pinterest.
## Organisation du code

| Fichier | Rôle |
| --- | --- |
| `index.html` | Structure des 9 sections |
| `contenu.json`, `pieces.json`, `boutiques.json` | Textes, pièces, boutiques |
| `css/vintape.css` | Styles (mobile first) |
| `js/app.js` | Point d'entrée |
| `photos.json`, `img/shooting/` | Photos du shooting et leurs WebP |
| `js/photos.js` | Chargement de `photos.json`, images responsives (`srcset`) |
| `js/hero.js`, `js/idee.js`, `js/catalogue.js`, `js/fiche-piece.js`, `js/boutiques.js`, `js/videos.js`, `js/voir-en-3d.js` | Une section ou un module chacun |
| `outils/` | Scripts hors site : modèles 3D (`generer_modeles.py`, `packshots.js`), photos (`optimiser_photos.py`, `extraire_photos.py`, `pipeline_shooting.py`), contrôle (`valider.py`), épingles (`generer_epingles.py`), adresse (`appliquer_domaine.py`) |
| `js/contenu.js`, `js/sections.js` | Remplissage des textes |
| `assets/` | Polices, images. Cache d'un an : changer le nom d'un fichier (`-v2`) pour le remplacer |

Les fichiers CSS, JS et JSON ne sont pas en cache long : une modification est visible au rechargement.
