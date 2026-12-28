#!/usr/bin/env python3
"""Subject-detection model replacement: selections, refusals and a damaged network. Offline only."""
import argparse,binascii,concurrent.futures,json,os,sys,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from features import build
from patches.z8prores.package import Package,require_official_input,sha
from patches.z8subject.patcher import BASE,SUBJECTS,catalog,load,rows_for,selected_subjects
from verify import verify_pair

def need(ok,message):
    if not ok:raise RuntimeError(message)

FEATURE=['raw-precapture'];MODELS=catalog()['models'];WORK={}

def setup(stock,models):
    """Each worker decodes the stock package once and builds the unmodified-network reference once."""
    original=Path(stock).read_bytes();pkg=Package(original);WORK.update(original=original,pkg=pkg,models=models)
    WORK.update(plain=make([]))

def make(subjects):return build(WORK['pkg'].eg,'00.00','t0',FEATURE,subjects=subjects,models=WORK['models'])[0]
def pack(eg):return WORK['pkg'].replace_eg(eg,'eg2070_0000t0.bi')[0]
def refused(fn):
    try:fn()
    except (ValueError,KeyError):return True
    return False

def with_models(rows):
    out=bytearray(WORK['plain'])
    for r in rows:
        lo=int(r['address'],16)-BASE;out[lo:lo+r['bytes']]=load(r,WORK['models'])
    return out

def check(job):
    kind,value=job;original,stock=WORK['original'],WORK['pkg'].eg
    if kind=='select':
        eg=make(value) if value else WORK['plain'];name='+'.join(value) or 'nothing selected'
        need(eg[:-2]==with_models(rows_for(value))[:-2],name+': selection changed other bytes')
        for r in MODELS:
            lo=int(r['address'],16)-BASE
            if r['subject'] not in value:need(eg[lo:lo+r['bytes']]==stock[lo:lo+r['bytes']],r['name']+': Nikon network not kept')
        packet=pack(eg)
        need(verify_pair(original,packet)['subject_models']==value,name+': detection')
        verify_pair(original,packet,FEATURE,subject_models=value)
        wrong=[s for s in SUBJECTS if s not in value]
        need(refused(lambda:verify_pair(original,packet,FEATURE,subject_models=wrong)),'Accepted wrong claim: '+name)
        return [dict(test=name,result='PASS',package_sha256=sha(packet)),dict(test=name+': wrong claim',result='REJECTED')]
    bad=with_models(MODELS);r=MODELS[value];lo=int(r['address'],16)-BASE
    if kind=='bit':bad[lo+r['bytes']//2]^=1;name='one bit changed: '+r['name']
    else:bad[lo:lo+r['bytes']]=stock[lo:lo+r['bytes']];name='only part of a subject replaced: without '+r['name']
    bad[-2:]=binascii.crc_hqx(bad[:-2],0).to_bytes(2,'big');packet=pack(bytes(bad))
    need(refused(lambda:verify_pair(original,packet,FEATURE)),'Accepted negative control: '+name)
    return [dict(test=name,result='REJECTED')]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--stock',type=Path,required=True)
    ap.add_argument('--models',type=Path,default=ROOT/'resources/models');ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--jobs',type=int,default=min(6,os.cpu_count() or 1),help='checks run in parallel; each worker peaks near 1.5 GB')
    a=ap.parse_args();need(a.jobs>=1,'--jobs must be at least 1');need(not a.report.exists(),'Report exists')
    original=a.stock.read_bytes();require_official_input(original);rows=[];failures=[]
    jobs=[('select',v) for v in [[]]+[[s] for s in SUBJECTS]+[list(SUBJECTS)]]
    jobs+=[('bit',i) for i in range(len(MODELS))]
    jobs+=[('part',i) for i,r in enumerate(MODELS) if sum(m['subject']==r['subject'] for m in MODELS)>1]
    try:
        with concurrent.futures.ProcessPoolExecutor(a.jobs,initializer=setup,initargs=(str(a.stock),str(a.models))) as pool:
            for found in pool.map(check,jobs):
                rows.extend(found);print(found[0]['test']+': '+found[0]['result'],flush=True)
        def reject(name,fn):need(refused(fn),'Accepted negative control: '+name);rows.append(dict(test=name,result='REJECTED'))
        reject('unknown subject',lambda:selected_subjects(['fish']))
        reject('duplicate subject',lambda:selected_subjects(['birds','birds']))
        with tempfile.TemporaryDirectory(prefix='nikon-models-') as folder:
            row=rows_for(['birds'])[0];path=Path(folder)/row['file']
            reject('missing model file',lambda:load(row,folder))
            raw=bytearray((a.models/row['file']).read_bytes());path.write_bytes(raw[:-1])
            reject('short model file',lambda:load(row,folder))
            raw[1000]^=1;path.write_bytes(raw)
            reject('damaged model file',lambda:load(row,folder))
    except Exception as exc:
        failures.append(str(exc));raise
    finally:
        a.report.write_text(json.dumps(dict(status='FAIL' if failures else 'PASS',scope='Offline model placement and negative controls; no camera or network execution',tests=rows,failures=failures,checker_sha256=sha(Path(__file__).read_bytes()),input_sha256=sha(original)),indent=2)+'\n')

if __name__=='__main__':main()
