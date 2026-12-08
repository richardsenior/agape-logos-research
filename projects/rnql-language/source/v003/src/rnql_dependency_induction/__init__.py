"""RNQL dependency induction v0.2.1.

The package learns *unnamed relational profiles* from dependency trees.  A
separate, frozen anchor registry may orient those profiles toward the formal
operators of RNQL v0.1.  Corpus frequency never assigns mathematical meaning
to a prime.
"""

from .model import (
    CorpusStats,
    DependencyProfile,
    EvaluationSummary,
    LexemeKey,
    Sentence,
    Status,
    Token,
)
from .conllu import parse_conllu, parse_conllu_file
from .profiles import ProfileBuilder
from .retrieval import evaluate_retrieval, histogram_intersection
from .grounding import inherited_domain_frontier, semantic_promotion_gate

__all__ = [
    "CorpusStats",
    "DependencyProfile",
    "EvaluationSummary",
    "LexemeKey",
    "ProfileBuilder",
    "Sentence",
    "Status",
    "Token",
    "evaluate_retrieval",
    "histogram_intersection",
    "inherited_domain_frontier",
    "parse_conllu",
    "parse_conllu_file",
    "semantic_promotion_gate",
]

__version__ = "0.2.1"
