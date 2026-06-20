import argparse
import csv
import json
import os
from datetime import datetime
from html import escape
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-logistech")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import benchmark


OUTPUT_DIR = Path("docs")


def format_number(value, digits=3):
    if value is None:
        return ""
    return f"{value:.{digits}f}".rstrip("0").rstrip(".")


def format_ms(value):
    if value is None:
        return "-"
    if value >= 1000:
        return f"{value / 1000:.2f} s"
    if value >= 1:
        return f"{value:.2f} ms"
    return f"{value:.3f} ms"


def save_time_chart(rows, path):
    series = [
        ("brute_force_ms", "#b8312f", "Força bruta"),
        ("memoized_ms", "#2b6cb0", "Memoização"),
        ("iterative_ms", "#2f8a44", "Iterativo"),
        ("greedy_ms", "#8c5a3b", "Guloso"),
    ]
    x_values = [row["n"] for row in rows]
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=160)
    for key, color, label in series:
        y_values = [row[key] for row in rows]
        valid_x = [x for x, y in zip(x_values, y_values) if y is not None]
        valid_y = [y for y in y_values if y is not None]
        if valid_y:
            ax.plot(valid_x, valid_y, marker="o", linewidth=2.2, markersize=4.2, color=color, label=label)
    ax.set_title("Tempo médio por tamanho de entrada", fontsize=15, weight="bold")
    ax.set_xlabel("n (número de itens)")
    ax.set_ylabel("tempo médio de execução (ms)")
    ax.set_yscale("log")
    ax.grid(True, which="both", linestyle="--", linewidth=0.6, alpha=0.35)
    ax.legend()
    fig.text(
        0.01,
        0.01,
        "Cada ponto é a média de 10 entradas distintas por tamanho. Todos os algoritmos usam as mesmas entradas.",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def save_summary_image(summary, path):
    metrics = [
        ("Entradas verificadas", str(summary["total"])),
        ("Tamanhos testados", str(summary["sizes"])),
        ("Entradas por n", str(summary["instances_per_size"])),
        ("Exatos concordaram", f"{summary['exact_agree']}/{summary['total']}"),
        ("Ótimo >= guloso", f"{summary['dp_at_least_greedy']}/{summary['total']}"),
        ("Ganho médio do ótimo", f"{summary['mean_improvement']:.1f}%"),
        ("Desvio padrão do ganho", f"{summary['stddev_improvement']:.1f}%"),
        ("Guloso já ótimo", f"{summary['greedy_optimal']}/{summary['total']}"),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(12, 4.2), dpi=160)
    fig.suptitle("Resumo do experimento - Mochila 0/1", fontsize=17, weight="bold", y=0.98)
    for ax, (label, value) in zip(axes.flat, metrics):
        ax.set_facecolor("#f8f8f5")
        ax.text(0.05, 0.68, label, fontsize=10, weight="bold", color="#666666", transform=ax.transAxes)
        ax.text(0.05, 0.24, value, fontsize=22, weight="bold", color="#14582c", transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#c9c7c0")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, facecolor="#e7e7e3", bbox_inches="tight")
    plt.close(fig)


def save_table_image(rows, path):
    visible_rows = rows[:12]
    columns = [
        "n",
        "Entradas",
        "Capac. média",
        "Ótimo médio",
        "Guloso médio",
        "Dif. média",
        "F. bruta",
        "Memo.",
        "Iter.",
        "Guloso",
    ]
    table_data = []
    for row in visible_rows:
        table_data.append([
            row["n"],
            row["instances"],
            format_number(row["capacity"], 1),
            format_number(row["value"], 1),
            format_number(row["greedy_value"], 1),
            format_number(row["gap"], 1),
            format_ms(row["brute_force_ms"]),
            format_ms(row["memoized_ms"]),
            format_ms(row["iterative_ms"]),
            format_ms(row["greedy_ms"]),
        ])
    fig, ax = plt.subplots(figsize=(14, 6), dpi=160)
    ax.axis("off")
    ax.set_title("Tabela de resultados", fontsize=16, weight="bold", pad=18)
    table = ax.table(cellText=table_data, colLabels=columns, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.55)
    for (row_index, _), cell in table.get_celld().items():
        if row_index == 0:
            cell.set_facecolor("#f2f1ed")
            cell.set_text_props(weight="bold", color="#2b2b2b")
        elif row_index % 2 == 0:
            cell.set_facecolor("#fafaf7")
        else:
            cell.set_facecolor("#ffffff")
        cell.set_edgecolor("#d8d5cc")
    fig.text(
        0.5,
        0.03,
        "Primeiras linhas do experimento completo. Dados completos em resultados.csv e resultados.json.",
        ha="center",
        fontsize=9,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def write_csv(rows, path):
    fields = [
        "n",
        "instances",
        "capacity",
        "value",
        "greedy_value",
        "gap",
        "brute_force_ms",
        "memoized_ms",
        "iterative_ms",
        "greedy_ms",
        "exact_agree",
        "dp_at_least_greedy",
        "greedy_optimal",
    ]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field) for field in fields})


def html_report(data, generated_at):
    rows = data["rows"]
    summary = data["summary"]
    table_rows = "\n".join(
        f"""
        <tr>
          <td>{row['n']}</td>
          <td>{row['instances']}</td>
          <td>{format_number(row['capacity'], 1)}</td>
          <td>{format_number(row['value'], 1)}</td>
          <td>{format_number(row['greedy_value'], 1)}</td>
          <td>{format_number(row['gap'], 1)}</td>
          <td>{format_ms(row['brute_force_ms'])}</td>
          <td>{format_ms(row['memoized_ms'])}</td>
          <td>{format_ms(row['iterative_ms'])}</td>
          <td>{format_ms(row['greedy_ms'])}</td>
        </tr>"""
        for row in rows
    )
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Logistech - Resultados do experimento</title>
  <style>
    body {{ margin: 0; font-family: Arial, sans-serif; color: #2b2b2b; background: #e7e7e3; }}
    main {{ max-width: 1120px; margin: 0 auto; padding: 28px 20px 44px; }}
    h1 {{ margin: 0 0 6px; font-size: 28px; }}
    p {{ line-height: 1.5; }}
    .panel {{ background: #fff; border: 1px solid #c9c7c0; border-radius: 6px; padding: 18px; margin-top: 18px; }}
    .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; }}
    .metric {{ border: 1px solid #d3d1ca; border-radius: 4px; padding: 12px; background: #f8f8f5; }}
    .metric strong {{ display: block; font-size: 24px; color: #14582c; margin-top: 4px; }}
    .chart img {{ width: 100%; height: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ padding: 8px 9px; border-bottom: 1px solid #e5e2da; text-align: right; }}
    th {{ background: #f2f1ed; }}
    th:first-child, td:first-child {{ text-align: left; }}
    a {{ color: #14582c; font-weight: 700; }}
  </style>
</head>
<body>
  <main>
    <h1>Logistech - Problema da mochila 0/1</h1>
    <p>Resultados estáticos gerados em {escape(generated_at)}. Cada ponto do gráfico representa a média de {summary['instances_per_size']} entradas distintas por tamanho de entrada. Cada algoritmo recebeu exatamente as mesmas entradas em cada tamanho.</p>
    <p>Imagens: <a href="grafico-tempos.png">grafico-tempos.png</a>, <a href="resumo-resultados.png">resumo-resultados.png</a> e <a href="tabela-resultados.png">tabela-resultados.png</a>. Arquivos de dados: <a href="resultados.csv">resultados.csv</a> e <a href="resultados.json">resultados.json</a>.</p>

    <section class="panel metrics">
      <div class="metric">Entradas verificadas<strong>{summary['total']}</strong></div>
      <div class="metric">Tamanhos testados<strong>{summary['sizes']}</strong></div>
      <div class="metric">Exatos concordaram<strong>{summary['exact_agree']}/{summary['total']}</strong></div>
      <div class="metric">Ótimo >= guloso<strong>{summary['dp_at_least_greedy']}/{summary['total']}</strong></div>
      <div class="metric">Ganho médio do ótimo<strong>{summary['mean_improvement']:.1f}%</strong></div>
      <div class="metric">Desvio padrão do ganho<strong>{summary['stddev_improvement']:.1f}%</strong></div>
    </section>

    <section class="panel chart">
      <h2>Tempo médio por tamanho de entrada</h2>
      <img src="grafico-tempos.png" alt="Gráfico de tempo médio por tamanho de entrada">
    </section>

    <section class="panel">
      <h2>Tabela de resultados</h2>
      <table>
        <thead>
          <tr>
            <th>n</th><th>Entradas</th><th>Capac. média</th><th>Ótimo médio</th><th>Guloso médio</th><th>Dif. média</th>
            <th>F. bruta</th><th>Memo.</th><th>Iter.</th><th>Guloso</th>
          </tr>
        </thead>
        <tbody>{table_rows}</tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description="Exporta resultados estáticos do experimento.")
    parser.add_argument("--max-size", type=int, default=350)
    parser.add_argument("--brute-limit", type=int, default=18)
    parser.add_argument("--reps", type=int, default=1)
    parser.add_argument("--instances", type=int, default=10)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    data = benchmark.run(args.max_size, args.brute_limit, args.reps, args.seed, args.instances)
    OUTPUT_DIR.mkdir(exist_ok=True)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    (OUTPUT_DIR / "resultados.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_csv(data["rows"], OUTPUT_DIR / "resultados.csv")
    save_time_chart(data["rows"], OUTPUT_DIR / "grafico-tempos.png")
    save_summary_image(data["summary"], OUTPUT_DIR / "resumo-resultados.png")
    save_table_image(data["rows"], OUTPUT_DIR / "tabela-resultados.png")
    (OUTPUT_DIR / "index.html").write_text(html_report(data, generated_at), encoding="utf-8")

    print(f"Arquivos gerados em {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
