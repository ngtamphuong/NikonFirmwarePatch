#!/usr/bin/env python3
"""AF options on all 15 feature selections, with refusals. Offline bytes only; no camera, no execution."""
import argparse,binascii,concurrent.futures,itertools,json,os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from features import AF_OPTIONS,FEATURES,build,selected_af
from patches.z8prores.package import Package,require_official_input,sha
from verify import verify_pair
WORK={}
def need(ok,message):
    if not ok:raise RuntimeError(message)
def setup(stock,files):
    original=Path(stock).read_bytes();WORK.update(original=original,pkg=Package(original),files=files)
def refused(fn):
    try:fn()
    except (ValueError,KeyError):return True
    return False
def check(job):
    names,options=job;original,pkg=WORK['original'],WORK['pkg'];label='+'.join(names)+' with '+'+'.join(options)
    eg,meta=build(pkg.eg,'00.00','t0',names,models=WORK['files'],af=options)
    packet=pkg.replace_eg(eg,'eg2070_0000t0.bi')[0];rows=[]
    got=verify_pair(original,packet,names,expected_version='00.00',expected_tag='t0',af_options=options)
    need(got['af_options']==options and meta['af_options']==options,label+': detection')
    rows.append(dict(test=label,result='PASS',package_sha256=sha(packet)))
    wrong=[o for o in AF_OPTIONS if o not in options]
    need(refused(lambda:verify_pair(original,packet,names,af_options=wrong)),'Accepted wrong claim: '+label)
    rows.append(dict(test=label+': wrong claim',result='REJECTED'))
    if names==['video-recording'] and len(options)==2:
        layer=json.loads((ROOT/'resources/af-layer.json').read_text(encoding='utf-8'))['options']
        marks=[int(e['offset'],16) for k in ('single-point-open-gate','tracking') for e in layer[k]]
        for at in marks[::6]+marks[-4:]:
            bad=bytearray(eg);bad[at]^=1;bad[-2:]=binascii.crc_hqx(bad[:-2],0).to_bytes(2,'big')
            damaged=pkg.replace_eg(bytes(bad),'eg2070_0000t0.bi')[0]
            need(refused(lambda:verify_pair(original,damaged,names)),f'Accepted a changed bit at {at:#x}')
            rows.append(dict(test=f'one bit changed at {at:#x}',result='REJECTED'))
    return rows
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--stock',type=Path,required=True)
    ap.add_argument('--models',type=Path,default=ROOT/'resources/models');ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--jobs',type=int,default=min(6,os.cpu_count() or 1),help='each worker peaks near 1.5 GB')
    a=ap.parse_args();need(a.jobs>=1,'--jobs must be at least 1');need(not a.report.exists(),'Report exists')
    original=a.stock.read_bytes();require_official_input(original);rows=[];failures=[]
    every=[[f for f,on in zip(FEATURES,bits) if on] for bits in itertools.product((False,True),repeat=4)][1:]
    jobs=[(n,list(AF_OPTIONS)) for n in every]+[(n,[o]) for n in (['video-recording'],['raw-precapture']) for o in AF_OPTIONS]
    jobs.sort(key=lambda j:j[0]!=['video-recording'] or len(j[1])<2)      # the job with the bit checks first
    try:
        with concurrent.futures.ProcessPoolExecutor(a.jobs,initializer=setup,initargs=(str(a.stock),str(a.models))) as pool:
            for found in pool.map(check,jobs):rows.extend(found);print(found[0]['test']+': PASS',flush=True)
        for name,value in (('unknown option',['x']),('duplicate option',['tracking','tracking'])):
            need(refused(lambda:selected_af(value)),'Accepted '+name);rows.append(dict(test=name,result='REJECTED'))
    except Exception as exc:failures.append(str(exc));raise
    finally:
        a.report.write_text(json.dumps(dict(status='FAIL' if failures else 'PASS',scope='Offline AF option bytes and negative controls; not a camera test',tests=rows,failures=failures,checker_sha256=sha(Path(__file__).read_bytes()),input_sha256=sha(original)),indent=2)+'\n')
if __name__=='__main__':main()
