"""Scientific figure from the new, independently computed audit results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
data = json.loads((HERE.parent / 'runs/audit/dna_sequence_results.json').read_text())
actual = data['true_orient']
null = data['shuffle_controls_aggregate']
out = HERE.parent / 'runs/figures'
out.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig, ax = plt.subplots(figsize=(8.8,4.35))
x = [r['layer'] for r in actual]
ax.fill_between(x,[r['null_twin_fraction_min'] for r in null],
                [r['null_twin_fraction_max'] for r in null],
                color='0.82',hatch='///',edgecolor='0.7',linewidth=0.4,
                label='Zakres 20 losowych przestawień')
ax.plot(x,[r['null_twin_fraction_mean'] for r in null], '--s',
        color='0.45',linewidth=1.6,markersize=5,label='Średnia 20 przestawień')
ax.plot(x,[r['twin_given_active'] for r in actual],'-o',color='black',
        linewidth=1.8,markersize=5,label='Oryginalna kolejność liczb pierwszych')
ax.set_xticks(x,[f"{r['layer']}\nN={r['n']:,}".replace(',',' ') for r in actual])
ax.set_xlabel('Warstwa; N oznacza wszystkie komórki przed usunięciem 00',labelpad=10)
ax.set_ylabel('Udział 11 wśród komórek aktywnych')
ax.set_ylim(0,0.88)
ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',color='0.9',linewidth=0.7)
ax.set_axisbelow(True)
ax.legend(loc='upper left',frameon=False,fontsize=8.8)
ax.annotate('Warstwa 1: 39,04% vs 37,60%',xy=(1,actual[1]['twin_given_active']),
            xytext=(1.48,0.28),fontsize=9,
            arrowprops={'arrowstyle':'-','color':'0.25','linewidth':0.8})
fig.suptitle('Wzrost udziału 11 występuje także po przetasowaniu kodu',
             fontsize=12,fontweight='bold',x=0.08,ha='left')
fig.text(0.08,0.015,'Ta sama reguła orient; zachowane liczności 00/01/10/11. Pasmo to min–max kontroli, nie przedział ufności.',fontsize=8,color='0.3')
fig.subplots_adjust(left=0.095,right=0.985,bottom=0.20,top=0.88)
fig.savefig(out/'dna_kontrola_kolejnosci.png',dpi=180)
fig.savefig(out/'dna_kontrola_kolejnosci.pdf')
plt.close(fig)
print(out/'dna_kontrola_kolejnosci.png')
