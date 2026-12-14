# Biscuiterie en ligne fait maison à Kénitra

Études et relevés de décembre 2026 pour une biscuiterie en ligne (cookies et biscuits, gamme classique et gamme healthy) produite dans un garage de 40 m². Pages HTML statiques, publiables avec GitHub Pages (branche `main`, dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil, verdict et prochaine étape |
| `etude.html` | Étude de faisabilité complète : marché, concurrence, gamme de 10 produits avec coûts, garage-laboratoire, réglementation, modèle économique, marketing, organisation, risques, plan sur 90 jours |
| `analyse-sans-gluten.html` | Première analyse : demande (diabète, maladie cœliaque), règles du « sans gluten », coût d'une boîte, plan de test sur 6 semaines |
| `concurrence.html` | Pâtisseries sur commande de Kénitra et leurs sites web ; acteurs sans gluten / sans sucre à Kénitra, Rabat, Salé et Casablanca ; catalogue de chaque compte |
| `tendances.html` | Tendances par catégorie et 109 publications Instagram (liste filtrable) |
| `marche-local.html` | Signaux de demande dans les groupes Facebook, petits vendeurs en ligne, pâtissières recommandées, boutiques |
| `glovo.html` | 114 établissements Glovo des rayons Sucré et Boulangerie à Rabat et Casablanca (liste filtrable) |

Les données brutes (relevés du 14/12/2026) sont dans `data/*.csv`.

Le projet de dark kitchen healthy (restaurant) a été mis de côté : ses pages restent dans l'historique Git (commit `453ee38`).

## Mettre à jour

Textes dans `src/*.md`, données dans `src/data.py` et `src/glovo.csv`. Puis :

```bash
pip install markdown
python3 src/build.py
```
