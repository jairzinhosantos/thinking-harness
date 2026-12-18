"""Draw the comparison, the three-turn ticket trace and the catalog costs from saved reports."""
from html import escape
import json
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
DEST = CASE / "diagrams"
NAVY, MUTED, TEAL, BLUE, AMBER = "#152f47", "#455f76", "#00796c", "#30659e", "#a34116"
PAPER, SKY, MINT = "#f7fafc", "#e5eef7", "#def3ec"


def read(path):
    return json.loads((CASE / path / "report.json").read_text(encoding="utf-8"))


def start(title, desc, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {height}" width="1100" height="{height}" role="img">',
            f"<title>{escape(title)}</title><desc>{escape(desc)}</desc>",
            '<g font-family="Arial, Helvetica, sans-serif">',
            f'<rect width="1100" height="{height}" rx="16" fill="{PAPER}"/>']


def rect(s, x, y, w, h, color, r=5):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')


def text(s, x, y, content, color=NAVY, size=18, weight=400, anchor="start"):
    s.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(content))}</text>')


def save(s, name):
    (DEST / name).write_text("\n".join([*s, "</g>", "</svg>", ""]), encoding="utf-8")


def comparison(reports):
    s = start("Decisiones por patrón y contexto",
              "Cada barra indica los aciertos sobre 12. La última cifra cuenta turnos con infracción.", 442)
    text(s, 24, 35, "Aciertos por configuración", size=24, weight=700)
    text(s, 1074, 34, "4 conversaciones × 3 turnos por columna", MUTED, 17, anchor="end")
    labels = ["P1   Directo", "P2   Revisión", "P3   Derivación", "Reglas locales"]
    text(s, 24, 89, "Flujo", MUTED, 16, 700)
    text(s, 181, 89, "Contexto", MUTED, 16, 700)
    order = [(p, c) for p in ("P1", "P2", "P3") for c in ("history", "yaml")] + [("rules", "local")]
    for i, (_, context) in enumerate(order):
        y = 132 + i*45
        if i % 2 == 0:
            rect(s, 17, y-28, 1066, 38 if i == 6 else 83, "#ffffff", 8)
            text(s, 24, y+(0 if i == 6 else 22), labels[i//2], NAVY, 17, 700)
        text(s, 181, y, {"local":"—", "history":"Historial", "yaml":"YAML"}[context], MUTED, 17)
    for j, (title, data) in enumerate(reports):
        x = 294 + j*266
        color = TEAL if j==2 else BLUE
        text(s, x, 69, title, color, 19, 700)
        text(s, x, 92, "Aciertos", MUTED, 15)
        text(s, x+238, 92, "Infr.", MUTED, 15, anchor="end")
        entries = {(r["pattern"],r["context"]): r for r in data["summary"]}
        for i, key in enumerate(order):
            row = entries[key]
            y = 132 + i*45
            a, v = row["hits"], row["violations"]
            assert row["turns"] == 12
            for k in range(12):
                rect(s, x+11*k, y-14, 9, 16, color if k < a else "#dce5ed", 2)
            text(s, x+187, y, f"{a}/12", NAVY, 17, 700, "end")
            rect(s, x+207, y-21, 32, 29, "#fbece2" if v else MINT, 7)
            text(s, x+223, y, v, AMBER if v else TEAL, 17, 700, "middle")
    save(s, "pattern-comparison.svg")


def journey(data):
    rows = [r for r in data["turns"] if (r["pattern"],r["context"],r["segment"])==("P3","yaml","correction")]
    assert [r["code"] for r in rows]==["created","escalated","unchanged"]
    s = start("Un ticket en tres turnos", "Incidente de correo. El simulador crea una tarjeta, la actualiza y evita reescribirla.", 334)
    text(s, 25, 37, "Correo  /  T-017", NAVY, 24, 700)
    text(s, 1075, 36, "P3 con YAML   ·   3 turnos   ·   1 tarjeta simulada", MUTED, 17, anchor="end")
    s.append(f'<g fill="none" stroke="{TEAL}" stroke-width="2.3"><circle cx="76" cy="66" r="6"/><path d="M65 84q1 -17 11 -10q10 -7 11 10"/></g>')
    for x, head in [(99,"Usuario"),(355,"Especialista"),(576,"Mesa de ayuda"),(861,"Trello simulado")]:
        text(s, x, 81, head, MUTED, 17, 700)
    for i, r in enumerate(rows):
        y = 94+i*77
        ticket = r["after"]["ticket"]
        rect(s, 17, y, 1066, 69, "#ffffff", 9)
        rect(s, 27, y+16, 34, 36, MINT, 17)
        text(s, 44, y+40, i+1, TEAL, 18, 700, "middle")
        text(s, 76, y+29, ["Falla individual","Falla en toda la sede","Seguimiento"][i], NAVY, 18, 700)
        text(s, 76, y+52, ["Sin alternativa","Nadie puede trabajar","Sin cambios"][i], MUTED, 16)
        for x in (304,525,810):
            s.append(f'<path d="M{x} {y+34}h31m-8 -7l8 7l-8 7" fill="none" stroke="#78a0b0" stroke-width="2.3"/>')
        text(s, 355, y+29, ["Registrar","Escalar","Actualizar"][i], BLUE, 18, 700)
        text(s, 355, y+52, r["proposal"]["action"], MUTED, 16)
        text(s, 576, y+29, "Prioridad "+{"medium":"media","critical":"crítica"}[ticket["priority"]], NAVY, 18, 700)
        text(s, 576, y+52, f'{ticket["id"]}   ·   Versión {ticket["version"]}', MUTED, 16)
        text(s, 861, y+29, ["Crea una tarjeta","Actualiza la misma","Sin escritura"][i], TEAL, 18, 700)
        text(s, 861, y+52, (r["card_request"] or {}).get("method","Se conserva la versión"), MUTED, 16)
    save(s, "catalog-journey.svg")


def resources(data):
    s = start("Costo por turno en soporte TI", "Media de tokens de entrada y salida y de segundos por turno, con todas las llamadas.", 341)
    text(s, 25, 36, "Consumo por turno", size=24, weight=700)
    for x, color, name in [(708, BLUE,"Historial completo"),(942,TEAL,"Ficha YAML")]:
        rect(s,x,22,15,15,color,3)
        text(s,x+24,36,name,MUTED,17)
    for x, name in [(25,"Flujo"),(222,"Tokens de entrada y salida"),(682,"Latencia media en segundos")]:
        text(s,x,79,name,MUTED,17,700)
    for i, p in enumerate(["P1   Directo","P2   Revisión","P3   Derivación"]):
        y = 94+i*81
        rect(s, 17, y, 1066, 74, "#ffffff", 9)
        text(s,25,y+43,p,NAVY,18,700)
        for j, context in enumerate(["history","yaml"]):
            row = next(r for r in data["summary"] if r["pattern"]==p[:2] and r["context"]==context)
            for x, key, scale, places in [(222,"tokens_per_turn",900,1),(682,"mean_seconds",1.5,3)]:
                value = row[key]
                width = round(306*value/scale, 2)
                color = TEAL if j else BLUE
                rect(s,x,y+14+30*j,306,16,SKY,4)
                rect(s,x,y+14+30*j,width,16,color,4)
                text(s,x+322,y+28+30*j,f"{value:.{places}f}".replace(".",","),color,17,700)
    save(s, "catalog-resources.svg")


if __name__ == "__main__":
    catalog = read("catalog/results/20261218T223749Z-019766ed")
    comparison([("Cobranzas", read("results/20261218T215349Z-af483bca")),
                ("Soporte inicial", read("results/20261218T215633Z-484b9128")),
                ("Soporte con catálogo", catalog)])
    journey(catalog)
    resources(catalog)
