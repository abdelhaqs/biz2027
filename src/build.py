"""Build the static HTML site from the exported Markdown tabs of the study."""
import re
from pathlib import Path
import markdown

SRC = Path(__file__).parent
OUT = Path(__file__).parent.parent

PAGES = [
    ("etude.html", "etude.md", "Étude complète"),
    ("glovo.html", "glovo.md", "Catégories Glovo Kénitra"),
    ("materiel.html", "materiel.md", "Matériel minimum – garage 40 m²"),
    ("plateformes.html", "plateformes.md", "Glovo, Yassir, Google Maps"),
    ("patisserie.html", "patisserie.md", "Pâtisserie ou restaurant ?"),
]

# Live filter for the full restaurant list (last table of plateformes.html)
FILTER_JS = """<script>
function filtrer(q){q=q.toLowerCase();var t=document.querySelectorAll('table');var rows=t[t.length-1].querySelectorAll('tbody tr');
rows.forEach(function(tr){tr.style.display=tr.textContent.toLowerCase().indexOf(q)>-1?'':'none';});}
</script>"""

# Chart placeholders from the export -> image files (matched on the title words)
FIGURES = {
    "le modèle ajusté gagne": ("scenarios-24-mois.png", "Résultat mensuel sur 24 mois, 4 scénarios"),
    "Propriétaire en cuisine": ("seuil-rentabilite.png", "Résultat mensuel selon les commandes par jour"),
    "Ouverture vers J60": ("plan-90-jours.png", "Plan de lancement sur 90 jours"),
    "Le fast-food capte les avis": ("categories-glovo.png", "Avis cumulés par catégorie Glovo à Kénitra"),
    "Une marche en avant en U": ("plan-garage-40m2.png", "Plan d'aménagement indicatif du garage de 40 m²"),
}

PLACEHOLDER = re.compile(r"^\*(?:Chart|Diagram): (.+?)\*$", re.M)


def figure(match):
    text = match.group(1)
    for key, (img, alt) in FIGURES.items():
        if key in text:
            caption = text.split(" (")[0]
            return (f'<figure><img src="assets/img/{img}" alt="{alt}" loading="lazy">'
                    f"<figcaption>{caption}</figcaption></figure>")
    raise ValueError(f"No image for placeholder: {text}")


def nav(active):
    links = ['<a href="index.html"%s>Accueil</a>' % (' class="active"' if active == "index.html" else "")]
    for href, _, label in PAGES:
        cls = ' class="active"' if href == active else ""
        links.append(f'<a href="{href}"{cls}>{label}</a>')
    return '<nav class="top"><div class="wrap">' + "".join(links) + "</div></nav>"


def page(title, body, active):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Dark Kitchen Healthy Kénitra</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{nav(active)}
<main class="wrap">
{body}
</main>
<footer class="wrap">Étude de faisabilité · Dark Kitchen Healthy Food à Kénitra · novembre–décembre 2026</footer>
</body>
</html>
"""


def convert(md_text):
    md_text = PLACEHOLDER.sub(figure, md_text)
    # Cross-tab references that the export kept as plain text
    md_text = md_text.replace(
        "déconseille la pizzeria : Catégories Glovo Kénitra.",
        "déconseille la pizzeria : [Catégories Glovo Kénitra](glovo.html).")
    md_text = re.sub(
        r"avec un plan des zones : Matériel minimum – garage 40 m²",
        "avec un plan des zones : [Matériel minimum – garage 40 m²](materiel.html)", md_text)
    html = markdown.markdown(md_text, extensions=["tables", "sane_lists", "toc"])
    # Wide tables scroll horizontally on small screens
    html = html.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    # Open external links in a new tab
    html = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', html)
    return html


def main():
    for href, src, label in PAGES:
        body = convert((SRC / src).read_text(encoding="utf-8"))
        if href == "plateformes.html":
            body += FILTER_JS
        (OUT / href).write_text(page(label, body, href), encoding="utf-8")

    index = """
<h1>Dark Kitchen Healthy Food à Kénitra</h1>
<p class="lead">Étude de faisabilité et business plan : marché, concurrence, carte, fournisseurs,
équipement, réglementation, finances, marketing et plan de lancement sur 90 jours.</p>
<p class="verdict"><strong>Verdict : GO sous conditions.</strong> Rentable si le porteur tient la cuisine
avec sa famille et si 60 % des ventes passent en direct (WhatsApp, Instagram) plutôt que par Glovo.</p>
<div class="cards">
  <a class="card" href="etude.html"><h2>Étude complète</h2>
    <p>Les 14 sections : marché, carte de 14 plats avec coûts et macros, réglementation,
    3 scénarios financiers, seuil de rentabilité, risques et plan sur 90 jours.</p></a>
  <a class="card" href="glovo.html"><h2>Catégories Glovo Kénitra</h2>
    <p>Les 23 catégories de restaurants sur Glovo à Kénitra : où va la demande,
    pourquoi éviter la pizzeria, quelles niches tester.</p></a>
  <a class="card" href="materiel.html"><h2>Matériel minimum – garage 40 m²</h2>
    <p>Budget de démarrage de 63 000 à 97 000 DH, liste du matériel avec prix relevés,
    plan d'aménagement et points à vérifier avant les travaux.</p></a>
  <a class="card" href="plateformes.html"><h2>Glovo, Yassir, Google Maps</h2>
    <p>Relevés du 29/11 au 14/12/2026 : 184 restaurants Glovo à Kénitra, comparaison avec Yassir,
    prix des salades et bowls, restaurants à plus de 100 avis Google.</p></a>
  <a class="card" href="patisserie.html"><h2>Pâtisserie ou restaurant ?</h2>
    <p>Cookies et gâteaux sans sucre ajouté et sans gluten : demande, concurrence, budget
    de 46 000 à 66 000 DH, coût d'une boîte et plan de test sur 6 semaines.</p></a>
</div>
<figure><img src="assets/img/scenarios-24-mois.png" alt="Résultat mensuel sur 24 mois, 4 scénarios">
<figcaption>Résultat mensuel sur 24 mois selon le scénario</figcaption></figure>
"""
    (OUT / "index.html").write_text(page("Accueil", index, "index.html"), encoding="utf-8")


if __name__ == "__main__":
    main()
