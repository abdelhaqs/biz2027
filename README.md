# Dark Kitchen Healthy Food à Kénitra

Étude de faisabilité et business plan (novembre–décembre 2026), en pages HTML statiques.

Ouvrir `index.html` dans un navigateur, ou activer GitHub Pages sur la branche `main` (dossier racine).

| Page | Contenu |
|---|---|
| `index.html` | Accueil et verdict |
| `etude.html` | Étude complète : marché, concurrence, carte, fournisseurs, équipement, réglementation, finances, marketing, risques, plan sur 90 jours |
| `glovo.html` | Les 23 catégories Glovo à Kénitra |
| `materiel.html` | Matériel minimum pour un garage de 40 m² |
| `plateformes.html` | Glovo, Yassir et Google Maps à Kénitra et Rabat (relevés du 29/11 au 14/12/2026), liste filtrable des 193 restaurants Glovo de Kénitra |
| `patisserie.html` | Pâtisserie sans sucre ajouté et sans gluten ou restaurant healthy : demande, concurrence, budget, coût d'une boîte, plan de test |

## Mettre à jour

Les textes sont dans `src/*.md` (exportés de l'étude). Après modification :

```bash
pip install markdown
python3 src/build.py
```
