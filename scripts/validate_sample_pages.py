#!/usr/bin/env python3
"""Check generated sample download pages and all their local links."""
import argparse
from datetime import date
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
from subprocess import check_output
from time import time_ns
import json
ROOT=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
 def __init__(self):
  super().__init__();self.links=[];self.ids=set();self.lang=None;self.cards={};self.card=None
 def handle_endtag(self,tag):
  if tag=='article':
   assert self.card['url'] not in self.cards
   self.cards[self.card['url']]=self.card['dates']
   self.card=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if 'id' in a:self.ids.add(a['id'])
  if tag=='article':self.card={'dates':[]}
  if tag=='time' and self.card is not None:
   self.card['dates'].append(date.fromisoformat(a['datetime']).isoformat())
  if tag in ['a','link'] and 'href' in a:
   self.links.append(a['href'])
   if self.card is not None and a['href'].endswith('.pdf'): self.card['url']=a['href']
cli=argparse.ArgumentParser()
cli.add_argument('--public', action='store_true', help='also check the deployed GitHub Pages HTML')
args=cli.parse_args()
m=json.loads((ROOT/'releases/pdf-manifest.json').read_text());expected={e['new_download_url'] for e in m['entries']};count=0;linkcount=0
records=json.loads((ROOT/'releases/pdf-publication-dates.json').read_text())
dates={}
for e in m['entries']:
 record=records.get(e['sample_id'])
 values=[]
 if record:
  values.append(record['first_published_on'])
  if record['current_sha256']==e['sha256'] and 'last_updated_on' in record:
   assert record['last_updated_on']>=values[0],e['sample_id']
   values.append(record['last_updated_on'])
 dates[e['new_download_url']]=values
for file in sorted((ROOT/'docs/samples').glob('*/index.html')):
 content=file.read_text()
 p=Links();p.feed(content);assert p.lang==file.parent.name
 assert p.cards==dates,file
 if args.public:
  url='https://tyamada.github.io/manga-prompt-kit/samples/'+file.parent.name+'/?dates='+str(time_ns())
  live=check_output(['curl','-qfsSL','--proto','=https','--proto-redir','=https',
                     '--max-time','25','-H','Cache-Control: no-cache',url]).decode()
  assert live==content,url
 assert {link for link in p.links if link.endswith('.pdf')}==expected,file
 assert len([link for link in p.links if link.endswith('.pdf')])==len(expected)
 assert p.ids=={e['language_key'] for e in m['entries']}
 for link in p.links:
  parsed=urlparse(link)
  if parsed.scheme or parsed.netloc:assert parsed.scheme=='https';continue
  q=(file.parent/unquote(parsed.path)).resolve()
  if q.is_dir():q=q/'index.html'
  assert q.is_file(),(file,link)
  assert q.is_relative_to(ROOT/'docs'),(file,link)
  linkcount+=1
 count+=1
assert count==14
print(f'PASS: {count} language pages; {len(expected)} PDFs each; {linkcount} local links.')
