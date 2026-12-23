"""Reproduce the oats nitrogen-response report. Run from any working directory."""
from pathlib import Path
import csv, hashlib, json, math, statistics as st
from datetime import datetime, timezone
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT
OUT.mkdir(exist_ok=True)
raw = (ROOT / 'oats.csv').read_bytes()
records = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
assert len(records) == 72, 'Expected 72 observations'
rows = [dict(block=r['B'], variety=r['V'].replace('Golden.rain', 'Golden Rain'), nitrogen=float(r['N'].replace('cwt','')), yield_value=float(r['Y'])) for r in records]
assert all(math.isfinite(r['yield_value']) and r['yield_value'] >= 0 for r in rows)
blocks = sorted({r['block'] for r in rows})
varieties = sorted({r['variety'] for r in rows})
doses = sorted({r['nitrogen'] for r in rows})
assert len(blocks)==6 and len(varieties)==3 and doses==[0,.2,.4,.6]
counts=Counter((r['block'],r['variety'],r['nitrogen']) for r in rows)
assert len(counts)==72 and all(v==1 for v in counts.values())
block_means={(b,n):st.mean(r['yield_value'] for r in rows if r['block']==b and r['nitrogen']==n) for b in blocks for n in doses}
means=[st.mean(block_means[b,n] for b in blocks) for n in doses]
T5=2.570581835636305 # two-sided 95% Student t critical value, df=5
summary=[]
for n,m in zip(doses,means):
    sd=st.stdev(block_means[b,n] for b in blocks)
    half=T5*sd/math.sqrt(6)
    summary.append(dict(nitrogen=n,mean=m,block_sd=sd,ci_low=m-half,ci_high=m+half))
diffs=[block_means[b,.6]-block_means[b,0] for b in blocks]
diff=st.mean(diffs); se=st.stdev(diffs)/math.sqrt(6)
contrast=dict(mean_difference=diff,ci_low=diff-T5*se,ci_high=diff+T5*se,percent_change=100*diff/means[0],block_differences=dict(zip(blocks,diffs)))
result=dict(n=72,blocks=6,varieties=3,nitrogen_levels=doses,summary=summary,contrast=contrast,sha256=hashlib.sha256(raw).hexdigest(),source='https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/MASS/oats.csv',generated_utc=datetime.now(timezone.utc).isoformat(),method='Average varieties within each block; paired high-vs-zero contrast across six blocks; t interval df=5.')
(OUT/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'treatment-summary.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=summary[0].keys());writer.writeheader();writer.writerows(summary)
with (OUT/'block-contrasts.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['block','yield_at_0','yield_at_0.6','difference']);w.writerows([b,block_means[b,0],block_means[b,.6],d] for b,d in zip(blocks,diffs))
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
fig,ax=plt.subplots(figsize=(8,4.6))
for v,color in zip(varieties,['#157c71','#d27822','#416dc0']):
    ym=[st.mean(r['yield_value'] for r in rows if r['variety']==v and r['nitrogen']==n) for n in doses]
    ax.plot(doses,ym,'o-',label=v,color=color,lw=2)
ax.set(xlabel='Nitrogen treatment (cwt/acre; original units)',ylabel='Yield (quarter-lb per subplot)',xticks=doses,title='Variety means across six blocks (descriptive)')
ax.legend(frameon=False);ax.grid(alpha=.15);fig.tight_layout();fig.savefig(OUT/'dose-response.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.6))
ax.bar(blocks,diffs,color='#157c71',width=.6)
ax.axhline(diff,color='#d27822',label=f'Mean paired difference: {diff:.2f}')
ax.set(xlabel='Block (each value averages three varieties)',ylabel='Yield difference (quarter-lb per subplot)',title='Highest nitrogen (0.6) minus zero nitrogen')
ax.legend(frameon=False);ax.grid(axis='y',alpha=.15);fig.tight_layout();fig.savefig(OUT/'block-contrast.png');plt.close(fig)
table=''.join(f'<tr><td>{r["nitrogen"]:.1f}</td><td>{r["mean"]:.2f}</td><td>{r["block_sd"]:.2f}</td><td>{r["ci_low"]:.2f}–{r["ci_high"]:.2f}</td></tr>' for r in summary)
raw_table=''.join(f'<tr data-variety="{r["variety"]}"><td>{r["block"]}</td><td>{r["variety"]}</td><td>{r["nitrogen"]:.1f}</td><td>{r["yield_value"]:.0f}</td></tr>' for r in rows)
template=(ROOT/'page-template.html').read_text(encoding='utf-8')
values={'@@MEAN0@@':f'{means[0]:.2f}','@@MEAN6@@':f'{means[-1]:.2f}','@@DIFF@@':f'{diff:.2f}','@@PCT@@':f'{contrast["percent_change"]:.1f}','@@CI@@':f'{contrast["ci_low"]:.2f}–{contrast["ci_high"]:.2f}','@@SUMMARY@@':table,'@@ROWS@@':raw_table,'@@HASH@@':result['sha256']}
for k,v in values.items():template=template.replace(k,v)
(ROOT/'index.html').write_text(template,encoding='utf-8')
from html.parser import HTMLParser
class LinkChecker(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key,value in attrs:
            if key in ('href','src') and not value.startswith(('http','#')):
                assert (ROOT/value).is_file(), f'Missing local link: {value}'
LinkChecker().feed(template)
assert '@@' not in template
print(json.dumps(result,ensure_ascii=False,indent=2))
