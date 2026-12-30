# Site ABS Débouchage (absdebouchage.be)

Ce dépôt est PUBLIC. N'y écrire aucun mot de passe, aucune clé, aucun chiffre de publicité, aucune info privée sur le client ou ses contacts. Les notes privées vont dans les fichiers du projet Claude ou dans `CLAUDE.local.md` (ignoré par Git).

## Parler à l'utilisateur
- Toujours en français simple, réponses courtes, sans jargon.
- Petites corrections utiles : les faire et les publier directement.
- Demander un « go » avant : nouvelle page, prix, promesse, offre, texte légal, refonte.

## Le site
- Site statique FR + NL, généré par Python. Le code source est dans `src/`, le résultat dans `public/` (suivi par Git).
- Ne jamais modifier `public/` à la main : il est réécrit par `src/build.py`.
- `src/content.py` : textes, services, coordonnées. `src/local_data.py` : villes et guides. `src/build.py` : pages, tableau des prix (`PRICE_GRID`), interrupteurs.
- `src/assets/refonte.css` : styles à modifier (passe après `styles.css`). `src/assets/app.js` : formulaire, cookies, mesure, bouton d'appel. `fx.js` : effets.
- `functions/api/demande.js` : réception du formulaire (Cloudflare Pages). Mise en service : `CONFIGURATION-DEMANDES.md`.

## Commandes
```
python3 src/build.py                          # construit public/
node tests/api.test.mjs                       # attendu : 14 pass, 0 fail
python3 -m http.server 8765 -d public         # serveur local pour les tests
node tests/form.e2e.cjs                       # attendu : « Tout est vert » (demande Playwright)
SHOW_PRICES=0 python3 src/build.py            # construit sans aucun prix
```

## Publier
- Branche `refonte` = version test : https://refonte.abs-debouchage.pages.dev
- Branche `main` = site en ligne. Cloudflare Pages publie tout seul après un push.
1. Travailler sur `refonte`, construire, lancer les deux tests. Ne pas publier si un test échoue.
2. `git push origin refonte`, regarder le résultat.
3. `git push origin refonte:main`, puis vérifier que « Cloudflare Pages » est au vert et ouvrir le vrai site.
- La page peut montrer l'ancienne version pendant une ou deux minutes.
- `/assets/*` est en cache un an : une image modifiée doit changer de nom.
- `app.js`, `fx.js` et `styles.css` : cache de 10 minutes seulement. Avec un an, Cloudflare pouvait garder l'ancien script sous la nouvelle adresse juste après une mise en ligne (vu le 30/12/2026). Après chaque publication, vérifier que le vrai `app.js` en ligne contient le changement.

## Règles de contenu
- Ne rien inventer : ni prix, ni avis, ni chiffre, ni photo de chantier. Une photo de banque d'images n'est jamais présentée comme un travail d'ABS.
- Horaires : 7j/7, de 6h à 21h, jamais « 24h/24 ».
- Aucun délai chiffré, matériel, agrément ou assurance ajouté sans vérifier les notes privées du projet.
- Déplacement offert quand l'intervention est faite (50 € seulement si le client refuse le prix une fois le technicien sur place), garantie 6 mois, Bancontact ou cash.
- Prix à deux endroits, à changer ensemble : `price` dans `SERVICES` (`src/content.py`) et `PRICE_GRID` (`src/build.py`).
- Tout changement FR doit être fait aussi en NL.

## À vérifier après un changement visuel
- Téléphone 320, 360 et 390 px de large, puis ordinateur 1440 px.
- « Appeler maintenant » entier dans le premier écran sur les pages de service FR.
- Pas de défilement horizontal, aucune erreur dans la console.
- Le bandeau cookies ne recouvre jamais un bouton d'appel.
