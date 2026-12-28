"""Tinklo brėžinys"""

SPALVOS = {
    "galima": "#c4c4c4",       # galima, bet neįrengiama jungtis
    "tinklas": "#1f6fb2",      # suprojektuoto tinklo jungtis
    "privaloma": "#e07b00",    # jungtis, pridėta dėl prioritetinio maršruto
    "sugedusi": "#d62728",     # sugedusi jungtis
}
APVADAS = 'stroke="white" stroke-width="3" paint-order="stroke"'    # baltas apvadas, kad tekstas matytųsi ant linijų


def piesti(failas, objektai, grafas, tinklas, centras, prioritetiniai,
           privalomos=(), sugedusi=None, plotis=900):
    """Įrašo tinklo brėžinį į SVG failą. plotis – brėžinio plotis taškais (mažesnis plotis = stambesnis tekstas)."""
    xs = [x for x, _ in objektai.values()]
    ys = [y for _, y in objektai.values()]
    mastelis = plotis / max(max(xs) - min(xs), max(ys) - min(ys), 1)   # px vienam metrui
    krastas = 60
    plotis = (max(xs) - min(xs)) * mastelis + 2 * krastas
    aukstis = (max(ys) - min(ys)) * mastelis + 2 * krastas + 30
    rodyti_vardus = len(objektai) <= 60

    def taskas(vardas):
        x, y = objektai[vardas]
        return (x - min(xs)) * mastelis + krastas, (y - min(ys)) * mastelis + krastas

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{plotis:.0f}" height="{aukstis:.0f}" '
           f'font-family="Arial, sans-serif" font-size="13">',
           '<rect width="100%" height="100%" fill="white"/>']

    jau = set()
    for u in grafas:
        for v in grafas[u]:
            j = (u, v) if u <= v else (v, u)
            if j in jau:
                continue
            jau.add(j)
            (x1, y1), (x2, y2) = taskas(u), taskas(v)
            if sugedusi and set(j) == set(sugedusi):
                stilius = f'stroke="{SPALVOS["sugedusi"]}" stroke-width="3" stroke-dasharray="8 6"'
            elif j in privalomos:
                stilius = f'stroke="{SPALVOS["privaloma"]}" stroke-width="4"'
            elif j in tinklas:
                stilius = f'stroke="{SPALVOS["tinklas"]}" stroke-width="4"'
            else:
                stilius = f'stroke="{SPALVOS["galima"]}" stroke-width="1.5" stroke-dasharray="5 4"'
            svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {stilius}/>')
            if rodyti_vardus and j in tinklas:
                svg.append(f'<text x="{(x1 + x2) / 2:.1f}" y="{(y1 + y2) / 2 - 5:.1f}" fill="#555" '
                           f'font-size="11" text-anchor="middle" {APVADAS}>{grafas[u][v]["ilgis"]:g} m</text>')

    for vardas in objektai:
        x, y = taskas(vardas)
        if vardas == centras:
            svg.append(f'<rect x="{x - 10:.1f}" y="{y - 10:.1f}" width="20" height="20" fill="#222"/>')
        else:
            spalva = SPALVOS["sugedusi"] if vardas in prioritetiniai else "white"
            svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{spalva}" stroke="#222" stroke-width="2"/>')
        if rodyti_vardus:
            svg.append(f'<text x="{x:.1f}" y="{y - 14:.1f}" text-anchor="middle" font-weight="bold" {APVADAS}>{vardas}</text>')

    svg.append(f'<text x="{krastas}" y="{aukstis - 12:.0f}" fill="#333">'
               'Juodas kvadratas – centras; raudoni – prioritetiniai objektai; mėlyna – tinklas; '
               'oranžinė – privaloma jungtis; pilka – nepanaudota; raudona punktyrinė – gedimas</text>')
    svg.append('</svg>')
    with open(failas, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))
