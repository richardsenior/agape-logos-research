"""Public synthetic fixture; it does NOT replace the omitted private 10k corpus.

The original RelationalCorpus constructor reads a package-level split manifest.
For this example only, unittest.mock provides the explicitly declared synthetic
split. The research kernel is unmodified; NativeRuntime receives the corpus
through its public constructor argument.
"""
from pathlib import Path
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source/v003/src'))
from relational_native_query_language import ask, NativeRuntime
from relational_native_query_language import corpus as corpus_module
from relational_native_query_language.corpus import CorpusRecord, RelationalCorpus
from relational_native_query_language.renderer_pl import render_answer

sentences=(
 ('PUBLIC_TRAIN','obserwator mierzy różnicę między stanami'),
 ('PUBLIC_TRAIN','pamięć zachowuje kolejność działań'),
 ('PUBLIC_TRAIN','operator zmienia stan układu'),
 ('PUBLIC_TRAIN','czujnik obserwuje stan układu'),
 ('PUBLIC_HOLDOUT','obserwator zachowuje pamięć pomiaru'),
 ('PUBLIC_HOLDOUT','operator mierzy różnicę stanów'),
)
records=tuple(CorpusRecord(i,sid,i,0,tuple(sentence.split())) for i,(sid,sentence) in enumerate(sentences))
manifest={'split':{'train_chat_ids':['PUBLIC_TRAIN'],'holdout_chat_ids':['PUBLIC_HOLDOUT']}}
with patch.object(corpus_module,'load_manifest',return_value=manifest):
    corpus=RelationalCorpus(records)
runtime=NativeRuntime(corpus=corpus)
print('DEMO SYNTETYCZNE: sześć jawnych zdań, nie historyczny korpus 10 000 słów.\n')
for question in (
 'Co znaczy 2 jako operator?',
 'Co znaczy 2 jako kod korpusu?',
 'Co znaczy 6 jako P3 po P2 na węzłach w przepływie gradientowym?',
):
    answer=ask(question,runtime=runtime)
    assert answer.decision.value=='PASS'
    print(question)
    print(render_answer(answer))
    print()
