# Biscuiterie en ligne fait maison à Kénitra

Études et relevés de décembre 2026 pour une biscuiterie en ligne (cookies et biscuits, gamme classique et gamme healthy) produite dans un garage de 40 m². Pages HTML statiques, publiables avec GitHub Pages (branche `main`, dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil, verdict et prochaine étape |
| `maison.html` | Étude simple pour démarrer à la maison : 3 boxes, matériel à ≈ 4 000 DH, coût et prix des boîtes, boîtes à vendre par semaine, règles ONSSA, premier mois |
| `etude.html` | Étude de faisabilité de la version garage (≈ 78 000 DH) : marché, concurrence, gamme de 10 produits avec coûts, garage-laboratoire, réglementation, modèle économique, marketing, organisation, risques, plan sur 90 jours |
| `analyse-sans-gluten.html` | Première analyse : demande (diabète, maladie cœliaque), règles du « sans gluten », coût d'une boîte, plan de test sur 6 semaines |
| `concurrence.html` | 40 pâtisseries sur commande avec site web, Instagram, plateformes et note Google (liste filtrable) ; acteurs sans gluten / sans sucre à Kénitra, Rabat, Salé et Casablanca ; catalogue de chaque compte |
| `tendances.html` | Tendances par catégorie et 109 publications Instagram (liste filtrable) |
| `marche-local.html` | Signaux de demande dans les groupes Facebook, petits vendeurs en ligne, pâtissières recommandées, boutiques |
| `glovo.html` | 115 établissements Glovo des rayons Sucré et Boulangerie à Rabat et Casablanca (liste filtrable) |

Les données brutes (relevés des 14 et 15/12/2026) sont dans `data/*.csv`. Dans les tableaux, les noms, les @comptes et les sites web sont cliquables (Instagram, site, page Glovo, post).

Le projet de dark kitchen healthy (restaurant) a été mis de côté : ses pages restent dans l'historique Git (commit `453ee38`).

## Mettre à jour

Textes dans `src/*.md`, données dans `src/data.py` et `src/glovo.csv`. Puis :

```bash
pip install markdown
python3 src/build.py
```
