from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from Bio.PDB import MMCIFParser, PDBParser, PPBuilder

from .io_utils import sha256_file, write_json


def extract_longest_backbone(path: Path) -> list[tuple[float, float]]:
    parser = MMCIFParser(QUIET=True) if path.suffix.lower() == ".cif" else PDBParser(QUIET=True)
    structure = parser.get_structure(path.stem, str(path))
    model = next(structure.get_models())
    candidates: list[list[tuple[float, float]]] = []
    for peptide in PPBuilder().build_peptides(model):
        values = [
            (float(phi), float(psi))
            for phi, psi in peptide.get_phi_psi_list()
            if phi is not None and psi is not None
        ]
        if values:
            candidates.append(values)
    if not candidates:
        raise ValueError(f"no usable backbone torsions in {path}")
    return max(candidates, key=len)


def build_torsion_table(structure_root: Path, output_csv: Path, receipt_json: Path) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    for path in sorted(structure_root.iterdir()):
        if path.suffix.lower() not in {".pdb", ".cif", ".mmcif"}:
            continue
        torsions = extract_longest_backbone(path)
        sources.append({
            "sequence_id": path.stem.upper(),
            "path": path.name,
            "sha256": sha256_file(path),
            "usable_residues": len(torsions),
            "selection": "longest PPBuilder peptide in first structural model",
        })
        for position, (phi, psi) in enumerate(torsions):
            rows.append({
                "sequence_id": path.stem.upper(),
                "position": position,
                "phi": phi,
                "psi": psi,
                "source_file": path.name,
            })
    frame = pd.DataFrame(rows)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_csv, index=False)
    receipt = {
        "source_count": len(sources),
        "sequence_count": len(sources),
        "row_count": len(frame),
        "sources": sources,
        "output_path": output_csv.name,
        "method": "experimental/project-archive structures; first model; longest continuous peptide; internal residues with both phi and psi",
    }
    write_json(receipt_json, receipt)
    return receipt
