"""Descriptive Q2-to-Q1 transition check using the saved Scientometrics data.

Run from the directory containing the extracted handover:
python journal_transition_check/analyse_transitions.py --bundle Scientometrics_New_Thread_Handover
Requires pandas, numpy, matplotlib. No API calls, bootstrap inference or causal model.
The original source files are never modified.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FOCAL = {
    '21100240100': 'Sustainability', '62932': 'Energies',
    '21100828963': 'ACS Omega', '28520': 'Journal of High Energy Physics',
    '26370': 'Molecules', '21100200805': 'Scientific Reports',
    '21100374601': 'IEEE Access', '21100411756': 'Heliyon',
}

def growth(new, old):
    return (new / old - 1) * 100 if pd.notna(old) and old > 0 and pd.notna(new) else np.nan

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rawdir = a.bundle / 'raw_data'
    module = a.bundle / 'baseline_v2_code/bunching_tools.py'
    spec = importlib.util.spec_from_file_location('bt', module)
    bt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bt)

    papers, _ = bt.audit_inputs(rawdir, a.out / 'input_validation')
    papers = papers[papers.affil_country.eq('Thailand')].copy()
    assert len(papers) == 183419
    print('Rebuilding the final-version journal matches...', flush=True)
    ranks, _ = bt.load_rankings(rawdir, range(2016, 2026), rank_universe='quartile_labels')
    matched = bt.match_rankings(papers, ranks, audit_out=a.out / 'input_validation')
    matched = matched[matched.running_var.notna()].copy()
    assert len(matched) == 174790
    matched['source_id'] = matched.journal_id.str.removeprefix('source:')
    counts = matched.groupby(['source_id', 'year']).size().rename('thai_articles').reset_index()

    annual = []
    for year in range(2015, 2026):
        d = pd.read_csv(rawdir / f'scimagojr {year}.csv', sep=';', dtype=str).fillna('')
        d = d.rename(columns={'Sourceid':'source_id', 'Title':'title', 'Type':'type',
            'SJR Best Quartile':'official_best_quartile', 'Categories':'categories',
            f'Total Docs. ({year})':'world_documents', 'SJR':'sjr'})
        d['year'] = year
        d['title'] = d.title.str.strip()
        assert not d.source_id.duplicated().any()
        d['world_documents'] = pd.to_numeric(d.world_documents, errors='raise')
        annual.append(d[['source_id', 'year', 'title', 'type', 'official_best_quartile',
                         'world_documents', 'sjr', 'categories']])
    panel = pd.concat(annual, ignore_index=True).merge(counts, on=['source_id','year'],
                                                     how='left', validate='one_to_one')
    # A zero is observed within the retained matched sample only; 2015 is unavailable.
    observed = panel.year.ge(2016)
    panel.loc[observed, 'thai_articles'] = panel.loc[observed, 'thai_articles'].fillna(0)
    total_thai = papers.groupby('year').size()
    total_matched = matched.groupby('year').size()
    panel['all_thai_sample_articles'] = panel.year.map(total_thai)
    panel['matched_thai_sample_articles'] = panel.year.map(total_matched)
    panel['pct_of_all_thai_sample'] = 100 * panel.thai_articles / panel.all_thai_sample_articles
    panel['thai_articles_per_1000_world_documents'] = 1000 * panel.thai_articles / panel.world_documents.replace(0, np.nan)
    panel = panel.sort_values(['source_id','year'])
    focal = panel[panel.source_id.isin(FOCAL)].copy()
    focal['short_title'] = focal.source_id.map(FOCAL)
    focal.to_csv(a.out/'focal_journal_annual_counts.csv', index=False)

    # Inspect official-label transitions, with prior and following Thai publication years.
    indexed = panel.set_index(['source_id','year'])
    transitions = []
    for row in panel[panel.year.between(2017, 2024) & panel.type.str.lower().eq('journal') &
                     panel.official_best_quartile.eq('Q1')].itertuples(index=False):
        prior_key = (row.source_id, row.year-1)
        if prior_key not in indexed.index:
            continue
        prev = indexed.loc[prior_key]
        if prev.official_best_quartile != 'Q2':
            continue
        following = indexed.loc[(row.source_id, row.year+1)] if (row.source_id, row.year+1) in indexed.index else None
        item = dict(source_id=row.source_id, title=row.title, transition_ranking_year=row.year,
                    thai_previous=prev.thai_articles, thai_transition=row.thai_articles,
                    thai_following=following.thai_articles if following is not None else np.nan,
                    world_previous=prev.world_documents, world_transition=row.world_documents,
                    world_following=following.world_documents if following is not None else np.nan,
                    following_quartile=following.official_best_quartile if following is not None else '',
                    thai_pct_change=growth(row.thai_articles, prev.thai_articles),
                    world_pct_change=growth(row.world_documents, prev.world_documents),
                    thai_national_share_pct_change=growth(row.pct_of_all_thai_sample, prev.pct_of_all_thai_sample),
                    thai_world_rate_pct_change=growth(row.thai_articles_per_1000_world_documents,
                                                     prev.thai_articles_per_1000_world_documents))
        transitions.append(item)
    events = pd.DataFrame(transitions)
    events.to_csv(a.out/'all_official_Q2_to_Q1_transitions_2017_2024.csv', index=False)
    meaningful = events[events.thai_previous.ge(20)].sort_values('thai_previous', ascending=False)
    meaningful.to_csv(a.out/'transitions_with_at_least_20_prior_thai_articles.csv', index=False)
    chosen = events[events.source_id.isin(FOCAL)].copy()
    chosen.to_csv(a.out/'focal_Q2_to_Q1_transitions.csv', index=False)

    s = focal[focal.source_id.eq('21100240100') & focal.year.ge(2016)].set_index('year')
    assert s.thai_articles.astype(int).to_list() == [9,12,22,44,76,170,266,205,121,132]
    # Independent direct raw-title verification for Sustainability.
    raw_s = papers[papers.journal.str.fullmatch(r'Sustainability(?: \(?Switzerland\)?)?', case=False, na=False)]
    assert raw_s.groupby('year').size().reindex(s.index).eq(s.thai_articles).all()
    assert s.loc[2019,'official_best_quartile']=='Q2' and s.loc[2020,'official_best_quartile']=='Q1'

    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'ps.fonttype':42})
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.5))
    axs[0].plot(s.index, s.thai_articles, 'o-', color='black', lw=1.7, ms=4)
    axs[0].set_title('A. Thai publications in Sustainability', loc='left', fontsize=11)
    axs[0].set_ylabel('Unique Thai-affiliated articles')
    for year in [2019,2020,2021,2022,2025]:
        val=s.loc[year,'thai_articles']; axs[0].annotate(str(int(val)), (year,val), xytext=(0,8),
                                                       textcoords='offset points', ha='center', fontsize=9)
    axs[0].set_ylim(0,305)
    for col,label,style,marker,color in [
        ('thai_articles','Thai articles in Sustainability','-','o','black'),
        ('world_documents','Worldwide documents in Sustainability','--','s','0.4'),
        ('all_thai_sample_articles','All Thai articles in the dataset',':','^','0.6')]:
        axs[1].plot(s.index,100*s[col]/s.loc[2019,col],linestyle=style,marker=marker,
                    color=color,ms=3.5,lw=1.6,label=label)
    axs[1].set_title('B. Growth relative to 2019', loc='left', fontsize=11)
    axs[1].set_ylabel('Index (2019 = 100)')
    axs[1].legend(frameon=False, fontsize=8, loc='upper left')
    for ax in axs:
        ax.axvline(2020,color='0.5',lw=1,linestyle='--',zorder=0)
        ax.set_xlabel('Publication / annual ranking year')
        ax.set_xticks(range(2016,2026)); ax.tick_params(axis='x',rotation=45)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.15)
    note=('Note: The vertical line marks 2020, the first Q1 year in the saved official SCImago best-quartile labels. '
          'It is not a verified announcement date. Thai counts are deduplicated Scopus articles involving at least one Thai affiliation. '
          'Worldwide counts are SCImago Total Docs. and include other document types; the comparison is descriptive.')
    fig.subplots_adjust(bottom=.31,top=.89,wspace=.25)
    fig.text(.07,.12,'\n'.join(textwrap.wrap(note,151)),ha='left',va='top',fontsize=8)
    fig.savefig(a.out/'Sustainability_Q2_Q1_publication_trends.pdf',bbox_inches='tight')
    fig.savefig(a.out/'Sustainability_Q2_Q1_publication_trends.png',dpi=160,bbox_inches='tight')
    plt.close(fig)

    summary = {
        'country':'Thailand', 'matched_articles':len(matched), 'unique_input_articles':len(papers),
        'ranking_definition':'Official annual SJR Best Quartile; not reconstructed percentiles',
        'sustainability_transition_year':2020,
        'sustainability_growth_2019_2020_pct':growth(s.loc[2020,'thai_articles'],s.loc[2019,'thai_articles']),
        'sustainability_world_growth_2019_2020_pct':growth(s.loc[2020,'world_documents'],s.loc[2019,'world_documents']),
        'sustainability_growth_2019_2022_pct':growth(s.loc[2022,'thai_articles'],s.loc[2019,'thai_articles']),
        'sustainability_world_growth_2019_2022_pct':growth(s.loc[2022,'world_documents'],s.loc[2019,'world_documents']),
        'all_official_transitions_2017_2024':len(events),
        'transitions_with_any_thai_in_previous_or_transition_year':int(((events.thai_previous+events.thai_transition)>0).sum()),
        'transitions_with_at_least_20_prior_thai_articles':len(meaningful),
        'positive_count_changes_in_that_subset':int(meaningful.thai_pct_change.gt(0).sum()),
        'valid_world_relative_changes_in_that_subset':int(meaningful.thai_world_rate_pct_change.notna().sum()),
        'positive_world_relative_changes_in_that_subset':int(meaningful.thai_world_rate_pct_change.gt(0).sum()),
        'median_thai_count_pct_change_in_that_subset':float(meaningful.thai_pct_change.median()),
        'median_thai_world_rate_pct_change_in_that_subset':float(meaningful.thai_world_rate_pct_change.median()),
        'inference':'Descriptive only; no statistical significance or causal effect estimated.',
    }
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2))
    hashes = {str(p.relative_to(a.bundle)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in [module,rawdir/'papers_thailand.csv',*sorted(rawdir.glob('scimagojr *.csv'))]}
    (a.out/'input_sha256.json').write_text(json.dumps(hashes,indent=2))
    print(json.dumps(summary,indent=2))
    print(chosen.to_string(index=False))
    print(s[['official_best_quartile','thai_articles','world_documents','pct_of_all_thai_sample',
             'thai_articles_per_1000_world_documents']].to_string())

if __name__ == '__main__':
    main()
