# sava-cyber.fr

Site vitrine des outils de cybersécurité SAVA. Fichiers statiques servis par [Caddy](https://caddyserver.com) sur Railway.
Chaque outil reste une application indépendante, publiée sur son propre sous-domaine :

| Adresse | Service Railway | Contenu |
|---|---|---|
| `sava-cyber.fr` (+ `www`) | ce dépôt | accueil, catalogue des outils, pages légales |
| `rempart.sava-cyber.fr` | projet `rempart` (inchangé) | l'application Rempart |
| `<outil>.sava-cyber.fr` | un service par outil | outils suivants |

Ce découpage n'oblige à modifier aucun outil (Rempart appelle `/api/...` à la racine de son domaine) : un outil qui tombe
n'emporte pas le site, et chaque outil garde son propre déploiement.

## Arborescence

```
site/                    ce qui est publié (servi tel quel dans /srv)
  index.html             accueil — GÉNÉRÉ, ne pas modifier à la main
  outils/rempart/        page de présentation de Rempart
  mentions-legales/  confidentialite/  404.html
  .well-known/security.txt  robots.txt  sitemap.xml
  assets/css/site.css    feuille de style unique
  assets/fonts/          IBM Plex Sans + Mono (OFL), hébergées ici
  assets/img/            marque.svg, favicon.svg — GÉNÉRÉS
outils-dev/
  index.source.html      source de l'accueil (contient {{PLAN}})
  plan_fort.py           calcule le plan du fort bastionné (shapely)
  assembler.py           insère le plan dans site/index.html
Caddyfile  Dockerfile  railway.toml
```

Pour modifier l'accueil : éditer `outils-dev/index.source.html`, puis :

```bash
pip install shapely
# logo et favicon (or sur bleu nuit) : voir marque() dans plan_fort.py, couleurs #D9AE3C / #0A1628
python outils-dev/assembler.py
```

Aperçu local : `python -m http.server -d site 8000` (sans les en-têtes de sécurité, qui viennent de Caddy).

## Ajouter un outil

1. Déployer l'outil sur Railway et lui attacher `<outil>.sava-cyber.fr`.
2. Dans `outils-dev/index.source.html`, passer sa ligne du registre de `outil-attente` à disponible (modèle : Rempart).
3. Dans `outils-dev/plan_fort.py`, dictionnaire `DOMAINES` : donner un lien au bastion (classe `b-app` pour le remplir).
4. Créer `site/outils/<outil>/index.html` (copier celle de Rempart), l'ajouter à `sitemap.xml`, puis lancer `assembler.py`.

## Sécurité du site lui-même

- Aucun JavaScript : la CSP refuse tout script (`default-src 'none'`). Aucun `style=""` ni `<style>` : tout est dans `site.css`.
- En-têtes : HSTS (avec sous-domaines), CSP, `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP/CORP,
  en-tête `Server` retiré. À contrôler après mise en ligne avec Rempart lui-même et [Mozilla Observatory](https://developer.mozilla.org/fr/observatory).
- `security.txt` (RFC 9116) : date `Expires` à repousser chaque année.

## Déploiement Railway

1. Pousser ce dossier dans un dépôt GitHub (ex. `hureseb-sudo/sava-cyber`).
2. Railway : nouveau projet → *Deploy from GitHub repo* ; le `Dockerfile` et `railway.toml` sont lus automatiquement
   (la construction échoue si le `Caddyfile` est invalide).
3. *Settings → Networking → Custom domain* : ajouter `sava-cyber.fr` et `www.sava-cyber.fr`.
4. Sur le service `rempart` : ajouter le domaine `rempart.sava-cyber.fr`.
5. Chez le bureau d'enregistrement du domaine, créer les enregistrements DNS indiqués par Railway pour chaque domaine
   (CNAME, ou ALIAS/CNAME aplati pour la racine `sava-cyber.fr`). Railway émet les certificats HTTPS tout seul.

## Avant l'ouverture publique

- [ ] Compléter les mentions légales : capital social, RCS ou RNE, numéro de TVA intracommunautaire.
- [ ] Créer la boîte `contact@sava-cyber.fr` (citée sur tout le site et dans `security.txt`).
- [ ] Confirmer que SAVA est bien un nom commercial de SOLHR (sinon changer l'éditeur).
- [ ] Rempart : fixer une durée de conservation des rapports et l'indiquer dans `confidentialite/` (aujourd'hui non bornée).
- [ ] Faire relire les pages légales.
