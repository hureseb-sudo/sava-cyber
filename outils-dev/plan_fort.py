"""Génère le plan du fort bastionné (premier système de Vauban, pentagone) en SVG.

Usage : python outils-dev/plan_fort.py > outils-dev/plan.svg
Le SVG est ensuite collé dans site/index.html (aucun style en ligne : la CSP l'interdit, tout passe par des classes).
"""
from __future__ import annotations

import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

CX, CY, R, N = 300.0, 300.0, 196.0, 5
ROT = -math.pi / 2  # un bastion pointe vers le haut

# Bastions porteurs d'un domaine : indice du sommet -> (classe, lien, libellé, statut)
DOMAINES = {
    0: ("b-app", "/outils/rempart/", "Applications", "Rempart, disponible"),
    2: ("b-bat", None, "Bâtiments connectés", "en préparation"),
    3: ("b-res", None, "Réseaux", "en préparation"),
}


def pt(a, r=R):
    return (CX + r * math.cos(a), CY + r * math.sin(a))


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def mul(p, k):
    return (p[0] * k, p[1] * k)


def norm(p):
    n = math.hypot(*p)
    return (p[0] / n, p[1] / n)


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


sommets = [pt(ROT + 2 * math.pi * i / N) for i in range(N)]

# Pour chaque côté extérieur A->B : épaules (F) et extrémités de courtine (C), selon la construction classique
cotes = []
for i in range(N):
    A, B = sommets[i], sommets[(i + 1) % N]
    M = mul(add(A, B), 0.5)
    cote = dist(A, B)
    vers_centre = norm(sub((CX, CY), M))
    D = add(M, mul(vers_centre, cote / 7))  # perpendiculaire : 1/7 du côté pour le pentagone
    face = cote * 2 / 7
    FA = add(A, mul(norm(sub(D, A)), face))
    FB = add(B, mul(norm(sub(D, B)), face))
    epaules = dist(FA, FB)
    # Flanc de A : de FA vers la ligne de défense issue de B, à la distance « épaules » de FB
    CA = add(FB, mul(norm(sub(D, FB)), epaules))
    CB = add(FA, mul(norm(sub(D, FA)), epaules))
    cotes.append({"A": A, "B": B, "M": M, "FA": FA, "FB": FB, "CA": CA, "CB": CB, "cote": cote, "out": mul(vers_centre, -1)})

trace = []
for c in cotes:
    trace += [c["A"], c["FA"], c["CA"], c["CB"], c["FB"]]
enceinte = Polygon(trace)

# Bastion du sommet i : courtine du côté précédent -> sommet -> courtine du côté suivant
bastions = {}
for i in range(N):
    prec, suiv = cotes[(i - 1) % N], cotes[i]
    bastions[i] = Polygon([prec["CB"], prec["FB"], sommets[i], suiv["FA"], suiv["CA"]])

# Demi-lunes : au-delà du fossé principal, devant chaque courtine
FOSSE = 24
demi_lunes = []
for c in cotes:
    base = add(c["M"], mul(c["out"], FOSSE + 10))
    pointe = add(c["M"], mul(c["out"], c["cote"] * 0.34))
    gauche = add(base, mul(norm(sub(c["A"], c["M"])), c["cote"] * 0.17))
    droite = add(base, mul(norm(sub(c["B"], c["M"])), c["cote"] * 0.17))
    brut = Polygon([gauche, pointe, droite]).difference(enceinte.buffer(FOSSE + 8, join_style=2))
    morceaux = [g for g in getattr(brut, "geoms", [brut]) if g.area > 300]
    demi_lunes.append(max(morceaux, key=lambda g: g.area))

rempart_int = enceinte.buffer(-15, join_style=2)  # terre-plein du rempart (hachuré)
fosse = unary_union([enceinte.buffer(FOSSE, join_style=2)] + [d.buffer(9, join_style=2) for d in demi_lunes])
glacis = fosse.buffer(26, join_style=2)


def d_poly(poly) -> str:
    def anneau(coords):
        pts = list(coords)[:-1]
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"

    geoms = getattr(poly, "geoms", [poly])
    parts = []
    for g in geoms:
        parts.append(anneau(g.exterior.coords))
        for interieur in g.interiors:
            parts.append(anneau(interieur.coords))
    return " ".join(parts)


def etiquette(i, titre, statut):
    a = ROT + 2 * math.pi * i / N
    if math.sin(a) > 0.5:  # bastions du bas : libellé centré sous la pointe
        x, y = pt(a, R + 84)
        ancre, dy = "middle", 16
    else:
        x, y = pt(a, R + 58)
        ancre, dy = "middle", -30
    return (
        f'<text class="etq" x="{x:.0f}" y="{y + dy:.0f}" text-anchor="{ancre}">{titre}</text>'
        f'<text class="etq-statut" x="{x:.0f}" y="{y + dy + 23:.0f}" text-anchor="{ancre}">{statut}</text>'
    )


out = []
out.append(
    '<svg class="plan" viewBox="-30 -10 660 640" role="img" aria-labelledby="plan-titre plan-desc" xmlns="http://www.w3.org/2000/svg">'
)
out.append('<title id="plan-titre">Plan de la place forte SAVA</title>')
out.append(
    '<desc id="plan-desc">Fort bastionné à cinq bastions. Le bastion des applications porte Rempart, disponible. '
    "Les bastions des réseaux et des bâtiments connectés sont en préparation.</desc>"
)
out.append(
    '<defs><pattern id="hachure" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
    '<line x1="0" y1="0" x2="0" y2="7" class="hachure"/></pattern></defs>'
)
out.append(f'<path class="glacis" d="{d_poly(glacis)}"/>')
out.append(f'<path class="fosse" d="{d_poly(fosse)}"/>')
for d in demi_lunes:
    out.append(f'<path class="demi-lune" d="{d_poly(d)}"/>')
out.append(f'<path class="terre-plein" d="{d_poly(enceinte.difference(rempart_int))}"/>')
out.append(f'<path class="enceinte" d="{d_poly(enceinte)}"/>')
for i, b in bastions.items():
    if i in DOMAINES:
        classe, lien, titre, statut = DOMAINES[i]
        corps = f'<path class="bastion {classe}" d="{d_poly(b)}"/>{etiquette(i, titre, statut)}'
        if lien:
            out.append(f'<a class="lien-bastion" href="{lien}" aria-label="{titre} : {statut}">{corps}</a>')
        else:
            out.append(f'<g class="bastion-attente">{corps}</g>')
    else:
        out.append(f'<path class="bastion b-libre" d="{d_poly(b)}"/>')
# Place d'armes au centre
out.append(f'<circle class="place" cx="{CX}" cy="{CY}" r="34"/>')
out.append(f'<text class="etq-centre" x="{CX}" y="{CY + 7}" text-anchor="middle">SAVA</text>')
out.append("</svg>")
print("\n".join(out))


def marque(chemin: str, couleur: str, fond: str | None) -> None:
    """Marque (logo / favicon) : l'enceinte seule, centrée."""
    minx, miny, maxx, maxy = enceinte.bounds
    m = 14
    vb = f"{minx - m:.0f} {miny - m:.0f} {maxx - minx + 2 * m:.0f} {maxy - miny + 2 * m:.0f}"
    rect = f'<rect x="{minx - m:.0f}" y="{miny - m:.0f}" width="{maxx - minx + 2 * m:.0f}" height="{maxy - miny + 2 * m:.0f}" rx="40" fill="{fond}"/>' if fond else ""
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{rect}'
            f'<path d="{d_poly(enceinte)}" fill="none" stroke="{couleur}" stroke-width="22" stroke-linejoin="miter"/>'
            f'<circle cx="{CX}" cy="{CY}" r="38" fill="{couleur}"/></svg>\n'
        )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--marques":
        marque("site/assets/img/marque.svg", "#1B3A5C", None)
        marque("site/assets/img/favicon.svg", "#F3F4F2", "#1B3A5C")
