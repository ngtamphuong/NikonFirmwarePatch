#!/usr/bin/env python3
"""Generate resources/af-layer.json: pinned bytes of the AF options, against the stock image."""
import argparse,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from patches.z8prores.package import Package,require,require_official_input,sha
from patches.z8spaf import patcher as spaf
from features import FEATURES,af_layer,compose

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--stock',type=Path,required=True)
    ap.add_argument('--files',type=Path,default=ROOT/'resources/models');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    raw=a.stock.read_bytes();require_official_input(raw);eg=Package(raw).eg
    pins={n:dict(bytes=(a.files/n).stat().st_size,sha256=sha((a.files/n).read_bytes())) for n in spaf.FILES}
    files={n:(a.files/n).read_bytes() for n in spaf.FILES}
    real=spaf.load;spaf.load=lambda folder:files
    options={}
    # The open-gate hook is part of Video recording; the bytes must not depend on anything else.
    for key,name,feature in (('single-point','single-point','raw-precapture'),('single-point-open-gate','single-point','video-recording'),('tracking','tracking','raw-precapture')):
        img,_,_=compose(eg,[feature]);af_layer(img,[name],a.files,'clang','prebuilt')
        label={'single-point':'single-point AF: ','tracking':'subject tracking: '}[name]
        options[key]=[dict(offset=hex(e['offset']),bytes=len(e['new']),purpose=e['purpose'],old_sha256=sha(e['old']),new_sha256=sha(e['new']))
                      for e in sorted(img.edits,key=lambda e:e['offset']) if e['purpose'].startswith(label)]
    spaf.load=real
    at=lambda va:hex(va-0x40160000)
    a.output.write_text(json.dumps(dict(schema=1,single_point_source=spaf.SOURCE,single_point_version='v36-lite',single_point_files=pins,
        detect={'single-point':at(0x40DFF688),'tracking':at(0x40FEAEC0)},moved_hook=at(spaf.Q3_SITE),options=options),indent=2)+'\n')
    print({k:len(v) for k,v in options.items()})
if __name__=='__main__':main()
