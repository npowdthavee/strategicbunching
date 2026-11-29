from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot():
    out=Path(__file__).resolve().parent/'period_results';r=pd.read_csv(out/'period_estimates.csv')
    labels=['2016–2019','2020–2025','Later minus earlier'];keys=['2016-2019','2020-2025','post_minus_pre']
    fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
    for ax,direction in zip(axes,['upgrade','downgrade']):
        for spec,offset,marker,color,label in [('main',-.1,'o','black','Initial matching'),('strict_sjr',.1,'s','.5','Closer SJR matching')]:
            d=r[(r.specification==spec)&(r.horizon==1)&(r.outcome=='thai_articles')&(r.direction==direction)].set_index('comparison').loc[keys]
            ax.errorbar(d.estimate,np.arange(3)+offset,xerr=[d.estimate-d.ci_low,d.ci_high-d.estimate],fmt=marker,color=color,capsize=3,label=label)
        ax.axvline(0,color='.7',lw=1);ax.set_title('Upward crossings' if direction=='upgrade' else 'Downward crossings');ax.set_xlabel('Matched change in annual Thai article count');ax.set_yticks(np.arange(3),labels);ax.spines[['top','right']].set_visible(False)
    axes[0].invert_yaxis();axes[1].legend(frameon=False,fontsize=9)
    fig.tight_layout();fig.savefig(out/'period_comparison.pdf');fig.savefig(out/'period_comparison.png',dpi=160);plt.close(fig)
if __name__=='__main__':plot()
