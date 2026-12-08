from __future__ import annotations

import base64
import csv
import json
from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _save(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=180, bbox_inches="tight")
    plt.close()


def make_figures(summary: dict, out: Path) -> dict[str, Path]:
    figs = out / "figures"
    figs.mkdir(parents=True, exist_ok=True)
    global_glue = summary["global_glue"]
    generated = summary["generator_audit"]
    n = np.arange(1, len(generated["triple_stream"]) + 1)
    q = summary["local_cells"][0]["q"]
    traces = [np.asarray(cell["traces"], dtype=float) for cell in summary["local_cells"]]
    b = np.asarray([q**int(k) + 1 for k in n], dtype=float)
    local_only = b**3 - b**2 * sum(traces)
    pair = local_only + b * (traces[0] * traces[1] + traces[0] * traces[2] + traces[1] * traces[2])
    full = pair - traces[0] * traces[1] * traces[2]
    truth = np.asarray(generated["triple_stream"], dtype=float)

    path = figs / "global_counts_layered_compilation.png"
    eps = 1e-18
    local_err = np.maximum(np.abs(local_only - truth) / np.maximum(np.abs(truth), 1.0), eps)
    pair_err = np.maximum(np.abs(pair - truth) / np.maximum(np.abs(truth), 1.0), eps)
    full_err = np.maximum(np.abs(full - truth) / np.maximum(np.abs(truth), 1.0), eps)
    plt.figure(figsize=(9.5, 5.4))
    plt.plot(n, local_err, marker="x", label="tylko pamięci lokalne")
    plt.plot(n, pair_err, marker="s", label="+ relacje parowe")
    plt.plot(n, full_err, marker="o", linestyle="--", label="+ relacja potrójna")
    plt.yscale("log")
    plt.xlabel("winding / stopień rozszerzenia n")
    plt.ylabel("względny residual globalnego readbacku")
    plt.title("Warstwowy compiler: relacje kolejnych rzędów domykają całość")
    plt.legend()
    _save(path)

    path2 = figs / "cohomology_memory_layers.png"
    dims1 = [1, 2, 1]
    dims2 = [1, 4, 6, 4, 1]
    dims3 = [global_glue["layer_dimensions"][str(k)] for k in range(7)]
    plt.figure(figsize=(9.5, 5.2))
    plt.plot(range(len(dims1)), dims1, marker="o", label="1 komórka")
    plt.plot(range(len(dims2)), dims2, marker="o", label="2 komórki")
    plt.plot(range(len(dims3)), dims3, marker="o", label="3 komórki")
    plt.xlabel("warstwa pamięci / stopień")
    plt.ylabel("wymiar warstwy")
    plt.title("Ta sama reguła złożenia generuje kolejne piętra pamięci")
    plt.legend()
    _save(path2)

    path3 = figs / "primitive_relation_cells_weight_circles.png"
    relations = global_glue["primitive_relation_cells"]
    xs = np.arange(len(relations))
    ratios = [1 + row["root_modulus_max_relative_error"] for row in relations]
    targets = [1.0] * len(relations)
    labels = ["×".join(row["subset"]) for row in relations]
    plt.figure(figsize=(10.5, 5.1))
    plt.scatter(xs, ratios, s=55, label="mody relacyjne / promień Weila")
    plt.axhline(1.0, linestyle="--", label="promień docelowy")
    plt.xticks(xs, labels, rotation=20, ha="right")
    plt.ylabel("|λ| / q^(w/2)")
    plt.title("Komórki relacyjne trafiają na własne okręgi wag")
    plt.legend()
    _save(path3)

    path4 = figs / "polarization_duality_control.png"
    local_min = [cell["polarization_min_eigenvalue"] for cell in summary["local_cells"]]
    relation_min = [row["polarization_min_eigenvalue"] for row in relations]
    values = local_min + relation_min + [summary["controls"]["off_circle_polarization_min_eigenvalue"]]
    names = [cell["anonymous_id"] for cell in summary["local_cells"]] + labels + ["dualność bez dodatniości"]
    plt.figure(figsize=(11, 5.2))
    plt.bar(np.arange(len(values)), values)
    plt.axhline(0.0, linestyle="--")
    plt.xticks(np.arange(len(values)), names, rotation=25, ha="right")
    plt.ylabel("najmniejsza wartość własna polaryzacji")
    plt.title("Dualność wyznacza pary; dodatniość decyduje o legalności centrum")
    _save(path4)

    path5 = figs / "zeros_reconstruct_prime_memory.png"
    rows = summary["riemann_boundary"]["explicit_formula_rows"]
    counts = [r["positive_zeros_used"] for r in rows]
    rmse = [r["psi_rmse"] for r in rows]
    r2 = [r["fluctuation_r2"] for r in rows]
    plt.figure(figsize=(8.8, 5.0))
    plt.plot(counts, rmse, marker="o", label="RMSE pamięci prime-power")
    plt.plot(counts, r2, marker="s", label="R² fluktuacji")
    plt.xlabel("liczba dodatnich zer")
    plt.title("Globalne mody coraz lepiej odtwarzają lokalną pamięć pierwszych")
    plt.legend()
    _save(path5)

    path6 = figs / "functional_equation_completion.png"
    vals = [
        summary["riemann_boundary"]["raw_zeta_duality_min_relative_mismatch"],
        summary["riemann_boundary"]["xi_functional_equation_max_relative_error"],
    ]
    plt.figure(figsize=(7.5, 4.8))
    plt.bar(["surowa ζ", "ukończona ξ"], vals)
    plt.yscale("log")
    plt.ylabel("względny defekt dualności")
    plt.title("Komórka archimedesowa jest częścią globalnego sklejenia")
    _save(path6)

    return {
        "global_counts": path,
        "layers": path2,
        "weight_circles": path3,
        "polarization": path4,
        "prime_memory": path5,
        "completion": path6,
    }


def _img_data(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def make_html(summary: dict, figures: dict[str, Path], path: Path) -> None:
    verdict = summary["verdict"]
    rels = summary["global_glue"]["primitive_relation_cells"]
    cards = "".join(
        f"<div class='cell'><b>{' × '.join(r['subset'])}</b><span>waga {r['weight']}</span>"
        f"<span>wymiar {r['dimension']}</span><span>błąd holdout {r['holdout_trace_max_relative_error']:.2e}</span></div>"
        for r in rels
    )
    criteria = "".join(
        f"<tr><td>{row['criterion']}</td><td class='ok'>{'PASS' if row['pass'] else 'FAIL'}</td><td><code>{str(row['value'])[:100]}</code></td></tr>"
        for row in summary["criteria"]
    )
    images = "".join(
        f"<section><h2>{title}</h2><img src='data:image/png;base64,{_img_data(figures[key])}'></section>"
        for key, title in [
            ("global_counts", "Warstwowe złożenie"),
            ("layers", "Pamięć wchodzi w górę"),
            ("weight_circles", "Nowe komórki relacyjne"),
            ("polarization", "Polaryzacja Weila"),
            ("completion", "Komórka archimedesowa"),
            ("prime_memory", "Zera jako globalna pamięć"),
        ]
    )
    html = f"""<!doctype html>
<html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>MRK v0.22 — Global Cell Zeta Glue</title>
<style>
body{{margin:0;background:#0b0e14;color:#e8edf5;font:16px/1.55 system-ui,Segoe UI,sans-serif}}
main{{max-width:1180px;margin:auto;padding:28px}}h1{{font-size:clamp(2rem,5vw,4rem);line-height:1.02;margin:.2em 0}}
.hero{{padding:34px;border:1px solid #2b3446;border-radius:24px;background:linear-gradient(145deg,#141a26,#0d1119)}}
.verdict{{display:inline-block;padding:10px 15px;border-radius:999px;background:#173425;color:#baf5cf;font-weight:700}}
.eq{{font:1.25rem Georgia,serif;text-align:center;padding:18px;margin:20px 0;border-left:3px solid #8294ff;background:#111826}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}.cell{{padding:16px;border:1px solid #2b3446;border-radius:16px;background:#101622;display:grid;gap:4px}}
.cell span{{color:#aeb9cc}}section{{margin:42px 0;padding:22px;border:1px solid #242d3d;border-radius:20px;background:#0f141e}}img{{width:100%;border-radius:12px;background:white}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #283144;text-align:left}}.ok{{color:#8ee3ad;font-weight:700}}code{{color:#c7d2fe}}.warn{{color:#ffd48a}}
</style></head><body><main>
<div class='hero'><span class='verdict'>{verdict}</span><h1>Matematyka jako pamięć, która kompiluje następną pamięć</h1>
<p>Trzy anonimowe komórki zostały skompilowane z bezpośrednich zliczeń nad ciałem skończonym. Ta sama reguła złożenia utworzyła pamięci parowe, następnie pamięć potrójną, a na końcu pełną warstwową zetę.</p>
<div class='eq'>lokalne ślady → pamięci dualne → tensor relacji → nowe mody → polaryzacja → globalna zeta</div></div>
<h2>Komórki, które nie istniały osobno</h2><div class='grid'>{cards}</div>
{images}
<section><h2>Granica klasycznej RH</h2><p>Ukończenie ξ odtwarza dualność z defektem <b>{summary['riemann_boundary']['xi_functional_equation_max_relative_error']:.2e}</b>, lecz pakiet nie konstruuje kanonicznej dodatniej formy dla wszystkich legalnych pytań. Status: <b class='warn'>{summary['riemann_boundary']['classical_rh_status']}</b>.</p></section>
<section><h2>Kryteria</h2><table><tr><th>Kryterium</th><th>Wynik</th><th>Wartość</th></tr>{criteria}</table></section>
</main></body></html>"""
    path.write_text(html, encoding="utf-8")


def write_outputs(summary: dict, root: Path) -> dict[str, Path]:
    out = root / "outputs" / "default_run"
    out.mkdir(parents=True, exist_ok=True)
    figures = make_figures(summary, out)
    write_csv(out / "criteria.csv", summary["criteria"])
    count_rows = []
    ids = [c["anonymous_id"] for c in summary["local_cells"]]
    for idx in range(len(summary["generator_audit"]["triple_stream"])):
        row = {"n": idx + 1}
        for cell_id in ids:
            row[cell_id] = summary["generator_audit"]["streams"][cell_id][idx]
        row["PAIR_AB"] = summary["generator_audit"]["pair_stream"][idx]
        row["GLOBAL_ABC"] = summary["generator_audit"]["triple_stream"][idx]
        count_rows.append(row)
    write_csv(out / "direct_point_counts.csv", count_rows)
    write_csv(out / "memory_layer_audit.csv", list(summary["global_glue"]["layer_trace_rows"]))
    write_csv(out / "primitive_relation_cells.csv", list(summary["global_glue"]["primitive_relation_cells"]))
    write_csv(out / "explicit_formula_reconstruction_stats.csv", list(summary["riemann_boundary"]["explicit_formula_rows"]))
    html = out / "GLOBAL_ZETA_GLUE_INTERPRETER.html"
    make_html(summary, figures, html)
    return {"html": html, **figures}
