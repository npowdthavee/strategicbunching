"""Retrieve publication-time Scopus author/affiliation metadata. Python 3.10+.

No third-party packages required. Credentials remain in memory, not output files.
Run --help for options. A 25-paper pilot is the default; --all selects every ID.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import hashlib
import json
import os
import re
import socket
import sqlite3
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

VERSION = '1.0.0'
BASE = 'https://api.elsevier.com/content'

def now():
    return datetime.now(timezone.utc).isoformat()

def many(x):
    return x if isinstance(x, list) else ([] if x is None else [x])

def text(x):
    if isinstance(x, dict):
        return text(x.get('$', x.get('#text', x.get('@iso-code', ''))))
    if isinstance(x, list):
        return '; '.join(filter(None, (text(v) for v in x)))
    return '' if x is None else str(x).strip()

def number(x):
    try:
        return int(text(x))
    except (TypeError, ValueError):
        return None

def get(d, *path):
    for key in path:
        if not isinstance(d, dict):
            return None
        d = d.get(key)
    return d

def normalise_eid(value):
    value = text(value)
    m = re.fullmatch(r'(?:SCOPUS_ID:|2-s2\.0-)?(\d+)', value, re.I)
    if not m:
        raise ValueError('Expected a numeric Scopus ID, SCOPUS_ID:123..., or 2-s2.0-123...')
    return '2-s2.0-' + m.group(1)

def country(value):
    value = text(value)
    if value.casefold() in {'', 'unknown', 'undefined', 'none', 'null', 'n/a', '-'}:
        return ''
    aliases = {'th':'Thailand', 'tha':'Thailand', 'thailand':'Thailand',
               'us':'United States', 'usa':'United States', 'united states':'United States',
               'gb':'United Kingdom', 'gbr':'United Kingdom', 'uk':'United Kingdom',
               'sg':'Singapore', 'sgp':'Singapore', 'my':'Malaysia', 'mys':'Malaysia'}
    return aliases.get(value.casefold(), value)

def atomic_json(path, value):
    path = Path(path)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)

def write_csv(path, fields, rows):
    path = Path(path)
    temp = path.with_suffix(path.suffix + '.tmp')
    with temp.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)

def load_input(path, id_column='scopus_paper_id'):
    out, errors = {}, []
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if id_column not in (reader.fieldnames or []):
            raise ValueError(f'Column {id_column!r} is missing. Available columns: {reader.fieldnames}')
        for line, row in enumerate(reader, 2):
            try:
                eid = normalise_eid(row.get(id_column))
            except ValueError:
                errors.append(line)
                continue
            if eid not in out:
                out[eid] = {'eid':eid, 'scopus_paper_id':'SCOPUS_ID:'+eid.removeprefix('2-s2.0-'),
                            'input_identifier':row[id_column], 'input_year':row.get('year',''),
                            'input_journal':row.get('journal','')}
    if errors:
        raise ValueError(f'Invalid/missing IDs on CSV lines {errors[:15]}. Fix these before running; no rows were silently dropped.')
    if not out:
        raise ValueError('The input CSV contains no publication IDs.')
    return list(out.values())

class RetrievalError(Exception):
    pass

class AccessDenied(RetrievalError):
    pass

class QuotaStop(RetrievalError):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Cache:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('CREATE TABLE IF NOT EXISTS records (eid TEXT, view TEXT, status TEXT, payload TEXT, retrieved TEXT, PRIMARY KEY(eid,view))')
        self.db.execute('CREATE TABLE IF NOT EXISTS api_log (time TEXT, endpoint TEXT, view TEXT, http_status INTEGER, api_code TEXT, message TEXT, remaining TEXT, reset TEXT)')
        self.db.commit()

    def put(self, eid, view, payload, status='ok'):
        self.db.execute('INSERT OR REPLACE INTO records VALUES (?,?,?,?,?)',
                        (eid, view, status, json.dumps(payload, ensure_ascii=False), now()))
        self.db.commit()

    def record(self, eid, view):
        row = self.db.execute('SELECT status,payload,retrieved FROM records WHERE eid=? AND view=?', (eid,view)).fetchone()
        return None if row is None else {'status':row[0], 'payload':json.loads(row[1]), 'retrieved':row[2]}

    def log(self, endpoint, view, status, code='', message='', headers=None):
        headers = headers or {}
        self.db.execute('INSERT INTO api_log VALUES (?,?,?,?,?,?,?,?)',
                        (now(), endpoint, view, status, code, message,
                         headers.get('X-RateLimit-Remaining',''), headers.get('X-RateLimit-Reset','')))
        self.db.commit()

class Client:
    def __init__(self, key, token, cache, delay=0.25, opener=None, sleeper=time.sleep):
        if not key.strip():
            raise ValueError('An API key is required.')
        self.headers = {'X-ELS-APIKey':key.strip(), 'Accept':'application/json',
                        'User-Agent':f'ScientometricsAffiliationRetrieval/{VERSION}'}
        if token.strip():
            self.headers['X-ELS-Insttoken'] = token.strip()
        self.secrets = [s for s in [key.strip(), token.strip()] if s]
        self.cache, self.delay = cache, max(0.15, delay)
        self.opener = opener or build_opener(NoRedirect())
        self.sleep = sleeper

    def sanitise(self, value):
        result = text(value)
        for secret in self.secrets:
            result = result.replace(secret, '[REDACTED]')
        return result[:500]

    def request(self, endpoint, params):
        view = params.get('view','')
        url = BASE + endpoint + '?' + urlencode(params)
        for attempt in range(6):
            self.sleep(self.delay)
            try:
                response = self.opener.open(Request(url, headers=self.headers), timeout=60)
                with response:
                    status, headers, body = response.status, response.headers, response.read()
            except HTTPError as exc:
                status, headers, body = exc.code, exc.headers, exc.read()
            except (URLError, TimeoutError, socket.timeout, OSError):
                self.cache.log(endpoint, view, 0, 'NETWORK_ERROR', 'Network request failed; no credentials logged.')
                if attempt == 5:
                    raise RetrievalError('Network retries exhausted. Rerun to resume.') from None
                self.sleep(min(2**attempt, 30))
                continue
            try:
                data = json.loads(body.decode('utf-8-sig'))
            except (ValueError, UnicodeError):
                data = {}
            if not isinstance(data,dict):
                raise RetrievalError(f'{view}: expected a JSON object; record left pending.')
            error = data.get('error-response') or get(data,'service-error','status') or {}
            code = self.sanitise(error.get('error-code') or error.get('statusCode') or headers.get('X-ELS-Status','')) if isinstance(error,dict) else ''
            message = self.sanitise(error.get('error-message') or error.get('statusText') or '') if isinstance(error,dict) else ''
            self.cache.log(endpoint, view, status, code, message, headers)
            if status in (401,403) or any(x in code.upper() for x in ('AUTHORIZATION','AUTHENTICATION','INSUFFICIENT_ACCESS')):
                raise AccessDenied(f'{view}: HTTP {status}, {code or "access not authorised"}. {message}')
            if status == 429 or 'QUOTA_EXCEEDED' in code.upper():
                if 'QUOTA' in code.upper() or headers.get('X-RateLimit-Remaining') == '0':
                    raise QuotaStop(f'{view}: API quota exhausted. Reset value: {headers.get("X-RateLimit-Reset","not supplied")}. Rerun after renewal.')
                if attempt == 5:
                    raise QuotaStop(f'{view}: repeated rate-limit responses. Pause, then rerun to resume.')
                wait = number(headers.get('Retry-After')) or 2**(attempt+1)
                self.sleep(min(wait,60))
                continue
            if status >= 500:
                if attempt == 5:
                    raise RetrievalError(f'{view}: server error HTTP {status}; rerun later.')
                self.sleep(min(2**attempt,30))
                continue
            if status == 404:
                return None
            if status != 200 or error:
                raise RetrievalError(f'{view}: HTTP {status}, {code}. {message}')
            if not data:
                raise RetrievalError(f'{view}: response was not usable JSON. Rerun later; it was not recorded as missing metadata.')
            return data
        raise RetrievalError('Unexpected end of request retries.')

SEARCH_FIELDS = ('eid','dc:identifier','dc:title','dc:creator','prism:publicationName',
                 'prism:coverDate','prism:doi','author','author-count','affiliation', 'affiliation-count')

def select_search(entry):
    return {k:entry[k] for k in SEARCH_FIELDS if k in entry}

def select_full(data):
    root = get(data,'abstracts-retrieval-response') or get(data,'abstract-retrieval-response')
    if not isinstance(root,dict):
        raise RetrievalError('FULL response has an unexpected structure; nothing was marked complete.')
    head = get(root,'item','bibrecord','head') or {}
    core = root.get('coredata') or {}
    return {'coredata':{k:core[k] for k in SEARCH_FIELDS if k in core},
            'authors':root.get('authors'), 'affiliation':root.get('affiliation'),
            'author_count':root.get('author-count') or get(head,'citation-info','author-count'),
            'head':{k:head[k] for k in ('author-group','correspondence') if k in head}}

def fetch_search(client, eids, view):
    """ID-only queries do not restrict the returned affiliations to Thailand."""
    if not eids:
        return []
    query = '(' + ' OR '.join(f'EID({eid})' for eid in eids) + ')'
    found, seen, start = {}, set(), 0
    while True:
        data = client.request('/search/scopus', {'query':query,'view':view,'count':25,'start':start})
        if data is None or not isinstance(data.get('search-results'),dict):
            raise RetrievalError('Search response lacks search-results; batch left pending.')
        sr = data['search-results']
        total = number(sr.get('opensearch:totalResults'))
        if total is None:
            raise RetrievalError('Search response lacks totalResults; batch left pending.')
        if total == 0:
            break
        entries = [e for e in many(sr.get('entry')) if isinstance(e,dict) and not e.get('error')]
        if not entries:
            raise RetrievalError('Search returned fewer records than its stated total; batch left pending.')
        page_ids = set()
        for entry in entries:
            try:
                eid = normalise_eid(entry.get('eid') or entry.get('dc:identifier'))
            except ValueError:
                raise RetrievalError('Returned entry has no usable Scopus identifier; batch left pending.') from None
            page_ids.add(eid)
            if eid in eids:
                found[eid] = select_search(entry)
            else:
                client.cache.log('/search/scopus',view,200,'UNEXPECTED_EID',eid)
        if not (page_ids-seen):
            raise RetrievalError('Repeated search page detected; batch left pending.')
        seen |= page_ids
        start += len(entries)
        if start >= total:
            break
        if start > 1000:
            raise RetrievalError('Unexpectedly many results for a small ID batch; stopped for inspection.')
    for eid in eids:
        client.cache.put(eid,view,found.get(eid), 'ok' if eid in found else 'not_returned')
    return list(found)

def fetch_full(client, eid):
    data = client.request('/abstract/eid/'+eid, {'view':'FULL'})
    if data is None:
        client.cache.put(eid,'FULL',None,'not_returned')
        return False
    payload = select_full(data)
    returned = get(payload,'coredata','eid') or get(payload,'coredata','dc:identifier')
    if not returned or normalise_eid(returned) != eid:
        client.cache.log('/abstract/eid/'+eid,'FULL',200,'IDENTIFIER_MISMATCH','Returned ID differs; no automatic reassignment.')
        raise RetrievalError('FULL returned a different or missing identifier; record left pending.')
    client.cache.put(eid,'FULL',payload)
    return True

def parse_record(search=None, full=None, search_view=''):
    """Keep missing metadata unknown; never assign every paper affiliation to every author."""
    search, full = search or {}, full or {}
    affiliations, authors, correspondence = {}, {}, []
    flags = set()

    def add_aff(d, source):
        if not isinstance(d,dict):
            return ''
        afid = text(d.get('afid') or d.get('@id') or d.get('@afid'))
        name = text(d.get('affilname') or d.get('affiliation-name') or d.get('organization'))
        city = text(d.get('affiliation-city') or d.get('city') or d.get('city-group'))
        c = country(d.get('affiliation-country') or d.get('country'))
        if not any([afid,name,city,c]):
            return ''
        key = 'id:'+afid if afid else 'text:'+hashlib.sha256(json.dumps([name,city,c]).encode()).hexdigest()[:16]
        new = {'affiliation_key':key,'affiliation_id':afid,'institution':name,'city':city,'country':c,'sources':source}
        if key in affiliations:
            old = affiliations[key]
            if old['country'] and c and old['country'].casefold()!=c.casefold():
                flags.add('conflicting_affiliation_country')
            for k in ('institution','city','country'):
                if not old[k] and new[k]: old[k]=new[k]
            old['sources'] = ';'.join(sorted(set(old['sources'].split(';')+[source])))
        else:
            affiliations[key] = new
        return key

    def add_author(d, source, index, linked=None):
        if not isinstance(d,dict):
            return
        aid = text(d.get('authid') or d.get('@auid'))
        name = text(d.get('authname') or d.get('ce:indexed-name') or get(d,'preferred-name','ce:indexed-name'))
        surname = text(d.get('surname') or d.get('ce:surname'))
        given = text(d.get('given-name') or d.get('ce:given-name') or get(d,'preferred-name','ce:given-name') or d.get('initials') or d.get('ce:initials'))
        name = name or ' '.join(filter(None,[surname,given]))
        seq = number(d.get('@seq') or d.get('authseq'))
        key = 'au:'+aid if aid else f'{source}:anonymous:{index}'
        if not aid:
            flags.add('author_id_missing')
        if key not in authors:
            authors[key] = {'author_key':key,'author_id':aid,'author_name':name,'surname':surname,
                            'given_name':given,'sequence':seq,'affiliation_keys':set(),'sources':set()}
        a = authors[key]
        a['sources'].add(source)
        if seq is not None:
            if a['sequence'] is not None and a['sequence'] != seq:
                flags.add('conflicting_author_sequence')
            a['sequence'] = seq
        for field,value in [('author_name',name),('surname',surname),('given_name',given)]:
            if not a[field]: a[field]=value
        references = many(d.get('afid')) + many(d.get('affiliation'))
        for ref in references:
            afid = text(ref.get('@id') or ref.get('@afid') or ref.get('$')) if isinstance(ref,dict) else text(ref)
            for ident in filter(None,re.split(r'[;,\s]+',afid)):
                k = 'id:'+ident
                if k not in affiliations:
                    add_aff({'@id':ident}, source+'_unresolved_reference')
                a['affiliation_keys'].add(k)
        if linked:
            a['affiliation_keys'].add(linked)

    for d in many(search.get('affiliation')):
        add_aff(d,'SEARCH_'+search_view)
    for d in many(full.get('affiliation')):
        add_aff(d,'FULL_affiliation')
    for i,d in enumerate(many(search.get('author'))):
        add_author(d,'SEARCH_'+search_view,i)
    for i,d in enumerate(many(get(full,'authors','author'))):
        add_author(d,'FULL_authors',i)
    for gi,group in enumerate(many(get(full,'head','author-group'))):
        if not isinstance(group,dict): continue
        aff = add_aff(group.get('affiliation'),'FULL_author_group')
        for ai,d in enumerate(many(group.get('author'))):
            add_author(d,'FULL_author_group',f'{gi}:{ai}',aff)
        if group.get('collaboration'):
            flags.add('collective_author_group_present')
    for i,corr in enumerate(many(get(full,'head','correspondence'))):
        if not isinstance(corr,dict): continue
        aff = corr.get('affiliation') or {}
        person = corr.get('person') or {}
        correspondence.append({'correspondence_index':i+1,'surname':text(person.get('ce:surname')),
            'initials':text(person.get('ce:initials')),'institution':text(aff.get('organization')),
            'city':text(aff.get('city-group') or aff.get('city')),'country':country(aff.get('country'))})

    totals = [number(search.get('author-count')), number(full.get('author_count')),
              number(get(full,'authors','@total'))]
    totals = [n for n in totals if n is not None and n>0]
    reported_total = max(totals) if totals else None
    if len(set(totals))>1: flags.add('reported_author_counts_disagree')
    n_authors = len(authors)
    complete_list = bool(n_authors and reported_total == n_authors and
                         not flags.intersection({'author_id_missing','collective_author_group_present','reported_author_counts_disagree'}))
    if reported_total and n_authors<reported_total: flags.add('author_list_truncated')
    if not reported_total: flags.add('author_count_unverified')
    if reported_total and n_authors>reported_total: flags.add('author_count_mismatch')

    for a in authors.values():
        keys = a['affiliation_keys']
        a['countries'] = sorted({affiliations[k]['country'] for k in keys if affiliations[k]['country']})
        a['affiliation_links_complete'] = bool(keys) and all(affiliations[k]['country'] for k in keys)
        a['has_thai_affiliation'] = True if 'Thailand' in a['countries'] else (False if a['affiliation_links_complete'] else None)
    countries = sorted({d['country'] for d in affiliations.values() if d['country']})
    missing_countries = sum(not d['country'] for d in affiliations.values())
    thai = 'Thailand' in countries
    foreign = any(c!='Thailand' for c in countries)
    links_complete = bool(authors) and all(a['affiliation_links_complete'] for a in authors.values())
    strict_complete = bool(complete_list and links_complete and affiliations and missing_countries==0 and not flags)
    if thai and foreign:
        pattern, strict = 'Thailand_and_other_countries','international_affiliations_observed'
    elif thai:
        pattern = 'Thailand_only_in_returned_metadata'
        strict = 'thai_only_complete_returned_metadata' if strict_complete else 'unknown'
    else:
        pattern, strict = ('no_Thai_affiliation_returned' if countries else 'no_country_metadata'),'unknown'
    if not complete_list or not links_complete: flags.add('author_metadata_incomplete_or_unverified')
    if missing_countries: flags.add('affiliation_country_missing')
    if not thai: flags.add('Thai_affiliation_not_confirmed')
    if not search and not full: flags.add('no_record_retrieved')

    first = [a for a in authors.values() if a['sequence']==1]
    first_basis = 'explicit_sequence' if len(first)==1 else ''
    if len(first)!=1:
        creator = text(search.get('dc:creator') or get(full,'coredata','dc:creator'))
        norm = lambda z: re.sub(r'\W+','',z).casefold()
        first = [a for a in authors.values() if creator and norm(a['author_name'])==norm(creator)]
        first_basis = 'unique_exact_creator_name_match' if len(first)==1 else ''
    first_thai = first[0]['has_thai_affiliation'] if len(first)==1 and 'conflicting_author_sequence' not in flags else None
    corr_countries = [c['country'] for c in correspondence]
    corresponding_thai = True if 'Thailand' in corr_countries else (False if corr_countries and all(corr_countries) else None)
    thai_keys={a['author_key'] for a in authors.values() if 'Thailand' in a['countries']}
    foreign_keys={a['author_key'] for a in authors.values() if any(c!='Thailand' for c in a['countries'])}
    cross_author=bool(thai_keys and foreign_keys and len(thai_keys|foreign_keys)>1)
    summary = {'search_view':search_view, 'full_record_available':bool(full), 'countries':'; '.join(countries),
        'affiliation_pattern_reported':pattern, 'collaboration_class_conservative':strict,
        'reported_author_count':reported_total, 'authors_retrieved':n_authors, 'author_list_complete':complete_list,
        'all_author_affiliation_links_complete':links_complete,'all_author_metadata_complete':strict_complete,
        'affiliations_retrieved':len(affiliations),'affiliations_missing_country':missing_countries,
        'first_author_has_thai_affiliation':first_thai,'first_author_identification_basis':first_basis,
        'corresponding_author_has_thai_affiliation':corresponding_thai,
        'distinct_Thai_and_foreign_affiliated_coauthors_observed':cross_author if authors else None,
        'quality_flags':'; '.join(sorted(flags))}
    author_rows, link_rows = [], []
    for a in authors.values():
        row = {k:v for k,v in a.items() if k not in ('affiliation_keys','sources','countries')}
        row['countries'] = '; '.join(a['countries'])
        row['sources'] = '; '.join(sorted(a['sources']))
        author_rows.append(row)
        for key in sorted(a['affiliation_keys']):
            link_rows.append({**row, **affiliations[key]})
    return summary, list(affiliations.values()), author_rows, link_rows, correspondence

def cached_parsed(cache, eid):
    candidates = [(v,cache.record(eid,v)) for v in ('COMPLETE','STANDARD')]
    candidates = [(v,r) for v,r in candidates if r and r['status']=='ok']
    view, record = candidates[0] if candidates else ('',None)
    full = cache.record(eid,'FULL')
    return parse_record(record['payload'] if record else None,
                        full['payload'] if full and full['status']=='ok' else None, view)

PAPER_FIELDS = ['eid','scopus_paper_id','input_identifier','input_year','input_journal','selected_for_this_run',
    'search_view','full_record_available','countries','affiliation_pattern_reported','collaboration_class_conservative',
    'reported_author_count','authors_retrieved','author_list_complete','all_author_affiliation_links_complete',
    'all_author_metadata_complete','affiliations_retrieved','affiliations_missing_country',
    'first_author_has_thai_affiliation','first_author_identification_basis','corresponding_author_has_thai_affiliation',
    'distinct_Thai_and_foreign_affiliated_coauthors_observed','quality_flags']
AFF_FIELDS = ['affiliation_key','affiliation_id','institution','city','country','sources']
AUTH_FIELDS = ['author_key','author_id','author_name','surname','given_name','sequence','countries',
               'affiliation_links_complete','has_thai_affiliation','sources']

def export_results(cache, inputs, selected, output, run_status):
    """Streaming export keeps memory bounded for national publication datasets."""
    from contextlib import ExitStack
    output = Path(output)
    specs = {'paper_affiliations.csv':PAPER_FIELDS,
             'paper_affiliation_details.csv':['eid','scopus_paper_id']+AFF_FIELDS,
             'authors.csv':['eid','scopus_paper_id']+AUTH_FIELDS,
             'author_affiliations.csv':['eid','scopus_paper_id']+[f for f in AUTH_FIELDS if f!='sources']+AFF_FIELDS,
             'correspondence.csv':['eid','scopus_paper_id','correspondence_index','surname','initials','institution','city','country'],
             'papers_needing_review.csv':PAPER_FIELDS}
    counts = Counter()
    with ExitStack() as stack:
        writers = {}
        for name,fields in specs.items():
            f = stack.enter_context((output/(name+'.tmp')).open('w',encoding='utf-8-sig',newline=''))
            writers[name]=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); writers[name].writeheader()
        for item in inputs:
            eid = item['eid']
            summary, affs, authors, links, corr = cached_parsed(cache,eid)
            row = {**item,**summary,'selected_for_this_run':eid in selected}
            writers['paper_affiliations.csv'].writerow(row)
            if summary['quality_flags']: writers['papers_needing_review.csv'].writerow(row)
            prefix={'eid':eid,'scopus_paper_id':item['scopus_paper_id']}
            for name,records in [('paper_affiliation_details.csv',affs),('authors.csv',authors),
                                 ('author_affiliations.csv',links),('correspondence.csv',corr)]:
                for r in records: writers[name].writerow({**prefix,**r})
            counts['input_papers']+=1
            counts['papers_with_country_metadata']+=bool(summary['countries'])
            counts['papers_with_authors']+=bool(authors)
            counts['papers_with_complete_author_metadata']+=summary['all_author_metadata_complete']
            counts['papers_with_FULL_metadata']+=summary['full_record_available']
            counts['class_'+summary['collaboration_class_conservative']]+=1
    for name in specs: (output/(name+'.tmp')).replace(output/name)
    write_csv(output/'api_access_log.csv',['time','endpoint','view','http_status','api_code','message','remaining','reset'],
              (dict(zip(['time','endpoint','view','http_status','api_code','message','remaining','reset'],r))
               for r in cache.db.execute('SELECT * FROM api_log')))
    report={'version':VERSION,'exported_at':now(),'run_status':run_status,'selected_papers':len(selected),**dict(counts)}
    atomic_json(output/'coverage_summary.json',report)
    return report

def run(input_csv='papers_thailand.csv', output_dir='scopus_affiliations_output', id_column='scopus_paper_id',
        api_key=None, inst_token=None, smoke_test=True, abstract_mode='incomplete', batch_size=25,
        delay=0.25, retry_missing=False):
    """abstract_mode: 'incomplete' (default), 'all' (also seeks correspondence), or 'none'."""
    if abstract_mode not in ('incomplete','all','none'):
        raise ValueError('abstract_mode must be incomplete, all or none.')
    if not 1<=batch_size<=25:
        raise ValueError('batch_size must be between 1 and 25.')
    output=Path(output_dir); output.mkdir(parents=True,exist_ok=True)
    inputs=load_input(input_csv,id_column)
    # Evenly spaced pilot papers cover the input list instead of only the first year.
    positions=sorted({round(i*(len(inputs)-1)/max(1,min(25,len(inputs))-1)) for i in range(min(25,len(inputs)))})
    chosen=[inputs[i] for i in positions] if smoke_test else inputs
    eids=[r['eid'] for r in chosen]; selected=set(eids)
    key=api_key or os.environ.get('SCOPUS_API_KEY') or getpass.getpass('Elsevier API key (hidden): ')
    token=inst_token if inst_token is not None else os.environ.get('SCOPUS_INST_TOKEN','')
    cache=Cache(output/'retrieval_cache.sqlite')
    client=Client(key,token,cache,delay)
    atomic_json(output/'run_manifest.json',{'version':VERSION,'started_at':now(),
        'input_filename':Path(input_csv).name,'input_sha256':hashlib.sha256(Path(input_csv).read_bytes()).hexdigest(),
        'unique_input_ids':len(inputs),'smoke_test':smoke_test,'selected_ids':len(eids),
        'abstract_mode':abstract_mode,'batch_size':batch_size,'institution_token_supplied':bool(token),
        'metadata_scope':'Affiliations attached to each publication; no current-author-profile lookup.'})
    diagnostics={'tested_at':now(),'tests':[]}; state='not_started'; active_view=None; full_allowed=False
    print(f'{len(inputs):,} unique publication IDs; this run selects {len(eids):,}.')
    try:
        # Probe both views on a few actual input IDs, not a public example record.
        probe=eids[:min(3,len(eids))]
        for view in ('STANDARD','COMPLETE'):
            try:
                found=fetch_search(client,probe,view)
                diagnostics['tests'].append({'view':view,'status':'request_succeeded','records_returned':len(found)})
                if found: active_view=view
            except AccessDenied as exc:
                diagnostics['tests'].append({'view':view,'status':'access_denied','message':str(exc)})
            atomic_json(output/'access_diagnostics.json',diagnostics)
        if abstract_mode!='none':
            try:
                ok=fetch_full(client,eids[0]); full_allowed=True
                diagnostics['tests'].append({'view':'FULL','status':'request_succeeded','record_returned':ok})
            except AccessDenied as exc:
                diagnostics['tests'].append({'view':'FULL','status':'access_denied','message':str(exc)})
            except QuotaStop as exc:
                diagnostics['tests'].append({'view':'FULL','status':'quota_unavailable','message':str(exc)})
            atomic_json(output/'access_diagnostics.json',diagnostics)
        print('Access results:', '; '.join(f'{t["view"]}: {t["status"]}' for t in diagnostics['tests']))
        if active_view is None and not full_allowed:
            raise RetrievalError('No tested route returned usable records. Inspect access_diagnostics.json; no full retrieval was started.')
        if active_view:
            pending=[eid for eid in eids if (cache.record(eid,active_view) is None or
                     (retry_missing and cache.record(eid,active_view)['status']!='ok'))]
            print(f'Search view {active_view}: {len(pending):,} publications still to retrieve.')
            for start in range(0,len(pending),batch_size):
                fetch_search(client,pending[start:start+batch_size],active_view)
                if start==0 or (start//batch_size+1)%40==0:
                    print(f'Search: {min(start+batch_size,len(pending)):,}/{len(pending):,} remaining records processed.',flush=True)
        if abstract_mode!='none' and full_allowed:
            pending=[]
            for eid in eids:
                old=cache.record(eid,'FULL')
                if old and (old['status']=='ok' or not retry_missing): continue
                if abstract_mode=='all' or not cached_parsed(cache,eid)[0]['all_author_metadata_complete']:
                    pending.append(eid)
            print(f'FULL retrieval: {len(pending):,} publications need additional requests. This uses a separate quota.')
            for i,eid in enumerate(pending):
                fetch_full(client,eid)
                if i==0 or (i+1)%100==0:
                    print(f'FULL: {i+1:,}/{len(pending):,} additional records processed.',flush=True)
        state='selected_requests_finished'
    except (RetrievalError, KeyboardInterrupt) as exc:
        state='interrupted_by_user' if isinstance(exc,KeyboardInterrupt) else str(exc)
        print('Stopped:',state)
        print('Successful records are saved. Rerun with the same output directory to resume.')
    finally:
        atomic_json(output/'access_diagnostics.json',diagnostics)
        print('Exporting cached results and coverage report...',flush=True)
        export_dir=output/'pilot' if smoke_test else output
        export_dir.mkdir(parents=True,exist_ok=True)
        report=export_results(cache,chosen,selected,export_dir,state)
        cache.db.close()
    print(json.dumps(report,indent=2))
    print('Outputs:',str(export_dir.resolve()))
    if smoke_test: print('Pilot only. Set smoke_test=False (notebook: SMOKE_TEST=False) for all input IDs.')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',default='papers_thailand.csv')
    p.add_argument('--output',default='scopus_affiliations_output')
    p.add_argument('--id-column',default='scopus_paper_id')
    p.add_argument('--all',action='store_true',help='Process every unique input publication instead of a 25-paper pilot.')
    p.add_argument('--abstract-mode',choices=['none','incomplete','all'],default='incomplete')
    p.add_argument('--batch-size',type=int,default=25)
    p.add_argument('--delay',type=float,default=.25)
    p.add_argument('--retry-missing',action='store_true')
    a=p.parse_args()
    run(a.input,a.output,a.id_column,smoke_test=not a.all,abstract_mode=a.abstract_mode,
        batch_size=a.batch_size,delay=a.delay,retry_missing=a.retry_missing)

if __name__=='__main__':
    main()
