"""Select named suppliers and independent English or French wording matches."""
import argparse, csv, gzip, hashlib, json, re, tempfile, unicodedata
from datetime import datetime, timezone, date
from decimal import Decimal
from calendar import monthrange
from pathlib import Path
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[1]
ID='d8f85d91-7dec-4fd1-8055-483b77225d8b'
RESOURCE='fac950c0-00d5-4ec1-a4d3-9cbebf98a305'
INDEX='https://open.canada.ca/data/en/dataset/'+ID
API='https://open.canada.ca/data/api/3/action/package_show?id='+ID
FIELDS=['period','vendor','department','instrument','originalCents','amendmentCents','contractCents','reference','procurement','filedVendor','description','contractDate','tags','comments','more','descriptionFr','commentsFr','moreFr','namedSupplier','bids','procedure']
TEXT=['description_en','comments_en','additional_comments_en','description_fr','comments_fr','additional_comments_fr']

def normalized(s):
    text=unicodedata.normalize('NFD',s.casefold())
    return re.sub('[^a-z0-9]+',' ',''.join(c for c in text if not unicodedata.combining(c))).strip()

def cents(s):
    if not s.strip():return None
    n=Decimal(s)*100
    if n!=int(n):raise ValueError('Fractional cent')
    return int(n)

def fiscal_bounds(period):
    first,last,quarter=period.split('-')
    start_month={'Q1':4,'Q2':7,'Q3':10,'Q4':1}[quarter]
    year=int(last if quarter=='Q4' else first)
    return date(year,start_month,1).isoformat(),date(year,start_month+2,monthrange(year,start_month+2)[1]).isoformat()

def rules(config):
    names={}
    for group,aliases in config['suppliers'].items():
        for alias in aliases:
            key=normalized(alias)
            if not key or names.setdefault(key,group)!=group:raise ValueError('Conflicting supplier alias')
    # Separators include hyphens, but phrases cannot run across source fields.
    terms={normalized(term):tag for tag,phrases in config['terms'].items() for term in phrases}
    # Different tags can overlap, e.g. Google Cloud and Cloud.
    patterns=[(tag,re.compile(r'\b(?:'+'|'.join(re.escape(x).replace(r'\ ',r'[\W_]+') for x in phrases)+r')\b',re.I)) for tag,phrases in config['terms'].items()]
    if not terms or '' in terms:raise ValueError('Empty wording filter')
    quick=re.compile('|'.join(p.pattern for _,p in patterns),re.I)
    return names,patterns,quick

def select_row(line,start,matchers):
    period=line['reporting_period']
    if not re.fullmatch(r'20\d\d-20\d\d-Q[1-4]',period) or period<start or int(period[5:9])!=int(period[:4])+1:return
    names,patterns,quick=matchers
    group=names.get(normalized(line['vendor_name']))
    texts=[line[k].strip() for k in TEXT]
    combined='|'.join(texts)
    tags=[tag for tag,p in patterns if any(p.search(t) for t in texts)] if quick.search(combined) else []
    if not group and not tags:return
    return [period,group or line['vendor_name'].strip() or 'No supplier name',line['owner_org'],line['instrument_type'] or 'unknown',
            cents(line['original_value']),cents(line['amendment_value']),cents(line['contract_value']),line['reference_number'],line['procurement_id'],
            line['vendor_name'],texts[0],line['contract_date'],tags,*texts[1:],bool(group),line['number_of_bids'],line['solicitation_procedure']]

def request(url):
    return urlopen(Request(url,headers={'User-Agent':'CoolCode Cloud Ledger'}),timeout=180)

def source():
    with request(API) as stream:resources=json.load(stream)['result']['resources']
    return next(x for x in resources if x['id']==RESOURCE)

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'md5').hexdigest()

def verify(path,resource):
    if path.stat().st_size!=int(resource['size']) or digest(path)!=resource['hash'].lower():
        raise ValueError('Download differs from federal catalogue size or checksum')

def encode(obj):return (json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode()

def collect(path,config):
    matchers=rules(config)
    records=[];departments={};scanned=0
    with path.open(encoding='utf-8-sig',newline='') as src:
        for line in csv.DictReader(src):
            scanned+=1
            row=select_row(line,config['start'],matchers)
            if not row:continue
            departments[row[2]]=line['owner_org_title'].split(' | ')[0]
            records.append(row)
    if scanned<500000 or len(records)<5000 or len(departments)<50:raise ValueError('Incomplete contract download')
    periods=sorted({r[0] for r in records})
    info=dict(retrieved=datetime.now(timezone.utc).date().isoformat(),count=len(records),firstPeriod=periods[0],latestPeriod=periods[-1],
              periodStart=fiscal_bounds(periods[0])[0],periodEnd=fiscal_bounds(periods[-1])[1],source=INDEX,departments=departments,fields=FIELDS,
              scanned=scanned,sourceMD5=digest(path),periods=periods,terms=config['terms'],aliases=config['suppliers'])
    return info,sorted(records,key=lambda r:(r[0],r[7]),reverse=True)

def save(info,rows,out):
    out.mkdir(exist_ok=True)
    status=out/'status.json'
    if status.exists():
        old=json.loads(status.read_text())
        if info['latestPeriod']<old['latestPeriod'] or len(rows)<old['count']*.8:raise ValueError('Unexpected loss of coverage')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)
        files=[]
        for year in sorted({r[0][:4] for r in rows},reverse=True):
            name='contracts-'+year+'.json.gz'
            (stage/name).write_bytes(gzip.compress(encode([r for r in rows if r[0].startswith(year)]),mtime=0))
            files.append(name)
        (stage/'index.json').write_bytes(encode(dict(info,files=files)))
        (stage/'status.json').write_bytes(encode({k:info[k] for k in ['retrieved','count','firstPeriod','latestPeriod','periodStart','periodEnd','scanned','sourceMD5']}))
        for p in stage.iterdir():p.replace(out/p.name)
        for p in out.glob('contracts*.json.gz'):
            if p.name not in files:p.unlink()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--file',type=Path);args=ap.parse_args()
    resource=source()
    with tempfile.TemporaryDirectory() as tmp:
        path=args.file or Path(tmp)/'contracts.csv'
        if not args.file:
            with request(resource['url']) as raw,path.open('wb') as target:
                while chunk:=raw.read(1024*1024):target.write(chunk)
        verify(path,resource)
        info,rows=collect(path,json.loads((ROOT/'config.json').read_text()))
        save(info,rows,ROOT/'web/data')
        print('Reviewed',info['scanned'],'source rows, selected',len(rows),'in',len(info['departments']),'institutions')
if __name__=='__main__':main()
