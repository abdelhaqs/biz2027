# Biscuiterie en ligne fait maison à Kénitra

Études et relevés de décembre 2026 pour une biscuiterie en ligne (cookies et biscuits, gamme classique et gamme healthy) produite à la maison. Pages HTML statiques, publiables avec GitHub Pages (branche `main`, dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Le plan : budget de départ, coût et prix des 3 boxes, boîtes à vendre par semaine, règles ONSSA, 6 premières semaines (graphiques) |
| `sans-gluten-sucre.html` | Sans gluten et sans sucre : demande, règles, prix des ingrédients, 525 articles relevés à Casablanca et Rabat, coût des 10 fiches (graphiques et listes filtrables) |
| `concurrence.html` | Concurrence : acteurs healthy de Kénitra, Rabat et Salé, 40 pâtisseries sur commande, Glovo Kénitra, Rabat et Casablanca (graphiques et listes filtrables) |
| `marche-local.html` | Marché local et tendances : demandes des habitants, produits qui font réagir sur Instagram, vendeurs avec Instagram ou Facebook à suivre |
| `fiches-techniques.html` | 10 fiches techniques sans gluten ou sans sucre, une par bloc repliable (bouton « Tout ouvrir / Tout fermer »). Chaque fiche est un fichier Markdown dans `data/fiches-techniques/` : pour la modifier, éditer ce fichier puis relancer `python3 src/build.py` |

**Avant de rendre le site public :** les pages n'affichent plus de numéros de téléphone, mais les fichiers `data/*.csv` en contiennent encore, ainsi que des noms de pâtissières à domicile. Les retirer ou les masquer d'abord.

Les données brutes (relevés des 14 et 15/12/2026) sont dans `data/*.csv`. Dans les tableaux, les noms, les @comptes et tous les liens sont cliquables (Instagram, Facebook, TikTok, YouTube, site, page Glovo, annuaires, post). Les correspondances non confirmées (« à vérifier ») sont surlignées en jaune : le compte trouvé peut être un homonyme.

Le projet de dark kitchen healthy (restaurant) a été mis de côté : ses pages restent dans l'historique Git (commit `453ee38`).

L'étude garage (biscuiterie dans un garage de 40 m²) a été retirée pour le moment : elle reste dans l'historique Git (commit `69eff2b`, fichiers `etude.html` et `src/biscuiterie.md`).

## Mettre à jour

Textes dans `src/*.md`, données dans `src/data.py`, `src/glovo.csv` et `src/feuilles/*.csv` (onglets ajoutés le 15/12 : réseaux et annonces, nouveaux vendeurs, TikTok, YouTube, sites web, articles sans gluten / sans sucre de Casablanca et Rabat). Puis :

```bash
pip install markdown
python3 src/build.py
```
