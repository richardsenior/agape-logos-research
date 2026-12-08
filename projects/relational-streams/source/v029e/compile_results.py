#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import networkx as nx

from src.core import read_json, write_json


def save_chart(path: Path, x: list[float], y: list[float], xlabel: str, ylabel: str, title: str) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(x, y, marker="o")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.set_ylim(-0.03, 1.03)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, format="svg")
    plt.close(fig)


def write_pipeline_svg(path: Path) -> None:
    boxes = [
        ("Surowe strumienie", "nieprzezroczyste stany + bit"),
        ("Łoże relacyjne", "wzajemne, powtarzalne przejścia"),
        ("Faktoryzacja", "K₄ □ K₄ □ K₄"),
        ("Pętla H", "odkryta jako stabilna permutacja"),
        ("Samodekompozycja", "K=H³, R=H⁴, H=KR"),
        ("Włókno", "holonomia orbitowa Z₂"),
    ]
    width, height = 1500, 360
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<style>text{font-family:DejaVu Sans,sans-serif}.t{font-size:23px;font-weight:700}.s{font-size:16px}.a{stroke:#333;stroke-width:2;fill:none;marker-end:url(#m)}</style>',
             '<defs><marker id="m" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#333"/></marker></defs>']
    box_w, gap, x0, y0 = 205, 38, 25, 115
    for i, (title, sub) in enumerate(boxes):
        x = x0 + i * (box_w + gap)
        parts.append(f'<rect x="{x}" y="{y0}" rx="18" ry="18" width="{box_w}" height="125" fill="#f5f5f5" stroke="#333" stroke-width="2"/>')
        parts.append(f'<text x="{x+box_w/2}" y="{y0+43}" text-anchor="middle" class="t">{title}</text>')
        words = sub.split()
        line1 = " ".join(words[:max(1,len(words)//2)])
        line2 = " ".join(words[max(1,len(words)//2):])
        parts.append(f'<text x="{x+box_w/2}" y="{y0+78}" text-anchor="middle" class="s">{line1}</text>')
        parts.append(f'<text x="{x+box_w/2}" y="{y0+103}" text-anchor="middle" class="s">{line2}</text>')
        if i < len(boxes)-1:
            parts.append(f'<line x1="{x+box_w}" y1="{y0+62}" x2="{x+box_w+gap-8}" y2="{y0+62}" class="a"/>')
    parts.append('<text x="750" y="50" text-anchor="middle" font-size="30" font-family="DejaVu Sans" font-weight="700">MRK v0.29E — narodziny kodu z surowego strumienia</text>')
    parts.append('<text x="750" y="310" text-anchor="middle" font-size="19" font-family="DejaVu Sans">Żaden etap nie jest awansowany, dopóki poprzedni nie przejdzie stabilności, transferu i domknięcia.</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts), encoding="utf-8")


def write_helix_svg(path: Path) -> None:
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="520" viewBox="0 0 1100 520">
<rect width="100%" height="100%" fill="white"/>
<defs><marker id="m" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#333"/></marker></defs>
<style>text{font-family:DejaVu Sans,sans-serif}.h{font-size:29px;font-weight:700}.b{font-size:23px}.s{font-size:18px}.a{stroke:#333;stroke-width:2.5;fill:none;marker-end:url(#m)}</style>
<text x="550" y="45" text-anchor="middle" class="h">Jedna pętla niesie własny dekoder</text>
<circle cx="220" cy="255" r="95" fill="#f5f5f5" stroke="#333" stroke-width="2"/>
<text x="220" y="245" text-anchor="middle" class="h">H</text><text x="220" y="280" text-anchor="middle" class="b">ord(H)=6</text>
<line x1="315" y1="230" x2="475" y2="145" class="a"/><text x="385" y="165" class="b">H³</text>
<line x1="315" y1="280" x2="475" y2="365" class="a"/><text x="385" y="355" class="b">H⁴</text>
<rect x="500" y="80" width="235" height="145" rx="20" fill="#f5f5f5" stroke="#333" stroke-width="2"/>
<text x="617" y="135" text-anchor="middle" class="h">K=H³</text><text x="617" y="175" text-anchor="middle" class="b">K²=I</text><text x="617" y="205" text-anchor="middle" class="s">dopełnienie, bez punktów stałych</text>
<rect x="500" y="295" width="235" height="145" rx="20" fill="#f5f5f5" stroke="#333" stroke-width="2"/>
<text x="617" y="350" text-anchor="middle" class="h">R=H⁴</text><text x="617" y="390" text-anchor="middle" class="b">R³=I</text><text x="617" y="420" text-anchor="middle" class="s">obrót trzech kierunków</text>
<line x1="735" y1="153" x2="895" y2="235" class="a"/><line x1="735" y1="367" x2="895" y2="285" class="a"/>
<rect x="905" y="190" width="165" height="130" rx="20" fill="#f5f5f5" stroke="#333" stroke-width="2"/>
<text x="987" y="240" text-anchor="middle" class="h">H=KR</text><text x="987" y="278" text-anchor="middle" class="b">=RK</text><text x="987" y="307" text-anchor="middle" class="s">dokładne domknięcie</text>
</svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    unblind = read_json(Path("results/UNBLIND_SCORE.json"))
    robustness = read_json(Path("results/ROBUSTNESS_AUDIT.json"))
    bed = read_json(Path("results/RELATIONAL_BED_EMERGENCE.json"))
    predictions = read_json(Path("results/PREDICTIONS.json"))

    summary = {
        "blind": {k: unblind[k] for k in ["world_count", "exact_worlds", "exact_world_accuracy", "axis_scores", "false_axis_birth"]},
        "relational_bed_emergence": {k: bed[k] for k in ["minimum_first_seal", "median_first_seal", "maximum_first_seal", "never_sealed", "by_budget"]},
        "robustness_frontiers": robustness["rows"],
        "input_aids_removed": [
            "no node_count", "no edge list", "no relation labels", "no d or q", "no candidate transformations",
            "no observed loop permutation", "no edge cocycle labels", "no session type labels",
        ],
    }
    write_json(Path("results/SUMMARY.json"), summary)

    with Path("results/BLIND_WORLD_SUMMARY.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["world_id", "private_tag", "predicted_overall", "predicted_geometry", "predicted_loop", "predicted_fiber", "world_exact"]
        writer = csv.DictWriter(fh, fieldnames=fields); writer.writeheader()
        for row in unblind["rows"]:
            writer.writerow({field: row.get(field) for field in fields})

    code_predictions = [p for p in predictions["predictions"] if p["loop"].get("verdict") == "SELF_DECOMPOSED_DUAL_HELIX_LOOP"]
    self_decomp = []
    for p in code_predictions:
        self_decomp.append({
            "world_id": p["world_id"],
            "loop_order": p["loop"]["analysis"].get("order"),
            "orbit_count": p["loop"].get("orbit_count"),
            "orbit_length_histogram": p["loop"].get("orbit_length_histogram"),
            "K_equals_H3": p["loop"]["self_decomposition"].get("K_equals_H3"),
            "R_equals_H4": p["loop"]["self_decomposition"].get("R_equals_H4"),
            "H_equals_KR_equals_RK": p["loop"]["self_decomposition"].get("H_equals_KR_equals_RK"),
            "fiber_verdict": p["fiber"].get("verdict"),
        })
    write_json(Path("results/SELF_DECOMPOSITION_CERTIFICATES.json"), {"certificates": self_decomp})

    method = {
        "filtration": [
            {"stage": "B0", "name": "opaque_state_vocabulary", "certificate": "state recurrence and saturation"},
            {"stage": "B1", "name": "reciprocal_relation", "certificate": "independent-session reciprocal support and temporal saturation"},
            {"stage": "B2", "name": "factorised_code_bed", "certificate": "exact Cartesian reconstruction K_q^square_d"},
            {"stage": "B3", "name": "context_loop", "certificate": "low-entropy stable permutation, holdout consensus, graph automorphism"},
            {"stage": "B4", "name": "self_decomposition", "certificate": "K=H^3, R=H^4, H=KR=RK"},
            {"stage": "B5", "name": "fiber_axis", "certificate": "stable nonzero orbit holonomy not removable by gauge"},
        ],
        "promotion_rule": "No later-stage object is promoted unless every earlier certificate is sealed.",
    }
    write_json(Path("results/METHOD_SCHEMA.json"), method)

    Path("results/KEY_EQUATIONS.md").write_text(r'''# Równania rdzenia v0.29E

## Relacja odzyskiwana ze strumienia

Dla niezależnych sesji `s` para stanów staje się kandydatem relacji tylko wtedy, gdy przejścia zachodzą stabilnie w obu kierunkach:

\[
E_{ij}=1
\quad\Longleftrightarrow\quad
\operatorname{support}_s(i\leftrightarrow j)\ge \tau_s
\;\land\;
\sum_s\min(c^s_{ij},c^s_{ji})\ge \tau_m.
\]

## Samodekompozycja pętli

\[
H^6=I,
\qquad
K=H^3,
\qquad
R=H^4,
\]

\[
K^2=I,
\qquad
R^3=I,
\qquad
H=KR=RK.
\]

## Oś ilorazowa

\[
X\longrightarrow X/\langle H\rangle,
\qquad
\#(X/\langle H\rangle)=12.
\]

## Włókno obserwowane w strumieniu

\[
\Delta z_t=z_{t+1}\oplus z_t.
\]

Dla orbity `O`:

\[
\operatorname{Hol}_O=\bigoplus_{x\in O}\chi(x).
\]

Zmiana gauge:

\[
\chi'(x)=\chi(x)\oplus f(x)\oplus f(Hx)
\]

nie zmienia holonomii. Gdy stabilna holonomia jest niezerowa, potrzebne jest podniesienie:

\[
\widetilde H(x,z)=(Hx,z\oplus\chi(x)),
\qquad z\in\mathbb Z_2.
\]
''', encoding="utf-8")

    Path("figures").mkdir(exist_ok=True)
    by_budget = bed["by_budget"]
    save_chart(Path("figures/01_RELATIONAL_BED_EMERGENCE.svg"), [x["budget_per_session"] for x in by_budget], [x["seal_rate"] for x in by_budget], "obserwacje na strumień", "odsetek pełnych certyfikatów", "Narodziny kodu wraz z dojrzewaniem łoża relacyjnego")
    for sweep, filename, title in [
        ("state_observation_noise", "02_STATE_NOISE_FRONTIER.svg", "Odporność na błędne obserwacje stanu"),
        ("background_jump_noise", "03_TRANSITION_NOISE_FRONTIER.svg", "Odporność relacji na losowe skoki"),
        ("fiber_observation_noise", "04_FIBER_NOISE_FRONTIER.svg", "Odporność holonomii na szum włókna"),
        ("loop_restart_context", "05_CONTEXT_WINDOW.svg", "Okno kontekstu: różnorodność kontra koherencja"),
    ]:
        data = [x for x in robustness["rows"] if x["sweep"] == sweep]
        save_chart(Path("figures") / filename, [x["value"] for x in data], [x["accuracy"] for x in data], "poziom parametru", "trafność pełnego certyfikatu", title)
    write_pipeline_svg(Path("figures/06_RAW_STREAM_TO_CODE_PIPELINE.svg"))
    write_helix_svg(Path("figures/07_SELF_DECOMPOSING_LOOP.svg"))

    graph = nx.DiGraph()
    nodes = [
        ("RAW", "surowe strumienie"), ("BED", "stabilna relacja"), ("H34", "K4 □ K4 □ K4"),
        ("H", "pętla H"), ("K", "K=H^3"), ("R", "R=H^4"), ("ORB", "12 orbit"),
        ("GAUGE", "RETURN_GAUGE"), ("Z2", "HOLONOMY_EXTEND_Z2"), ("C4", "TRANSFORM_EXTEND_C4"),
        ("NO", "NO_STABLE / INSUFFICIENT"), ("FUTURE6K", "zamrożona gałąź 6k±1"),
    ]
    for node, label in nodes: graph.add_node(node, label=label)
    for a, b, relation in [
        ("RAW","BED","reciprocal support"),("BED","H34","factorisation"),("H34","H","contextual transport"),
        ("H","K","power 3"),("H","R","power 4"),("K","ORB","quotient"),("R","ORB","quotient"),
        ("ORB","GAUGE","zero holonomy"),("ORB","Z2","nonzero stable holonomy"),("H","C4","order 12 control"),
        ("RAW","NO","insufficient/unstable"),("Z2","FUTURE6K","external test only"),
    ]: graph.add_edge(a,b,relation=relation)
    nx.write_graphml(graph, Path("results/MRK_RAW_STREAM_GENEALOGY.graphml"))
    print("compiled summaries and figures")


if __name__ == "__main__":
    main()
