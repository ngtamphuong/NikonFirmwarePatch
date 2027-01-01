"""Compose four feature groups against one exact original C3.11 payload."""
import binascii
import json
import re
from pathlib import Path
from patches.z8prores.package import require, sha
from patches.z8prores.patcher import public_words
from patches.z8prores.menu import Image
from patches.z8patch.compiled import load
from patches.z8patch.shared import Strings, VideoMenu, loader

FEATURES = ('video-recording','log-colour','still-photo-tools','raw-precapture')
ROOT = Path(__file__).resolve().parent
STOCK_SHA = 'f85e0138e2f5e660ece8560de62e0d12cb795e0e14983e50f20b61dce906c46c'


def selected_features(features):
    require(features and len(features)==len(set(features)) and set(features)<=set(FEATURES),
            'Select one or more supported features, without duplicates')
    return [f for f in FEATURES if f in features]


def compatibility(eg, features):
    chosen = selected_features(features)
    require(len(eg)==81807711 and sha(eg)==STOCK_SHA, 'Incompatible input: exact original C3.11 EG required')
    recipes=json.loads((ROOT/'resources/combinations.json').read_text(encoding='utf-8'))
    profile=dict(recipes['profiles']['+'.join(chosen)])
    profile['patches']=[recipes['patches'][i] for i in profile['patches']]
    return {'composition':profile}, eg[0x14EAA90:0x14EAA98].decode()


def compose(eg, features, compiler='clang', code_source='prebuilt', *, check_recipe=True):
    """Feature edits only. Maintainer recipe generation is explicit and separate."""
    chosen = selected_features(features)
    require(len(eg)==81807711 and sha(eg)==STOCK_SHA, 'Incompatible input: exact original C3.11 EG required')
    require(code_source in ('source','prebuilt'), 'Select prebuilt or source')
    modules = []
    if 'video-recording' in chosen:
        modules.extend(('framing','video-quality'))
    if 'log-colour' in chosen:
        modules.append('log-colour')
    photo = 'still-photo-tools' in chosen
    joint = photo and 'video-recording' in chosen
    condition_sources = {}
    img = Image(eg)
    strings,menu=Strings(),VideoMenu(eg)
    detail,callbacks={},{}

    def unit(name):
        code,meta=load(name,code_source,compiler)
        return code,{k:int(v['va'],16) for k,v in meta['symbols'].items()}

    def merge(feature,source,refinements=()):
        for e in source.edits:
            pc = 0x40160000+e['offset']
            if pc == 0x41184D8C and feature == 'photo-areas':
                continue  # final loader includes this area's private zero-filled buffers
            if joint and pc == 0x403A036C and feature in ('opengate-nraw','sdr-heif'):
                from patches.z8patch.photo_shared import branch_target
                condition_sources[feature] = branch_target(e)
                continue
            if joint and pc in (0x4032DC64,0x4032DD34) and feature == 'stars':
                continue  # first test the relocated photo icon range; miss enters this star accessor
            if menu.consumed(e):continue
            overlap=[x for x in img.edits if e['offset']<x['end'] and x['offset']<e['end']]
            if overlap:
                require(e['offset']+0x40160000 in refinements and len(overlap)==1,'Unregistered feature overlap')
                previous=overlap[0]
                require(previous['offset']<=e['offset'] and e['end']<=previous['end'],'Partial refinement')
                require(bytes(img.new[e['offset']:e['end']])==e['old'],'Refinement base mismatch')
                at=e['offset']-previous['offset'];data=bytearray(previous['new'])
                data[at:at+len(e['new'])]=e['new'];previous['new']=bytes(data)
                previous['purpose']+='; '+feature+': '+e['purpose']
                img.new[e['offset']:e['end']]=e['new']
            else:
                require(eg[e['offset']:e['end']]==e['old'],'Feature expects a non-stock base')
                img.put(e['offset'],e['new'],feature+': '+e['purpose'])

    if 'framing' in modules:
        from patches.z8opengate.patcher import build_main
        code,og_entries=unit('opengate')
        part,detail['opengate-nraw']=build_main(eg,code,og_entries,strings)
        menu.collect(part,0x2FC1)       # E2: "Video file type" row help id
        merge('opengate-nraw',part)
        from patches.z8anamorphic.patcher import build_main
        code,entries=unit('anamorphic')
        ap,detail['anamorphic']=build_main(bytes(part.new),code,entries,strings)
        menu.collect(ap,0x310F)
        merge('anamorphic',ap,(0x40960C98,0x40962B58,0x409616A4,0x407138D0))
        callbacks['anamorphic']=entries['ap_menu_refresh_hook']
        from patches.z8opengate.fix_sites import build_main as framing_fixes, REFINED
        fix_code,fix_entries=unit('framing-fixes')
        fixes,detail['framing-fixes']=framing_fixes(bytes(img.new),fix_code,fix_entries,og_entries,entries)
        merge('framing-fixes',fixes,REFINED)
    if 'video-quality' in modules:
        star,star_entries=unit('quality')
        if 'opengate-e1' in strings.groups:
            from patches.z8prores.help_text import family_help
            for translations in strings.groups['opengate-e1']:
                translations[-1] = family_help(translations[-1])
        from patches.z8prores.menu import build_main
        part,detail['prores']=build_main(eg,strings,star_entries['tier_hq_ok'])
        menu.collect(part,0x311B);merge('prores',part)
        callbacks['prores']=int(detail['prores']['entries']['refresh'],16)
        prores_ok=int(detail['prores']['entries']['ok'],16)
        from patches.z8h265.patcher import build_main
        code,entries=unit('h265')
        part,detail['h265']=build_main(eg,code,entries,strings,star_entries['tier_ok_star'])
        m=detail['h265']['menu']
        menu.add(0x315A,bytes.fromhex(m['row_hex']),int(m['row_table'],16))
        merge('h265',part);callbacks['h265']=entries['tier_refresh_hook']
        from patches.z8quality.patcher import build_main
        part,detail['stars']=build_main(eg,star,star_entries,entries['tier_ok_hook'],prores_ok)
        merge('stars',part)
    if 'log-colour' in chosen:
        from patches.z8log.patcher import build_main
        code,entries=unit('log')
        part,detail['log']=build_main(eg,code,entries,strings)
        menu.collect(part,0x2E38);merge('log',part)
        callbacks['log']=entries['lg_menu_refresh_hook']
    if 'raw-precapture' in chosen:
        from patches.z8precapture.patcher import edits
        code,meta=load('precapture',code_source,compiler)
        for e in edits(code,meta['symbols']):img.put(e['offset'],e['new'],e['purpose'],expect=e.get('expect'))
        from patches.z8precapture.menu.sites import apply as raw_menu
        code_menu,entries=unit('precapture-menu')
        require(0x409F0000+len(code)<=0x409FE000,'Pre-capture code reaches its private page 0x409FE000 (RAM alias 0xA0FFFE000)')
        for site,old,new in raw_menu(eg,code_menu,entries):
            img.put(site-0x40160000,new,'pre-capture RAW recording menu',expect=old)
        detail['precapture']=dict(code_sha256=meta['sha256'],code_bytes=len(code),diagnostics=False,
                                  space_fallback=True,remaining_count=True,dx=True,lossless_fallback='HE*')
        from patches.z8precapture.menu.sites import BASE as RAW_MENU_AT
        from patches.z8relbank.patcher import edits as rb_edits, CODE_AT as RB_AT
        require(RAW_MENU_AT+len(code_menu)<=RB_AT,'RAW menu code reaches the release-mode bank code')
        rb=rb_edits(eg)
        for e in rb:img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
        from patches.z8rsf.patcher import edits as rsf_edits, CODE_AT as RSF_AT, DATA_AT as RSF_DATA
        require(RAW_MENU_AT+len(code_menu)<=RSF_AT,'RAW menu code reaches the recall release-mode code')
        require(0x409F0000+len(code)<=RSF_DATA,'Pre-capture code reaches the recall release-mode pages')
        rsf=rsf_edits(eg,strings)
        for e in rsf:img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
        from patches.z8rsf.shortcut import edits as shortcut_edits
        shortcut=shortcut_edits(eg)
        for e in shortcut:img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
        detail['recall-settings-menu']=dict(edits=len(shortcut))
        from patches.z8prebtn.patcher import edits as pre_edits, AT as PRE_AT
        pre=pre_edits(eg,strings)
        for e in pre:img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
        detail['button-functions']=dict(edits=len(pre),at=hex(PRE_AT),bytes=len(pre[0]['new']))
        detail['recall-release-modes']=dict(edits=len(rsf),code_at=hex(RSF_AT),code_bytes=len(rsf[0]['new']))
        detail['release-mode-banks']=dict(edits=len(rb),code_at=hex(RB_AT),code_bytes=len(rb[0]['new']))
    if photo:
        from patches.z8pixelshift.patcher import build_main
        code,meta=load('pixelshift',code_source,compiler)
        af,_=load('pixelshift-af',code_source,compiler)
        screens,entries=unit('pixelshift-ui')
        part,detail['pixelshift']=build_main(eg,code,meta['symbols'],af,screens,entries,strings)
        merge('pixelshift',part)
        from patches.z8heif.patcher import build_main as heif
        part, detail['sdr-heif'] = heif(eg,strings,unit)
        merge('sdr-heif',part)
        from patches.z8area.patcher import build_main as crop
        part, detail['photo-areas'] = crop(eg,strings,unit,star_entries if joint else None)
        merge('photo-areas',part)
        from patches.z8focusview.patcher import edits as focus_edits, AT as FOCUS_AT
        focus=focus_edits(eg)
        for e in focus:img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
        detail['focus-shift-view']=dict(edits=len(focus),at=hex(FOCUS_AT),bytes=len(focus[0]['new']))
        if joint:
            from patches.z8patch.photo_shared import emit_condition
            emit_condition(img,condition_sources)
    if 'framing' in modules:
        from patches.z8opengate.e1 import refresh_file_type_rows
        detail['opengate-nraw']['e1']['file_type_page']['rows_rebuilt_after_groups']=refresh_file_type_rows(img)
    from patches.z8patch import about_page
    detail['about']=about_page.emit(img,strings,chosen,unit)
    detail['strings']=strings.emit(img)
    if callbacks:
        code,entries=unit('shared')
        detail['menu']=menu.emit(img,modules,code,entries,callbacks)
    else:detail['menu']=None
    detail['loader']=loader(img,modules + (['still-photo-tools'] if photo else []))
    require(detail['loader']['end']=='0x40ba3000', 'Copy boundary would reach About NFP state')
    rows = [dict(offset=hex(e['offset']),bytes=len(e['new']),purpose=e['purpose'],
                 old_sha256=sha(e['old']),new_sha256=sha(e['new'])) for e in sorted(img.edits,key=lambda r:r['offset'])]
    if check_recipe:
        profile = compatibility(eg,chosen)[0]['composition']
        require(rows==profile['patches'], 'Generated edits differ from the reviewed combination recipe')
    return img, detail, rows


AF_OPTIONS = ('single-point','tracking')


def selected_af(names):
    names = list(names or ())
    require(len(names)==len(set(names)) and set(names)<=set(AF_OPTIONS),'Select supported AF options, without duplicates')
    return [n for n in AF_OPTIONS if n in names]


def af_layer(img, chosen, folder, compiler, code_source):
    """AF options, added after the feature groups. Their bytes are pinned in resources/af-layer.json."""
    out = {}
    if 'single-point' in chosen:
        from patches.z8spaf import patcher as spaf
        require(folder is not None,'Single-point AF subject detection needs the folder with its files')
        out['single-point'] = spaf.apply(img,spaf.load(folder))
    if 'tracking' in chosen:
        from patches.z8track import patcher as track
        code,meta = load('track',code_source,compiler)
        out['tracking'] = track.apply(img,code,{k:int(v['va'],16) for k,v in meta['symbols'].items()})
    return out


def build(eg, version, tag, features, compiler='clang', code_source='prebuilt', subjects=(), models=None, af=(), merge_log=False):
    chosen = selected_features(features)
    profiles, old_identity = compatibility(eg,chosen)
    public_words(version)
    require(re.fullmatch(r'[a-z][0-9]',tag), 'Tag must be a lowercase letter and digit')
    require(not merge_log or 'still-photo-tools' in chosen, 'The merge log needs still-photo-tools')
    img, detail, _ = compose(eg,chosen,compiler,code_source)
    if merge_log:
        from patches.z8pixelshift.patcher import write_log
        write_log(img)
    # Networks are pinned one by one and touch no feature bytes, so they stay outside the feature recipes.
    from patches.z8subject.patcher import edits as subject_edits, selected_subjects
    subjects = selected_subjects(subjects)
    require(not subjects or models is not None, 'Replacing subject-detection models needs the model folder')
    for e in subject_edits(eg,subjects,models) if subjects else ():
        img.put(e['offset'],e['new'],e['purpose'],expect=e['old'])
    detail['af'] = af_layer(img,selected_af(af),models,compiler,code_source)
    from patches.z8patch import about_page
    text = f'{version}.{tag}'.encode()
    detail['about'].update(about_page.stamp(img,text.decode(),(ROOT/'resources/combinations.json').read_bytes()))
    for at, raw, why in [(0xEB29FC,public_words(version),'public version'),
                         (0x14EAA90,text,'runtime identity'),(len(eg)-11,text,'trailer identity')]:
        img.put(at,raw,why)
    img.put(len(eg)-2,binascii.crc_hqx(img.new[:-2],0).to_bytes(2,'big'),'EG CRC16')
    result = bytes(img.new)
    require(binascii.crc_hqx(result,0)==0,'Invalid final payload CRC')
    end, rows, preserved = 0, [], []
    for e in sorted(img.edits,key=lambda r:r['offset']):
        at = e['offset']
        require(end<=at and result[end:at]==eg[end:at],'Change outside declared windows')
        if end<at:
            preserved.append(dict(start=end,end=at,sha256=sha(eg[end:at])))
        rows.append(dict(offset=at,bytes=len(e['new']),purpose=e['purpose'],
                         before_sha256=sha(e['old']),after_sha256=sha(e['new'])))
        end=e['end']
    require(result[end:]==eg[end:],'Unlisted final change')
    return result,dict(features=chosen,subject_models=subjects,af_options=selected_af(af),merge_log=bool(merge_log),input_identity=old_identity,output_identity=text.decode(),
                       profiles={k:v['id'] for k,v in profiles.items()},edits=rows,preserved_ranges=preserved,
                       all_bytes_outside_edits_preserved=True,details=detail)
