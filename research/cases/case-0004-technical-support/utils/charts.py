"""Render a compact SVG from verified development records."""
from verify_inventory import bank, verify


def render(data):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="980" height="432" viewBox="0 0 980 432" role="img">',
        '<title>Aciertos finales por patrón y contexto</title>',
        '<desc>Se muestran aciertos sobre doce turnos. El tramo rayado indica aciertos tras una corrección de Python.</desc>',
        '<style>text{font:16px system-ui,sans-serif;fill:#22394B}.head{font-weight:700;font-size:20px}.small{font-size:14px}.num{font-weight:600}</style>',
        '<defs><pattern id="fix" width="7" height="7" patternUnits="userSpaceOnUse">'
        '<rect width="7" height="7" fill="#FEE4A9"/><path d="M0 7L7 0" stroke="#92500D" stroke-width="2"/>'
        '</pattern></defs>',
        '<rect x="2" y="2" width="976" height="428" fill="#F7FAFC" rx="14"/>',
    ]

    def text(x, y, value, style="small"):
        parts.append(f'<text x="{x}" y="{y}" class="{style}">{value}</text>')

    def bar(x, y, width, color):
        if width:
            parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="18" fill="{color}"/>')

    text(24, 40, "Aciertos por flujo", "head")
    for x, domain, title in [(252, "debt", "Cobranzas"), (620, "support", "Soporte técnico")]:
        text(x, 40, title, "head")
        report = data[domain]
        for index, summary in enumerate(report["summary"]):
            pattern, context = summary["pattern"], summary["context"]
            y = 82 + 44 * index
            rows = [r for r in report["turns"] if (r["pattern"], r["context"]) == (pattern, context)]
            fixed = sum(bool(r["block"]) and r["hit"] for r in rows)
            hits = summary["hits"]
            label = {"history": "Historial", "yaml": "YAML", "local": "Reglas sin modelo"}[context]
            if domain == "debt":
                text(24, y, f"{pattern}   ·   {label}" if pattern != "rules" else label, "num")
            bar(x, y-14, 264, "#DEE7EE")
            bar(x, y-14, (hits-fixed)*22, "#516781" if context == "local" else "#08776E")
            bar(x+(hits-fixed)*22, y-14, fixed*22, "url(#fix)")
            text(x+276, y, f"{hits}/12", "num")
    for x, color, label in [(24, "#08776E", "Sin corrección de Python"),
                            (280, "url(#fix)", "Tras corregir la propuesta"),
                            (535, "#516781", "Reglas sin modelo"),
                            (756, "#DEE7EE", "Sin acierto")]:
        bar(x, 386, 20, color)
        text(x+30, 401, label)
    return "\n".join(parts + ["</svg>", ""])


if __name__ == "__main__":
    records = dict(verify(p) for p in (bank.CASE/"results").glob("*/"))
    (bank.CASE/"accuracy.svg").write_text(render(records))
