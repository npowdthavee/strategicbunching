from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'New_Results_Explained.pdf'
body=ParagraphStyle('body',fontName='Times-Roman',fontSize=12,leading=15,spaceAfter=9)
head=ParagraphStyle('head',parent=body,fontName='Times-Bold',spaceBefore=3,spaceAfter=12,keepWithNext=True)
cell=ParagraphStyle('cell',parent=body,leading=14,spaceAfter=0)
story=[]
def p(text):story.append(Paragraph(text,body))
def h(text):story.append(Paragraph(text,head))
def page(title):
 if story:story.append(PageBreak())
 h(title)
def table(headers,rows,widths):
 data=[[Paragraph('<b>'+escape(str(x))+'</b>',cell) for x in headers]]
 data += [[Paragraph(str(x),cell) for x in row] for row in rows]
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LINEABOVE',(0,0),(-1,0),.7,colors.black),('LINEBELOW',(0,0),(-1,0),.5,colors.black),('LINEBELOW',(0,-1),(-1,-1),.7,colors.black),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.append(t);story.append(Spacer(1,10))
def ci(r,digits=3):return f'{r.estimate:.{digits}f}<br/>[{r.ci_low:.{digits}f}, {r.ci_high:.{digits}f}]'
def read(name):return pd.read_csv(ROOT/name)
long={k:read('quartile_transition_analysis/results/'+f) for k,f in [('Initial','estimates.csv'),('Closer SJR','strict_sjr_estimates.csv')]}
period=read('quartile_transition_analysis/period_results/period_estimates.csv')
world=read('worldwide_volume_benchmark/results/window_comparisons_ci.csv')
wdiff=read('worldwide_volume_benchmark/results/period_differences_ci.csv')
labels={'upgrade':'Upward','downgrade':'Downward'}

page('New results explained: Scientometrics second R&amp;R')
p('Prepared for Nattavudh (Nick) Powdthavee | Updated 19 November 2026')
p('This report brings together the analyses and audits completed during the second revise-and-resubmit. It explains what each exercise asks, what was calculated, what the results mean, and which referee concerns it informs. It is a guide to the evidence in the handover package, not a revised manuscript or a claim that all referee requests have been completed.')
h('What the new work establishes')
p('The larger usable Thai sample mainly reflects the recovery of the omitted 2025 ranking year. The change in the earlier-period bunching estimate has a different explanation: restricting the percentile-ranking population changes where journals sit and lowers the fitted benchmark near the boundary. Both changes have been traced and independently checked.')
p('The new journal-transition comparisons show changes in Thai publication counts around movements across the v2 boundary. The association following upward crossings is more positive in the later period. The worldwide-volume check also finds greater later-period concentration relative to its own benchmark. These findings supplement the original distributional analysis, but answer different questions and cannot replace its registered temporal test.')
table(['Exercise','Question'],[
 ['Version audit','Why did the sample and estimates change between v1 and v2?'],
 ['Journal trajectories and matched transitions','How do Thai counts change within journals when their classification or reconstructed band changes?'],
 ['Period comparison','Does the crossing-associated change differ between the earlier and later periods?'],
 ['Worldwide-volume benchmark','Is the near-boundary count larger than expected from journal output and broad field composition?']], [155,340])
p('Except where explicitly labelled as an early official-quartile check, the transition and benchmark analyses use v2: the maximum reconstructed category percentile, calculated from category entries carrying official Q1-Q4 labels. Reconstructed Q1 begins at 75; Q2 runs from 50 up to, but not including, 75. This remains distinct from an official quartile label.')
p('All intervals shown are 95% intervals. A percentage-point difference compares two percentages; it is not a percentage growth rate. A confidence interval including zero leaves the direction unresolved under that specification. It does not establish that no association exists.')

page('1. Why the usable Thai sample became larger')
p('The raw Thai file contains 186,115 records and 183,419 unique Scopus publication identifiers. The audit follows the same underlying file through the old and revised processing rules. It does not compare two independently collected Thai datasets.')
table(['Step','Change','Matched count'],[
 ['Original matched rows','', '149,402'],['Remove repeated publication records','-1,948','147,454'],['Load contemporaneous rankings for 2025','+27,360','174,814'],['Apply final quartile-label eligibility','-24','174,790']], [310,80,105])
p('The original ranking-file loop stopped at 2024. Publications from 2025 were present in the input but could not receive a same-year ranking. Correcting that omission accounts for almost all of the increase in usable N. Deduplication and the final eligibility restriction partly offset it.')
p('It would therefore be misleading to say that v2 recovered thousands of publications through better ISSN matching. Across the common 2016-2024 years, the unique-publication match rates are almost identical: 94.833% under the old rules and 94.818% under the revised rules. The revised full-period rate is 174,790 / 183,419 = 95.296%. The old reported 80.274% divided matched rows by raw records and included 2025 records in the denominator despite the missing ranking year.')
h('What this does and does not explain')
p('This resolves the main sample-size discrepancy for Thailand. Adding 2025 rankings affects the pooled and later-period estimates, but it cannot change the 2016-2019 estimate. That sign reversal requires a separate explanation, given on the next page.')
p('The audit also separates a reporting-unit error from a change in the estimate. In the old code, b divided excess publications by the mean fitted bin count. The percentage excess now reported divides by the sum over the five measurement bins. For this five-bin window, percentage excess equals 20 times b, not 100 times b. Thus the old pooled b = 0.626 corresponds to 12.524%, not 62.6%. The old pre- and post-period values correspond to -2.762% and 18.478%. Rescaling cannot reverse a sign.')
p('<b>Referee relevance:</b> Reviewer 1, processing/reproducibility paragraph (R1.6 in the tracker), and Reviewer 2, Comment 3. The correction and denominator definitions should be stated directly in the response and audit appendix.')
p('<b>Evidence:</b> comparison_results/thailand_fresh_seven_stage_bridge.csv and Referee_Response_Log_V1_V2.md. Singapore and Malaysia comparisons use saved outputs; their raw publication CSVs are not in this package and were not freshly reanalysed.')

page('2. Why the earlier-period bunching estimate changed sign')
p('V1 ranked scored sources together, including sources without quartile labels. V2 restricts the category-ranking population to entries with official Q1-Q4 labels. Removing sources from the ranking population changes the percentile position of journals even when their SJR scores and Thai article counts do not change.')
p('The decisive comparison fixes the same 47,684 Thai publications from 2016-2019, the best-category rule, fourth-order polynomial, 60-90 fitting range, 70-80 exclusion and 75-80 measurement window. Only the ranking population changes.')
table(['Quantity','Earlier universe','V2 universe'],[
 ['Articles in 75-80 window','3,207','3,310'],['Fitted count in window','3,314.049','2,888.044'],['Observed minus fitted count','-107.049','421.956'],['Percentage excess','-3.230%','14.610%']], [235,130,130])
p('The observed window gains only 103 publications net, but the fitted benchmark falls by about 426. Both changes matter. Approximately 80.5% of the increase in the excess <i>count</i> comes arithmetically from the lower benchmark. This is not an additive decomposition of the percentage coefficient. In total, 1,241 existing publications enter the window and 1,138 leave it.')
p('Why does the benchmark move? The same reranking redistributes publications in the bins outside the omitted window, from which the polynomial is fitted. The curve fitted through those surrounding counts consequently predicts fewer publications near the boundary. This is not the arrival of new earlier-period papers.')
p('The composition of the window also becomes closer to official Q1. Under the old construction, 62.74% of window publications are officially Q1; under v2, 95.68% are. The remaining 143 of the 3,310 v2 window publications are officially Q2. V2 is therefore better aligned with this classification question, but is still a reconstruction rather than an exact imposition of official labels.')
p('Unlabelled entries make up 21.22% of scored category entries in 2016-2019 and 1.44% in 2021-2025. The year 2020 is also heavily affected (26.86%). This explains why the ranking-population change has more scope to alter earlier ranks; it does not identify why the input files differ or establish a policy break in 2019.')
p('<b>Was there a coding error?</b> The independent reconstruction reproduces both ranking-rule estimates and finds no arithmetic or rank-indexing error in the revised point estimate. The omitted 2025 year and the old percentage interpretation were errors. The claim that the old percentile exactly matched official quartiles was also incorrect. The pre-period sign reversal itself follows from changing the ranking definition.')
p('<b>Referee relevance:</b> directly addresses R2.3 and supports R1.6. It explains the discrepancy; it does not establish an incentive mechanism.')

page('3. The early journal-specific check: official quartiles')
p('This first descriptive exercise used official best-quartile labels, not the reconstructed v2 threshold. It asked whether Thai counts rose around actual Q2-to-Q1 label changes. It is retained as supporting evidence, with its definition made explicit.')
h('Sustainability')
table(['Year','Official label','Thai articles','Worldwide documents'],[
 ['2017','Q2','12','2,362'],['2018','Q2','22','4,855'],['2019','Q2','44','7,256'],['2020','Q1','76','10,657'],['2021','Q1','170','14,008'],['2022','Q1','266','16,935'],['2023','Q1','205','16,596'],['2024','Q1','121','11,259'],['2025','Q1','132','11,339']], [65,100,130,200])
p('Thai articles rise by 72.7% between 2019 and 2020, compared with worldwide growth of 46.9%. By 2022 they are 6.05 times the 2019 count, versus 2.33 times for worldwide documents. The journal also takes a larger share of the Thai dataset. Its Thai growth therefore exceeds a simple proportional expansion with worldwide output.')
p('However, Thai counts were already rising rapidly while the journal was Q2. They later decline despite its remaining Q1. The first Q1 label in 2020 is in Geography, Planning and Development; the other listed categories remain Q2. These facts prevent a simple claim that Q1 status caused the change or that every institution treated the journal identically.')
p('The other focal transitions are mixed. Energies rises from 34 to 49 Thai articles in its 2021 transition year; ACS Omega falls from 95 to 81 in 2024; Journal of High Energy Physics falls from 72 to 67 in 2024 and returns to Q2 in 2025. Scientific Reports and IEEE Access remain Q1 throughout the saved rankings, so they supply no Q2-to-Q1 event.')
p('A wider exploratory screen finds 19 transitions with at least 20 Thai articles in the preceding year: 11 increases and eight decreases, with a median immediate change of 4.8%. Among 18 with valid worldwide denominators, the median change in the Thai/worldwide ratio is 0.4%, split evenly between increases and decreases. No significance or causal test was performed in this descriptive check.')
p('<b>Referee relevance:</b> informs R2.4-R2.5 on journal composition and alternative explanations. It is not the worldwide expected-count benchmark requested in R1.2. Files: earlier_journal_transition_check/.')

page('4. Matched journal transitions using the v2 boundary')
p('This exercise follows journals that move across the same reconstructed boundary used in the paper. It compares their publication changes with five similar journals that stay in the original band. Upward means Q2 to Q1; downward means Q1 to Q2. The question concerns changes within outlets, rather than the shape of the pooled publication distribution.')
p('Eligible crossings occur in 2019-2023 and persist across a six-year window: three prior years and the transition year plus two following years. Journals must have valid ranks throughout. Initial matching uses prior Thai and worldwide volume, SJR and publication trend, with a shared subject category and a distance limit. The main activity screen requires at least one Thai article per year on average before the crossing.')
p('The reported change is the mean outcome in years +1 and +2 minus year -1, less the corresponding control change. Events receive equal weight. Intervals cluster by journal, allowing repeated control use, but condition on the chosen matches. They do not include uncertainty from rematching.')
rows=[]
for spec,d in long.items():
 for direction in ['upgrade','downgrade']:
  a=d[(d.direction==direction)&(d.period=='post_1_2')&(d.outcome=='thai_articles')].iloc[0]
  l=d[(d.direction==direction)&(d.period=='post_1_2')&(d.outcome=='log1p_thai')].iloc[0]
  rows.append([spec+'<br/>'+labels[direction],str(a.events),ci(a),ci(l)])
table(['Matching / crossing','Events','Annual Thai count','log(1 + count)'],rows,[135,55,155,150])
p('Under initial matching, upward-crossing journals gain about 1.28 Thai articles per year relative to controls, while downward-crossing journals lose about 1.03. These are average journal-event contrasts, not total changes in Thai national output. The log(1 + count) coefficients must not be read as exact percentage changes.')
p('Closer SJR matching limits each control to within 0.25 standard deviations of prior log SJR and retains fewer events. The upward raw-count interval remains above zero, but its log-outcome interval includes zero. The downward estimates remain negative on both scales. Because the event samples change, the stricter results do not isolate better adjustment while holding the sample fixed.')
p('Seven of the 253 initial v2 events cross the reconstructed boundary without changing their official best-quartile label. The estimates therefore cannot all be interpreted as responses to an announced eligibility change. Sustainability is excluded because only one, rather than five, controls passes the initial matching limit.')

page('5. Transition sensitivities: worldwide growth and sample choice')
p('Thai articles per 1,000 worldwide documents measure whether Thai growth exceeds worldwide expansion on this rate scale. This differs from the expected-count benchmark discussed later. Worldwide totals include other document types, so these are not harmonised article shares.')
rows=[]
for spec,d in long.items():
 for direction in ['upgrade','downgrade']:
  a=d[(d.direction==direction)&(d.period=='post_1_2')&(d.outcome=='thai_per_1000_world')].iloc[0]
  rows.append([spec+' / '+labels[direction],str(a.events),ci(a)])
table(['Matching / crossing','Events','Thai articles per 1,000 worldwide documents'],rows,[220,60,215])
p('All four intervals include zero. The longer-window analysis therefore does not clearly establish a disproportionate Thai response beyond worldwide growth. This does not prove that capacity explains everything: these noisy rates could also absorb a response shared internationally.')
h('Changing the prior-activity screen')
sens=read('quartile_transition_analysis/results/sensitivity_estimates.csv');rows=[]
for spec,label in [('min_pre_0','Include prior zeros'),('min_pre_5','At least five/year')]:
 for direction in ['upgrade','downgrade']:
  a=sens[(sens.specification==spec)&(sens.direction==direction)&(sens.period=='post_1_2')&(sens.outcome=='thai_articles')].iloc[0]
  rows.append([label+'<br/>'+labels[direction],str(a.events),ci(a)])
table(['Activity screen / crossing','Events','Annual Thai count contrast'],rows,[220,60,215])
p('Raw-count directions persist, but magnitudes depend strongly on which journals are included. In the zero-prior-activity sample, the downward worldwide-relative interval is below zero. Requiring five prior articles leaves only five upward and 21 downward events; the upward worldwide-relative estimate is positive, but conventional intervals are less reliable with so few treated events. These exploratory screens must be reported as sensitivity analyses, not selected according to significance.')
p('Removing Sustainability leaves the matched results unchanged because it is absent from that comparison. This does not establish that it is unimportant for pooled bunching, which uses a different sample.')
p('<b>Referee relevance:</b> informs R2.4-R2.5. The new comparison exclusions in Sections 16-17 now address R1.3; the transition analysis alone does not.')

page('6. Transition timing and national-output adjustment')
p('The longer-window analysis also estimates differences at individual event years relative to year -1. The initial v2 log-count results help explain why an average over the following two years can differ from an immediate response.')
rows=[]
for t in ['-3','-2','0','1','2']:
 vals=[]
 for direction in ['upgrade','downgrade']:
  a=long['Initial'].query("direction==@direction and outcome=='log1p_thai' and period==@t").iloc[0];vals.append(ci(a))
 rows.append([t,*vals])
table(['Year relative to crossing','Upward','Downward'],rows,[145,175,175])
p('For upward crossings, the transition-year interval includes zero, followed by positive estimates in years +1 and +2. For downward crossings, the transition-year estimate is positive, year +1 is close to zero, and year +2 is negative. The signs are therefore not a uniform immediate increase after upgrading and decrease after downgrading. The timing could reflect publication delays or other changes; submission and announcement dates are not observed.')
p('Earlier event-year intervals include zero in the initial log specification, but this does not establish parallel trends. The near-zero boundaries of some intervals and the observational matching design warrant caution. A failure to reject individual pre-period differences is not proof of comparability.')
h('Allowing for the growth of Thai output')
p('A separate outcome expresses each journal count per 10,000 articles in the annual Thai sample. In the longer-window analysis, initial contrasts are +0.543 [0.317, 0.768] for upward crossings and -0.454 [-0.656, -0.252] for downward crossings. With closer SJR matching they are +0.296 [-0.045, 0.636] and -0.607 [-1.097, -0.118]. This adjustment reduces the possibility that raw-count growth simply reflects an expanding national sample, while again showing that the upward result is less stable under closer matching.')
p('This normalisation uses the retained Thai dataset; it is not a complete census of all Thai research. The event-year and normalised outcomes are supplementary diagnostics. They do not supply separate independent replications, because they use the same journals and publications.')
p('<b>Evidence:</b> quartile_transition_analysis/results/estimates.csv, strict_sjr_estimates.csv and sensitivity_estimates.csv contain the event-year and aggregate contrasts for all outcome scales.')

page('7. Comparing crossings before and after 2019')
p('The original six-year event window leaves no useful set of events wholly within 2016-2019. A fair period comparison therefore uses the same shorter window in both periods: year -1, crossing year 0 and year +1. Earlier crossings occur in 2017-2018; later crossings occur in 2021-2024. Crossings in 2019-2020 are omitted because their windows straddle the period division.')
p('The outcome is the change from year -1 to year +1 relative to stable-band controls. The short design cannot match a common three-year pre-trend and is not numerically interchangeable with the longer-window estimate. Events receive equal weight, but the journal composition differs across periods.')
rows=[]
for spec,label in [('main','Initial'),('strict_sjr','Closer SJR')]:
 for direction in ['upgrade','downgrade']:
  z=period[(period.specification==spec)&(period.direction==direction)&(period.outcome=='thai_articles')&(period.horizon==1)]
  a=z.iloc[0];rows.append([label+'<br/>'+labels[direction]+f'<br/>N: {a.pre_events}/{a.post_events}',*[ci(z[z.comparison==x].iloc[0]) for x in ['2016-2019','2020-2025','post_minus_pre']]])
table(['Matching / crossing<br/>Earlier/later events','2016-2019','2020-2025','Later minus earlier'],rows,[135,120,120,120])
p('The upward-crossing association becomes more positive in the later period: +0.786 articles relative to the earlier association under initial matching and +0.908 under closer matching. Both period-difference intervals exclude zero. The downward period difference is negative under initial matching, but its interval includes zero with closer SJR matching.')
p('These are direct tests of differences. Period slopes are estimated jointly with journal-cluster covariance, accounting for the same journal appearing in more than one event or period. The conclusion is not drawn from one period being significant and the other insignificant.')
h('Are the earlier signs reversed by mistake?')
p('No. Under initial matching, upward-crossing journals change by -0.461 articles and controls by -0.295, giving -0.166. Downward-crossing journals change by +0.197 and controls by -0.193, giving +0.390. Independent checks reproduce the subtraction and the regression estimates. The earlier directions are genuinely opposite to a simple upgrade-gain/downgrade-loss prediction. Their substantive cause has not been identified.')
p('Consequently, the positive upward period difference partly reflects the negative earlier association. It should not be described as a shift from a proven absence of behaviour to a uniformly positive response, or as an identified effect of the 2019 reform.')

page('8. Period comparisons on alternative outcome scales')
h('log(1 + Thai articles): year +1 relative to year -1')
rows=[]
for spec,label in [('main','Initial'),('strict_sjr','Closer SJR')]:
 for direction in ['upgrade','downgrade']:
  z=period[(period.specification==spec)&(period.direction==direction)&(period.outcome=='log1p_thai')&(period.horizon==1)]
  rows.append([label+' / '+labels[direction],*[ci(z[z.comparison==x].iloc[0]) for x in ['2016-2019','2020-2025','post_minus_pre']]])
table(['Matching / crossing','2016-2019','2020-2025','Difference'],rows,[135,120,120,120])
p('The upward period difference remains positive under both matching rules. However, the initial later-period log estimate alone includes zero. Closer matching gives a positive later-period estimate and difference. For downward crossings, later log estimates are negative under both rules, while the period difference becomes imprecise with closer matching. Raw and log outcomes therefore support a more positive later upward association, but not identical conclusions about every period-specific response.')
h('Thai articles per 1,000 worldwide documents')
rows=[]
for spec,label in [('main','Initial'),('strict_sjr','Closer SJR')]:
 for direction in ['upgrade','downgrade']:
  z=period[(period.specification==spec)&(period.direction==direction)&(period.outcome=='thai_per_1000_world')&(period.horizon==1)]
  rows.append([label+' / '+labels[direction],*[ci(z[z.comparison==x].iloc[0],2) for x in ['2016-2019','2020-2025','post_minus_pre']]])
table(['Matching / crossing','2016-2019','2020-2025','Difference'],rows,[135,120,120,120])
p('The upward rate difference is positive, but it moves from a negative earlier estimate to an approximately zero later estimate. It is not evidence that later Thai growth after upward crossings exceeds worldwide journal growth. The downward later rates and period differences are negative under both matching rules. Invalid worldwide denominators are excluded from this outcome, so its event sample is smaller.')
p('Using Thai articles per 10,000 annual Thai articles, upward period differences are positive under both matching rules (+0.331 [0.125, 0.537] and +0.415 [0.098, 0.732]). The downward difference excludes zero only under initial matching. These national-output adjustments broadly retain the asymmetry between the more stable upward period contrast and the less stable downward contrast.')

page('9. Supplementary period timing and the earlier official-label run')
h('Crossing-year results in the short-window comparison')
p('The saved period analysis also reports year 0 relative to year -1. For raw counts, later-period upward estimates are +0.139 [-0.054, 0.332] under initial matching and +0.149 [-0.105, 0.403] under closer matching. Both include zero. Their period differences are positive, partly because earlier crossing-year estimates are negative. The year +1 results therefore should not be described as an immediate response observed in the crossing year.')
p('Initial downward crossing-year raw counts are positive in both periods; their period difference is +0.015 [-0.349, 0.379]. With closer matching it is +0.173 [-0.215, 0.562]. Neither difference is distinguishable from zero. This again shows that timing and outcome choice matter. The CSV preserves all crossing-year outcomes alongside the primary year +1 contrasts.')
h('Why an official-quartile analysis is also in the ZIP')
p('The first matched-transition run used official best-quartile changes. At your request, the analysis was then rerun with v2 reconstructed crossings. The earlier run remains archived for audit purposes and must not be mixed with the current v2 results.')
rows=[]
for label,filename in [('Initial','estimates.csv'),('Closer SJR','strict_sjr_estimates.csv')]:
 d=read('quartile_transition_official_labels/results/'+filename)
 for direction in ['upgrade','downgrade']:
  a=d[(d.direction==direction)&(d.period=='post_1_2')&(d.outcome=='thai_articles')].iloc[0]
  rows.append([label+' / '+labels[direction],str(a.events),ci(a)])
table(['Official-label run','Events','Annual Thai count contrast'],rows,[230,65,200])
p('The early official-label estimates also show positive upward and negative downward count contrasts under initial matching. With closer matching, the upward raw-count interval includes zero. The official and reconstructed definitions produce different event sets and some different conclusions near conventional significance thresholds. This is a reason to specify which definition is being used, not to treat the two runs as interchangeable evidence.')
p('The archived run contains its own log, worldwide-relative, national-output and activity-screen results. They are superseded for the requested v2 analysis. Its worldwide-relative intervals include zero under initial and closer matching. Like the v2 activity checks, its low-activity and high-activity screens show substantial sample sensitivity. No separate official-label pre/post analysis was undertaken here.')
p('<b>Evidence:</b> quartile_transition_official_labels/RESULTS.md and its CSVs. The current results are in quartile_transition_analysis/.')

page('10. The worldwide-volume benchmark: what it measures')
p('The referee asked whether Thai concentration near the boundary could reflect the worldwide publication volume of the journals located there. The annual SCImago files already contain Total Docs. (year), so this descriptive check does not require collecting individual publications worldwide.')
p('The simplest benchmark allocates each year\'s Thai article total across eligible journals in proportion to their worldwide document output. A journal producing twice as many worldwide documents receives twice the expected Thai count, before any field adjustment. Summing expected counts for journals from percentile 75 up to, but not including, 80 gives the benchmark for that band.')
p('The broad-area version allows Thailand\'s representation to differ across subject areas. A journal assigned to several areas contributes equal fractions of its Thai and worldwide counts to those areas. Area-year ratios are then applied to its fractional worldwide counts. This avoids duplication and conserves the annual Thai total. It is an approximate control for journal subject mix, not complete article-level disciplinary membership.')
p('The two full-distribution versions calculate those ratios using the whole eligible distribution, including the target window. Two local sensitivities use only percentiles 60-70 and 80-90 as calibration regions, omitting 70-80. The local models use constant Thai/worldwide ratios within year or area-year; they do not fit the paper\'s fourth-order polynomial.')
h('Coverage and running variable')
p('The v2 reconstructed percentile is retained without reranking. The benchmark includes 173,243 Thai articles across 246,580 journal-years, including 198,289 journal-years with zero Thai articles. Excluded Thai articles comprise 302 in non-journal sources, 1,223 without positive worldwide volume and 22 whose Thai count exceeds the recorded worldwide total. The 75-80 band contains 16,015 articles, 93 fewer than the reference matched sample\'s count in that band.')
p('Including zero-Thai journals matters: the worldwide distribution must not be restricted to journals already receiving Thai articles. Conversely, zero or inconsistent worldwide denominators cannot provide meaningful expected counts. All exclusions are saved for inspection.')
h('What the percentage means')
p('The pooled year benchmark predicts approximately 13,985 articles in the band, compared with 16,015 observed. The difference is 14.5% of the expected count: roughly 114.5 observed Thai articles for every 100 expected. The field-adjusted benchmark predicts about 13,614, giving 17.6% excess. These percentages use a different denominator and benchmark from the paper\'s 15.8% polynomial excess.')
p('Thai records are articles, whereas worldwide Total Docs. includes other document types. The benchmark therefore does not fully harmonise publication types. A positive difference can also reflect field preferences, scope, editorial practices or other differences in journal use; it does not uniquely identify incentive targeting.')

page('11. Worldwide-volume results with 95% confidence intervals')
p('The intervals use 2,000 journal-cluster bootstrap replications, seed 20261118. Each draw resamples 32,458 eligible source IDs with replacement and keeps each selected journal\'s observed years together. Both Thai and worldwide counts receive the same multiplicity, and all year/area calibration ratios are recalculated. All reported intervals have 2,000 valid draws.')
rows=[]
for key,label in [('year','Year'),('year_area','Year + area'),('local_year','Local: year'),('local_year_area','Local: year + area')]:
 vals=[]
 for per in ['2016-2025','2016-2019','2020-2025']:
  a=world[(world.benchmark==key)&(world.period==per)&world.lower.eq(75)&world.upper_exclusive.eq(80)].iloc[0]
  vals.append(f'{a.percent_difference:.1f}%<br/>[{a.percent_difference_ci_low:.1f}, {a.percent_difference_ci_high:.1f}]')
 rows.append([label,*vals])
table(['Benchmark','2016-2025','2016-2019','2020-2025'],rows,[135,120,120,120])
p('Both full-distribution pooled intervals exclude zero, as does the local year-and-area interval. The local year-only interval includes zero. Earlier-period intervals all include zero. The later-period pattern is positive under three benchmarks, but remains uncertain under the local year-only specification.')
h('Direct later-minus-earlier contrasts')
rows=[]
for key,label in [('year','Year'),('year_area','Year + area'),('local_year','Local: year'),('local_year_area','Local: year + area')]:
 a=wdiff[(wdiff.benchmark==key)&wdiff.lower.eq(75)&wdiff.upper_exclusive.eq(80)].iloc[0]
 rows.append([label,f'{a.post_minus_pre_pp:.1f}',f'[{a.ci_low:.1f}, {a.ci_high:.1f}]'])
table(['Benchmark','Difference, percentage points','95% interval'],rows,[205,155,135])
p('The difference is calculated within each shared bootstrap replication. Three intervals exclude zero; the local year-only interval does not. These are direct differences in concentration relative to worldwide-volume benchmarks, not the original polynomial bunching coefficient and not a reform effect.')
p('The intervals describe variation under resampling journal trajectories. They do not imply that the observed database totals came from a random survey. Rankings and eligibility are fixed; dependence across different journals, document-type mismatch and missing-data bias are not captured. Intervals are pointwise, without adjustment for examining multiple benchmarks and windows.')

page('12. Narrower windows and neighbouring bands')
p('The worldwide-volume check also reports narrower measurement windows and the two adjacent five-point bands. The table below shows pooled differences using calibration over the full distribution. These are the same observed/expected calculation applied to different windows, not additional polynomial fits.')
rows=[]
for lo,hi in [(70,75),(75,76),(75,77),(75,80),(80,85)]:
 vals=[]
 for key in ['year','year_area']:
  a=world[(world.benchmark==key)&(world.period=='2016-2025')&world.lower.eq(lo)&world.upper_exclusive.eq(hi)].iloc[0]
  vals.append(f'{a.percent_difference:.1f}%<br/>[{a.percent_difference_ci_low:.1f}, {a.percent_difference_ci_high:.1f}]')
 rows.append([f'{lo} to below {hi}',*vals])
table(['Percentile band','Year adjusted','Year + broad area'],rows,[155,170,170])
p('The 75-80 point estimate is larger than those for 70-75 and 80-85 under both full-distribution calibrations. Narrow-window estimates describe concentration closer to the boundary. However, comparing these point estimates, or noting which intervals include zero, is not a formal test that one band has a larger excess than another. No paired between-band difference test is reported.')
p('The saved output covers all five bands, all three periods and all four benchmark specifications. The 60 percentage intervals and 20 period-difference intervals were independently reconstructed from 120,000 saved bootstrap rows. Their point estimates reproduce the earlier non-bootstrap implementation. Fourteen tests also cover fractional fields, half-open windows, explicit versus weighted journal resampling, shared period weights and missing calibration support.')
h('What the referee can reasonably learn from this check')
p('Under the stated allocation rules, worldwide journal volume and broad field mix do not reproduce all of the observed concentration in the target band. The degree of evidence varies with calibration. This directly addresses the request for a journal-volume benchmark, while retaining a limitation about document-type coverage. It cannot eliminate all capacity-related explanations, because volume is only one aspect of publication opportunities.')
p('The new figure worldwide_volume_confidence_intervals.pdf displays the 75-80 estimates and intervals. The separate worldwide_volume_benchmark.pdf displays the observed and expected distributions as point estimates. The latter does not have confidence bands and should not be described as if it does.')
p('<b>Evidence:</b> worldwide_volume_benchmark/results/window_comparisons_ci.csv, period_differences_ci.csv, journal_bootstrap_draws.csv.gz and bootstrap_metadata.json.')

page('13. How the findings fit together, and what remains unobserved')
p('The original bunching analysis asks where Thai publications accumulate relative to a smooth fitted distribution. The transition analyses ask how publication counts change within journals around reconstructed crossings. The worldwide benchmark asks whether observed counts exceed an allocation based on journal output. They use overlapping data, but measure different features of the publication system.')
p('It is therefore possible for the polynomial bunching coefficient to be similar across periods, while crossing-associated changes and concentration relative to worldwide output differ. The journal mix, worldwide distribution and fitted polynomial can all change. No formal decomposition has been estimated that attributes the pooled excess to the transition effects. These exercises should not be presented as independent replications of one effect.')
h('The original inference is unchanged')
p('The reference v2 pooled Thai excess remains 15.8%, with the previously reported journal-bootstrap interval of -9.1% to 46.4%. The later-minus-earlier change remains about 1.53 percentage points. A saved joint journal-bootstrap interval, checked in the archived outputs, is -49.63 to 46.92 percentage points. These intervals include zero. They were located and verified, not newly bootstrapped in this work.')
p('The newer worldwide-volume intervals are narrower for a different estimator under a different resampling universe and calibration. They must not be substituted for the reference estimator\'s uncertainty. Likewise, the new period-transition results do not establish support for the registered temporal bunching hypothesis.')
h('Affiliations and leadership: code prepared, results not obtained')
p('The original Thai query used AFFILCOUNTRY(Thailand): a paper qualifies through at least one Thai affiliation. This does not establish that the first author is Thailand-affiliated or that a Thai author selected the journal. The saved country column records the retrieval query; it is not a complete list of author-affiliation countries.')
p('A separate notebook now attempts publication-level affiliations, author-affiliation links and explicit correspondence data. It distinguishes unknown from false, and distinguishes multinational affiliations from observed distinct international coauthors. Twenty-one offline tests passed. No live authenticated pilot or full retrieval has been completed here, so there are no new domestic/international or Thai-first-author subgroup estimates and no demonstrated conclusion about the user\'s API entitlement.')
p('The outstanding pilot is necessary before making an empirical feasibility claim. If access is insufficient, the response can document the actual returned fields and coverage. A claim that a free key cannot supply the data should not be inferred from the absence of those fields in the original saved CSV.')

page('14. What this contributes to the referee response')
p('Reviewer 1\'s report contains unnumbered substantive paragraphs. R1.1-R1.9 below refer to the navigation numbers in the handover tracker, not numbers supplied by that referee. Reviewer 2\'s numbers are original. Completed analysis still needs to be incorporated into the manuscript and response letter.')
table(['Concern','Current position'],[
 ['R1.6; R2.3: larger N and changed signs','Thai audit provides a concrete response: missing ranking year, duplicates, denominator/units and a fixed-sample ranking-universe comparison. Saved Singapore/Malaysia outputs are distinguished from fresh Thai checks.'],
 ['R1.2: worldwide journal volume','Expected-count benchmarks, coverage audit, broad-area adjustment and journal-bootstrap intervals are now available. Document types are not fully harmonised.'],
 ['R2.4-R2.5: journal composition and alternatives','Journal-specific trajectories, matched crossings, period comparisons and worldwide checks add evidence. Capacity, scope, speed, prestige and incentive exposure are not separately identified.'],
 ['R1.1: dependence and uncertainty','Existing journal-bootstrap pooled/temporal results can be reported. New checks have journal-level inference. A journal-bootstrap disciplinary contrast remains to be established if retained.'],
 ['R1.5; R2.2 and R2.5: collaboration / author role','Retrieval code is ready; authenticated access, coverage and subgroup estimates remain unfinished.'],
 ['R1.3: comparison journal removals','Now implemented: volume-selected exclusions, matched comparisons, generated sets and paired journal-bootstrap intervals. See Sections 16-17; manuscript integration remains.'],
 ['R1.4; R1.7; R1.8','Field/query-order sensitivity, exact registered-specification disclosure/sensitivity and precise Malaysian retrieval documentation remain to be resolved.'],
 ['R1.9; R2.1: presentation and causal claims','Revise the manuscript selectively. The new results do not justify restoring causal reform claims or claims about research quality.']], [155,340])
p('A proportionate revision would present the version audit clearly, add the worldwide benchmark as a direct response to the volume concern, and report the transition comparisons as exploratory supporting evidence with their main sensitivities. Full output tables can remain supplementary. The author\'s approval of a descriptive interpretation does not remove the need to disclose null and specification-sensitive results.')
p('All these analyses concern publications, not observed submissions, rejection histories, reward exposure or researchers\' motives. They can inform those explanations without choosing uniquely among them.')

page('15. Where to find the evidence and rerun the work')
p('The report is based on the current handover outputs. Original raw inputs and baseline v1/v2 code are preserved. The report does not contain a fresh manuscript edit or a new collection of affiliation data.')
table(['Analysis','Folder and main evidence'],[
 ['Version/sample audit','comparison_results/: thailand_fresh_seven_stage_bridge.csv; thailand_preperiod_independent_estimates.csv. Read COMPARE_V1_V2.md and Referee_Response_Log_V1_V2.md.'],
 ['Early official-label trajectories','earlier_journal_transition_check/: README.md; focal_journal_annual_counts.csv; focal_Q2_to_Q1_transitions.csv; wider transition tables.'],
 ['Current v2 matched transitions','quartile_transition_analysis/: RESULTS.md; analyse_quartile_transitions.py; results/estimates.csv, strict_sjr_estimates.csv and sensitivity_estimates.csv.'],
 ['Period comparison','quartile_transition_analysis/: PERIOD_COMPARISON.md; compare_periods.py; period_results/period_estimates.csv; period_comparison.pdf.'],
 ['Archived official-label matches','quartile_transition_official_labels/: RESULTS.md and results/. This is a different definition from the current v2 analysis.'],
 ['Worldwide-volume comparison','worldwide_volume_benchmark/: README.md; RESULTS.md; check_worldwide_volume.py; journal_bootstrap.py; results/ with intervals, draws and figures.'],
 ['Affiliation retrieval','author_affiliation_retrieval/: self-contained Scopus_Affiliation_Retrieval.ipynb, script, README and offline tests. Live retrieval still required.'],
 ['Outstanding work','COMPLEMENTARY_EVIDENCE_AND_REFEREE_STATUS.md and the verbatim Second_Round_Referee_Reports.md.']], [145,350])
p('For the worldwide benchmark, run from the unpacked handover folder:')
p('<font face="Courier">python worldwide_volume_benchmark/check_worldwide_volume.py<br/>--bootstrap 2000 --seed 20261118</font>')
p('The two displayed lines form one command. The script requires numpy, pandas, scipy and matplotlib. validate_saved_results.py independently reconstructs the reported percentage and period-difference intervals from the saved draws. The README gives test commands and the inferential assumptions.')
p('This PDF was generated from the bundled result tables and the explanatory text in results_explanation/build_report.py. Rebuilding the report requires pandas and reportlab. Read the CSVs for full precision; displayed estimates are rounded.')


page('16. New comparison exclusions of similarly large journals')
p('Added 19 November 2026 in response to R1.3. The comparison asks whether removing other large journals produces a similar decline to removing the five journals selected for their boundary-window contributions. All exclusions remove complete observed source histories and refit the original v2 polynomial; rankings, fitting bins and measurement window stay fixed.')
p('The initial rules were recorded before evaluating these exclusions. They select the five largest outlets by overall Thai volume, five distinct nonfocal journals optimally matched on log total Thai volume, and a matched set restricted to journals present in the 60-90 fitting range. Each match must have between half and twice the focal journal\'s volume. A separate largest-worldwide-volume list requires ten years of positive output. Selection does not use the measured exclusion effect or the 75-80 window count.')
x=read('journal_exclusion_comparison/results/fixed_exclusion_estimates.csv')
exlabels={'none':'No exclusions','focal_five':'Five boundary journals','top5_thai':'Largest Thai volume','matched_all':'Volume matched: all ranks','matched_fit':'Volume matched: fit range','matched_fit_dominant':'Volume matched: mostly in fit range','top5_world':'Largest worldwide volume'}
rows=[]
for a in x.itertuples():rows.append([exlabels[a.comparison],f'{a.removed_articles:,}',f'{a.excess_pct:.2f}%',f'[{a.ci_low:.2f}, {a.ci_high:.2f}]'])
table(['Exclusion','Articles removed','Excess','95% journal interval'],rows,[175,90,70,160])
p('The focal five remove 3,259 articles overall, including 2,613 in the measurement window. The first two matched sets remove 3,233 and 3,225 articles overall, but only 347 from the window. Their individual total volumes are within about 4.2% of the paired focal journal. The resulting excess remains 13.42%-13.87%. Both largest-volume lists overlap with the focal set through Sustainability; this is reported rather than silently changing the rule.')
p('After inspecting the initial matches, a disclosed additional diagnostic required at least half of each comparison journal\'s Thai output to lie in the fitting range. It removes IEEE Access, Foods, RSC Advances, Polymers and Mathematics: 3,039 articles overall and 629 in the window. Excess remains 13.05%. This avoids relying solely on comparisons with outlets whose publications lie mainly outside the fitted region.')
p('The table uses a new 2,000-replication joint source-cluster bootstrap, with all selected lists fixed. Its unexcluded point estimate reproduces 15.820%; its confidence interval is a fresh Monte Carlo result, not a replacement silently applied to the original manuscript interval. The focal point estimate exactly reproduces the archived -0.734%.')

page('17. How to interpret the comparison exclusions')
p('Point estimates indicate that the original decline is not reproduced merely by removing similarly sized outlets under these selection rules. Formal uncertainty is wider: the paired difference between the focal reduction and each comparator\'s reduction has an interval including zero.')
diff=read('journal_exclusion_comparison/results/focal_vs_comparison_ci.csv')
rows=[]
for a in diff.itertuples():rows.append([exlabels[a.comparison],f'{a.additional_reduction_focal_pp:.2f}',f'[{a.ci_low:.2f}, {a.ci_high:.2f}]'])
table(['Comparison exclusion','Additional focal reduction (pp)','95% paired interval'],rows,[210,125,160])
p('Positive values mean that the focal exclusion reduces excess more. These differences are calculated within each of 2,000 common journal-bootstrap draws, preserving complete histories, refitting every benchmark and allowing shared journals across specifications. All draws are valid. The intervals condition on the selected lists, do not redo the original focal selection or matching, and are not adjusted for multiple comparisons.')
h('Generated comparison sets are a different diagnostic')
p('The code also generates 2,000 size-compliant five-journal sets from each fitting-range pool. Random assignment costs select feasible one-to-one matches without using their resulting excess. In the pool requiring some fitting-range presence, median remaining excess is 15.86%, with empirical 2.5th-97.5th percentiles of 11.78%-21.23%. In the majority-in-range pool, the corresponding figures are 15.88% and 10.88%-22.34%. No generated set produces excess as low as the focal -0.73% in this run.')
p('Those ranges are not sampling confidence intervals. The zero observed fraction is not a randomisation p-value: these are non-uniform draws from a defined comparison pool, conditional on the observed publication data, and some sets repeat. The journal-bootstrap intervals above measure a different uncertainty. Both diagnostics should be reported without treating one as a substitute for the other.')
p('The defensible conclusion is that the estimate depends on which journals are removed and where their publications sit relative to the measurement and fitting regions. This comparison gives context to the original five-journal exclusion. It does not establish whether the prominence of those outlets reflects incentives, scope, speed, capacity or another mechanism.')
p('Evidence and code are in journal_exclusion_comparison/. Eleven unit tests passed. Independent checks reproduced all fixed exclusions using the frozen estimator, reconstructed all intervals from saved draws, checked all 4,000 generated sets and reproduced 20 generated-set fits. See DESIGN.md for the initial rules and the disclosed post-inspection addition, RESULTS.md for all journal names, and README.md for commands and figure notes.')


def footer(canvas,doc):
 canvas.setFont('Times-Roman',12);canvas.drawString(50,28,'Scientometrics | Results explanation | 19 November 2026');canvas.drawRightString(A4[0]-50,28,str(doc.page))
SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=50,leftMargin=50,topMargin=45,bottomMargin=48,title='New results explained: Scientometrics second R&R',author='Prepared for Nattavudh Powdthavee').build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
