# Pâtisserie sans gluten et sans sucre ajouté à Kénitra

Étude du projet (décembre 2026) : cookies, brownies et gâteaux produits dans un garage de 40 m², vendus en précommande, en expédition et chez des revendeurs. Pages HTML statiques, publiables avec GitHub Pages (branche `main`, dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil, verdict et prochaine étape |
| `etude.html` | Demande, pourquoi la pâtisserie plutôt que le restaurant, concurrence sur Glovo, budget du garage, coût d'une boîte, plan de test sur 6 semaines |
| `concurrence.html` | Acteurs sans gluten / sans sucre à Kénitra, Rabat, Salé et Casablanca, catalogue de chaque compte |
| `tendances.html` | Tendances par catégorie et 109 publications Instagram (liste filtrable) |
| `marche-local.html` | Signaux de demande dans les groupes Facebook, petits vendeurs en ligne, pâtissières recommandées, boutiques |

Les données brutes (relevés du 14/12/2026) sont dans `data/*.csv`.

Le projet de dark kitchen healthy (restaurant) a été mis de côté : ses pages restent dans l'historique Git (commit `453ee38`).

## Mettre à jour

Textes dans `src/*.md`, données dans `src/data.py`. Puis :

```bash
pip install markdown
python3 src/build.py
```
