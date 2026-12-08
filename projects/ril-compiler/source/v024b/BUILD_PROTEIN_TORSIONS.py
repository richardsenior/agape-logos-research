from pathlib import Path
from src.protein_torsions import build_torsion_table

ROOT = Path(__file__).resolve().parent
result = build_torsion_table(
    ROOT / "data/protein_structures",
    ROOT / "data/protein_backbone_torsions.csv",
    ROOT / "data/protein_backbone_torsions_receipt.json",
)
print(result)
