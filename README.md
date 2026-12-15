# Biscuiterie en ligne fait maison à Kénitra

Études et relevés de décembre 2026 pour une biscuiterie en ligne (cookies et biscuits, gamme classique et gamme healthy) produite à la maison. Pages HTML statiques, publiables avec GitHub Pages (branche `main`, dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil, verdict et prochaine étape |
| `maison.html` | Étude simple pour démarrer à la maison : 3 boxes, matériel à ≈ 4 000 DH, coût et prix des boîtes, boîtes à vendre par semaine, règles ONSSA, premier mois |
| `analyse-patisserie-general.html` | Analyse générale : pourquoi la pâtisserie, tendance, concurrence sur Glovo à Kénitra, statut, plan de test sur 6 semaines |
| `analyse-sans-gluten.html` | Analyse sans gluten : maladie cœliaque, règle du zéro farine de blé, label, prix de la farine, modèle Pâtisserie Katia |
| `analyse-sans-sucre.html` | Analyse sans sucre : diabète, « sans sucre ajouté » plutôt que « pour diabétiques », coût et marge d'une boîte |
| `concurrence.html` | 40 pâtisseries sur commande avec site web, Instagram, plateformes et note Google (liste filtrable), puis leurs pages Facebook et autres fiches trouvées le 15/12 ; acteurs sans gluten / sans sucre à Kénitra, Rabat, Salé et Casablanca ; catalogue de chaque compte |
| `tendances.html` | Tendances par catégorie et 109 publications Instagram (liste filtrable) |
| `marche-local.html` | Signaux de demande dans les groupes Facebook, petits vendeurs en ligne, pâtissières recommandées, boutiques ; Instagram, Facebook et annonces de 63 vendeurs de Kénitra ; 46 nouveaux vendeurs (annuaires) ; comptes TikTok, chaînes YouTube et sites web healthy avec prix |
| `glovo.html` | 115 établissements Glovo des rayons Sucré et Boulangerie à Rabat et Casablanca (liste filtrable), avec leurs Instagram, Facebook et autres fiches |
| `sans-gluten-sucre-casa-rabat.html` | 525 articles sans gluten ou sans sucre relevés le 15/12 sur les sites de 10 enseignes de Casablanca et Rabat (liste filtrable), et les 138 enseignes vérifiées |
| `fiches-techniques.html` | Fiches techniques de 10 articles (5 sans gluten, 5 sans sucre ajouté) : ingrédients, méthode, cuisson, coût matière estimé, sources |

**Avant de rendre le site public :** certains tableaux contiennent des numéros de téléphone de vendeurs et des noms de personnes (pâtissières à domicile, membres de groupes Facebook). Les retirer ou les masquer d'abord.

Les données brutes (relevés des 14 et 15/12/2026) sont dans `data/*.csv`. Dans les tableaux, les noms, les @comptes et tous les liens sont cliquables (Instagram, Facebook, TikTok, YouTube, site, page Glovo, annuaires, post). Les correspondances non confirmées (« à vérifier ») sont surlignées en jaune : le compte trouvé peut être un homonyme.

Le projet de dark kitchen healthy (restaurant) a été mis de côté : ses pages restent dans l'historique Git (commit `453ee38`).

L'étude garage (biscuiterie dans un garage de 40 m²) a été retirée pour le moment : elle reste dans l'historique Git (commit `69eff2b`, fichiers `etude.html` et `src/biscuiterie.md`).

## Mettre à jour

Textes dans `src/*.md`, données dans `src/data.py`, `src/glovo.csv` et `src/feuilles/*.csv` (onglets ajoutés le 15/12 : réseaux et annonces, nouveaux vendeurs, TikTok, YouTube, sites web, articles sans gluten / sans sucre de Casablanca et Rabat). Puis :

```bash
pip install markdown
python3 src/build.py
```
