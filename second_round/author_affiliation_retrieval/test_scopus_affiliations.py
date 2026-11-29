"""Offline tests for metadata safety, identifier joins, API failures and resumability.
Run: python -m unittest discover -s Scopus_Affiliation_Retrieval -v
These tests do not use an API key or establish live access.
"""
import copy
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import scopus_affiliations as m

def entry(eid='2-s2.0-101', second_country='United States'):
    return {'eid':eid,'dc:identifier':'SCOPUS_ID:'+eid.removeprefix('2-s2.0-'),
        'dc:creator':'A. Author','author-count':{'$':'2'},
        'author':[{'authid':'1','authname':'A. Author','authseq':'1','afid':{'$':'TH01'}},
                  {'authid':'2','authname':'B. Author','authseq':'2','afid':[{'$':'US02'}]}],
        'affiliation':[{'afid':'TH01','affilname':'Thai Institution','affiliation-country':'Thailand'},
                       {'afid':'US02','affilname':'Second Institution','affiliation-country':second_country}]}

class ParseTests(unittest.TestCase):
    def test_identifier_formats_and_rejection(self):
        for x in ['123','SCOPUS_ID:123','2-s2.0-123']:
            self.assertEqual(m.normalise_eid(x),'2-s2.0-123')
        for x in ['doi:10.12/x','123.0','1 OR ALL(*)','']:
            with self.assertRaises(ValueError): m.normalise_eid(x)

    def test_author_country_links_not_cartesian(self):
        s,aff,a,links,c=m.parse_record(entry(),search_view='COMPLETE')
        self.assertEqual(len(links),2)
        self.assertEqual(a[0]['countries'],'Thailand')
        self.assertEqual(a[1]['countries'],'United States')
        self.assertEqual(s['first_author_has_thai_affiliation'],True)
        self.assertTrue(s['distinct_Thai_and_foreign_affiliated_coauthors_observed'])
        self.assertTrue(s['all_author_metadata_complete'])

    def test_domestic_requires_complete_metadata(self):
        s,*_=m.parse_record(entry(second_country='Thailand'),search_view='COMPLETE')
        self.assertEqual(s['collaboration_class_conservative'],'thai_only_complete_returned_metadata')
        d=entry(second_country='Thailand'); d['author-count']['$']='500'
        s,*_=m.parse_record(d,search_view='COMPLETE')
        self.assertFalse(s['author_list_complete'])
        self.assertEqual(s['collaboration_class_conservative'],'unknown')

    def test_missing_country_never_domestic(self):
        d=entry();d['affiliation'][1].pop('affiliation-country')
        s,*_=m.parse_record(d,search_view='COMPLETE')
        self.assertEqual(s['collaboration_class_conservative'],'unknown')

    def test_standard_only_labels_observed_pattern_but_not_complete(self):
        d={'eid':'2-s2.0-1','affiliation':{'affilname':'Thai University','affiliation-country':'Thailand'}}
        s,*_=m.parse_record(d,search_view='STANDARD')
        self.assertEqual(s['affiliation_pattern_reported'],'Thailand_only_in_returned_metadata')
        self.assertEqual(s['collaboration_class_conservative'],'unknown')
        self.assertIsNone(s['first_author_has_thai_affiliation'])

    def test_missing_all_metadata_unknown(self):
        s,*_=m.parse_record()
        self.assertEqual(s['collaboration_class_conservative'],'unknown')
        self.assertFalse(s['all_author_metadata_complete'])

    def test_country_list_does_not_map_to_first_author(self):
        d=entry();d['author'][0]['afid']={'$':'MISSING'}
        s,*_=m.parse_record(d,search_view='COMPLETE')
        self.assertIsNone(s['first_author_has_thai_affiliation'])
        self.assertFalse(s['all_author_metadata_complete'])

    def test_single_dual_affiliated_author_is_not_distinct_coauthors(self):
        d=entry();d['author']=d['author'][:1];d['author'][0]['afid']=[{'$':'TH01'},{'$':'US02'}];d['author-count']['$']='1'
        s,*_=m.parse_record(d,search_view='COMPLETE')
        self.assertEqual(s['collaboration_class_conservative'],'international_affiliations_observed')
        self.assertFalse(s['distinct_Thai_and_foreign_affiliated_coauthors_observed'])

    def test_full_author_groups_add_secondary_affiliation(self):
        d=entry(second_country='Thailand')
        full={'authors':{'author':[{'@auid':'1','@seq':'1','ce:indexed-name':'A. Author','affiliation':{'@id':'TH01'}}]},
              'head':{'author-group':{'affiliation':{'@afid':'EXTRA','organization':{'$':'UK Institution'},'country':{'@iso-code':'gbr'}},
                     'author':{'@auid':'1','ce:indexed-name':'A. Author'}},
                     'correspondence':{'person':{'ce:surname':'Author'},'affiliation':{'organization':[{'$':'Thai University'}],'country':{'$':'Thailand'}}}}}
        s,_,authors,links,corr=m.parse_record(d,full,'COMPLETE')
        self.assertEqual(s['authors_retrieved'],2)
        self.assertEqual(len(links),3)
        self.assertIn('United Kingdom',authors[0]['countries'])
        self.assertTrue(s['corresponding_author_has_thai_affiliation'])
        self.assertEqual(corr[0]['institution'],'Thai University')

    def test_conflicting_affiliation_country_is_flagged(self):
        d=entry(second_country='Thailand')
        s,*_=m.parse_record(d,{'affiliation':{'@id':'TH01','affiliation-country':'United States'}},'COMPLETE')
        self.assertIn('conflicting_affiliation_country',s['quality_flags'])
        self.assertFalse(s['all_author_metadata_complete'])

    def test_input_deduplicates_eids_and_preserves_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'papers.csv';p.write_text('scopus_paper_id,year\nSCOPUS_ID:123,2016\n2-s2.0-123,2016\n124,2017\n')
            rows=m.load_input(p)
            self.assertEqual(len(rows),2)
            p.write_text('scopus_paper_id\nnot-an-id\n')
            with self.assertRaises(ValueError):m.load_input(p)

class FakeResponse:
    def __init__(self,data,status=200,headers=None):
        self.status=status;self.headers=headers or {};self.data=json.dumps(data).encode()
    def read(self):return self.data
    def __enter__(self):return self
    def __exit__(self,*args):return False

class FakeOpener:
    def __init__(self,responses):self.responses=list(responses);self.requests=[]
    def open(self,request,timeout):
        self.requests.append(request)
        value=self.responses.pop(0)
        if isinstance(value,Exception):raise value
        return value

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name);self.cache=m.Cache(self.path/'cache.sqlite')
    def tearDown(self):
        self.cache.db.close();self.tmp.cleanup()
    def client(self,responses):
        op=FakeOpener(responses)
        return m.Client('SECRET_TEST_KEY','SECRET_TEST_TOKEN',self.cache,opener=op,sleeper=lambda x:None),op
    def error(self,status,code,remaining=''):
        return HTTPError('https://api.elsevier.com/content/search/scopus',status,'error',
                         {'X-RateLimit-Remaining':remaining},io.BytesIO(json.dumps({'error-response':{'error-code':code,'error-message':'denied SECRET_TEST_KEY'}}).encode()))

    def test_secrets_never_in_urls_or_logs_and_403_is_explicit(self):
        client,op=self.client([self.error(403,'INSUFFICIENT_ACCESS')])
        with self.assertRaises(m.AccessDenied):client.request('/search/scopus',{'view':'COMPLETE','query':'EID(2-s2.0-1)'})
        self.assertNotIn('SECRET_TEST',op.requests[0].full_url)
        logs=str(self.cache.db.execute('SELECT * FROM api_log').fetchall())
        self.assertNotIn('SECRET_TEST',logs)
        self.assertIn('[REDACTED]',logs)

    def test_quota_stops_without_repeated_calls(self):
        client,op=self.client([self.error(429,'QUOTA_EXCEEDED','0')])
        with self.assertRaises(m.QuotaStop):client.request('/search/scopus',{'view':'COMPLETE'})
        self.assertEqual(len(op.requests),1)

    def test_throttle_retries(self):
        client,op=self.client([self.error(429,'RATE_LIMIT'),FakeResponse({'search-results':{'opensearch:totalResults':'0'}})])
        self.assertIn('search-results',client.request('/search/scopus',{'view':'COMPLETE'}))
        self.assertEqual(len(op.requests),2)

    def test_batch_join_uses_ids_not_return_order_and_reports_missing(self):
        entries=[entry('2-s2.0-103'),entry('2-s2.0-101')]
        client,_=self.client([FakeResponse({'search-results':{'opensearch:totalResults':'2','entry':entries}})])
        m.fetch_search(client,['2-s2.0-101','2-s2.0-102','2-s2.0-103'],'COMPLETE')
        self.assertEqual(self.cache.record('2-s2.0-102','COMPLETE')['status'],'not_returned')
        self.assertEqual(self.cache.record('2-s2.0-101','COMPLETE')['payload']['eid'],'2-s2.0-101')

    def test_pagination_not_truncated(self):
        client,_=self.client([FakeResponse({'search-results':{'opensearch:totalResults':'2','entry':[entry('2-s2.0-101')]}}),
                             FakeResponse({'search-results':{'opensearch:totalResults':'2','entry':[entry('2-s2.0-102')]}})])
        self.assertEqual(len(m.fetch_search(client,['2-s2.0-101','2-s2.0-102'],'COMPLETE')),2)

    def test_interrupted_batch_not_cached_as_missing(self):
        client,_=self.client([FakeResponse({'search-results':{'opensearch:totalResults':'2','entry':[entry('2-s2.0-101')]}}),self.error(429,'QUOTA_EXCEEDED','0')])
        with self.assertRaises(m.QuotaStop):m.fetch_search(client,['2-s2.0-101','2-s2.0-102'],'COMPLETE')
        self.assertIsNone(self.cache.record('2-s2.0-102','COMPLETE'))

    def test_full_id_mismatch_rejected(self):
        client,_=self.client([FakeResponse({'abstracts-retrieval-response':{'coredata':{'eid':'2-s2.0-999'}}})])
        with self.assertRaises(m.RetrievalError):m.fetch_full(client,'2-s2.0-101')
        self.assertIsNone(self.cache.record('2-s2.0-101','FULL'))

    def test_exports_and_persistent_resume(self):
        self.cache.put('2-s2.0-101','COMPLETE',entry())
        other=m.Cache(self.path/'cache.sqlite')
        self.assertEqual(other.record('2-s2.0-101','COMPLETE')['status'],'ok');other.db.close()
        rows=[{'eid':'2-s2.0-101','scopus_paper_id':'SCOPUS_ID:101'},
              {'eid':'2-s2.0-102','scopus_paper_id':'SCOPUS_ID:102'}]
        report=m.export_results(self.cache,rows,{r['eid'] for r in rows},self.path,'test')
        self.assertEqual(report['papers_with_authors'],1)
        with (self.path/'paper_affiliations.csv').open(encoding='utf-8-sig') as f:out=list(csv.DictReader(f))
        self.assertEqual(out[1]['collaboration_class_conservative'],'unknown')
        self.assertEqual(out[1]['first_author_has_thai_affiliation'],'')

    def test_full_workflow_resume_does_not_duplicate_authors(self):
        path=self.path/'input.csv';path.write_text('scopus_paper_id\n'+''.join(f'SCOPUS_ID:{i}\n' for i in range(101,106)))
        batch=lambda ids:FakeResponse({'search-results':{'opensearch:totalResults':str(len(ids)),
                                    'entry':[entry(f'2-s2.0-{i}') for i in ids]}})
        original=m.Client
        for attempt in (1,2):
            responses=[batch([101,102,103]),batch([101,102,103]),self.error(403,'INSUFFICIENT_ACCESS')]
            if attempt==1:responses.append(batch([104,105]))
            op=FakeOpener(responses)
            def factory(key,token,cache,delay):
                return original(key,token,cache,delay,opener=op,sleeper=lambda x:None)
            with patch.object(m,'Client',factory), patch('sys.stdout',new=io.StringIO()):
                report=m.run(path,self.path/'workflow',api_key='SECRET_TEST_KEY',inst_token='',smoke_test=False)
            self.assertEqual(report['papers_with_complete_author_metadata'],5)
            self.assertEqual(len(op.requests),4 if attempt==1 else 3)
        with (self.path/'workflow/authors.csv').open(encoding='utf-8-sig') as f:
            self.assertEqual(len(list(csv.DictReader(f))),10)

    def test_full_quota_does_not_block_standard_country_pass(self):
        path=self.path/'input.csv';path.write_text('scopus_paper_id\n'+''.join(f'SCOPUS_ID:{i}\n' for i in range(101,106)))
        def batch(ids):
            records=[]
            for i in ids:
                d=entry(f'2-s2.0-{i}');d.pop('author');d.pop('author-count');records.append(d)
            return FakeResponse({'search-results':{'opensearch:totalResults':str(len(records)),'entry':records}})
        op=FakeOpener([batch([101,102,103]),self.error(403,'INSUFFICIENT_ACCESS'),
                       self.error(429,'QUOTA_EXCEEDED','0'),batch([104,105])])
        original=m.Client
        def factory(key,token,cache,delay):
            return original(key,token,cache,delay,opener=op,sleeper=lambda x:None)
        with patch.object(m,'Client',factory),patch('sys.stdout',new=io.StringIO()):
            report=m.run(path,self.path/'fallback',api_key='SECRET_TEST_KEY',inst_token='',smoke_test=False)
        self.assertEqual(report['papers_with_country_metadata'],5)
        self.assertEqual(report['papers_with_authors'],0)

if __name__=='__main__':unittest.main()
