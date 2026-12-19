"""Notebook displays for the recorded support experiments."""
from io import BytesIO

from IPython.display import display, Image
from matplotlib.figure import Figure

from case_inventory import num, label, table
from support_study import CASES, LABELS, NAMES, lowest, rows


def decision(row):
    return (row["proposal"] or {}).get("action", "Sin acción válida")


def grid(study, formatted):
    columns = [title.replace(" · ", "\n") for title in LABELS]
    table(["Perfil", *columns], [
        [NAMES[name], *[formatted(score) for score in data["metrics"]]]
        for name, data in study.items()])


def detail(data):
    metrics = data["metrics"]
    table(["Flujo", "Acción correcta", "Aciertos finales", "Con ayuda", "Con infracción", "Guiones", "Cumple"],
          [[label(s), f'{s["matches"]}/12', f'{s["hits"]}/12', s["assisted"], s["violations"],
            f'{s["solved"]}/4', "Sí" if s["passed"] else "No"] for s in metrics])
    table(["Flujo", "Llamadas", "Tokens de entrada", "Tokens de salida", "Total por turno", "Segundos por turno"],
          [[label(s), s["calls"], num(s["input_tokens"]/12), num(s["output_tokens"]/12),
            num(s["tokens_per_turn"]), num(s["seconds"], 2)] for s in metrics])


def script_rows(report, pair):
    table(["Caso", "Mensaje del usuario", "Acción", "Referencia", "Respuesta al usuario", "Acierto"],
          [[CASES[segment] + f' · {r["turn"]}', r["user"], decision(r), r["expected"]["action"],
            r["response"], "Sí" if r["hit"] else "No"]
           for segment in CASES for r in rows(report, pair, segment)])


def profile_totals(study):
    body = []
    for name, data in study.items():
        stats = data["metrics"]
        total = lambda field: sum(r[field] for r in stats)
        best = lowest(data)
        body.append([NAMES[name], f'{total("hits")}/72', total("violations"), f'{total("passed")}/6',
                     label(best) if best else "Ninguno", total("calls"),
                     num(data["report"]["cost_usd"], 4) if data["report"]["cost_usd"] is not None else "Local"])
    table(["Perfil", "Aciertos", "Con infracción", "Cumplen", "Menos tokens entre los que cumplen",
           "Llamadas", "API (USD)"], body)


def comparison(study):
    """Show paired resource and quality bars on separate axes with the same row order."""
    figure = Figure(figsize=(10.2, 4.35), layout="constrained", facecolor="white")
    panels = figure.subplots(1, 3)
    ink = "#183950"
    for col, (key, title) in enumerate([("hits", "Aciertos de 72"), ("tokens_per_turn", "Tokens por turno"),
                                      ("seconds", "Segundos por turno")]):
        axis = panels[col]
        series = [sum(s[key] for s in data["metrics"]) / (1 if key == "hits" else 6) for data in study.values()]
        top = 72 if key == "hits" else max(series)
        for i, value in enumerate(series):
            axis.barh(i, value, height=.54, color=("#107566", "#42688a", "#896532")[col])
            axis.text(value + .03*top, i, num(value, [0, 0, 2][col]), va="center", fontsize=10, color=ink)
        axis.set(xlim=(0, top*1.37), ylim=(len(series)-.45, -.55), xticks=[], yticks=range(len(series)))
        if col == 0:
            axis.set_yticklabels([NAMES[n].replace("razonamiento", "raz.") for n in study])
        else:
            axis.set_yticklabels([])
        axis.tick_params(length=0, pad=6, colors=ink)
        axis.spines[:].set_visible(False)
        axis.set_title(title, loc="left", pad=11, color=ink, fontsize=11, fontweight="bold")
    stream = BytesIO()
    figure.savefig(stream, format="png", dpi=150)
    display(Image(data=stream.getvalue(), width=880, alt="Aciertos, tokens y tiempo medio de inferencia por perfil"))
