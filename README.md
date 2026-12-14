# Dark Kitchen Healthy Food à Kénitra

Étude de faisabilité et business plan (novembre–décembre 2026), en pages HTML statiques.

Ouvrir `index.html` dans un navigateur, ou activer GitHub Pages sur la branche `main` (dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil et verdict |
| `etude.html` | Étude complète : marché, concurrence, carte, fournisseurs, équipement, réglementation, finances, marketing, risques, plan sur 90 jours |
| `glovo.html` | Les 23 catégories Glovo à Kénitra |
| `materiel.html` | Matériel minimum pour un garage de 40 m² |

## Mettre à jour

Les textes sont dans `src/*.md` (exportés de l'étude). Après modification :

```bash
pip install markdown
python3 src/build.py
```
