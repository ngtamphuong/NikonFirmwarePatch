"""Pixel shift merge: engine, its screens, the menu row and the texts, as edits of the stock image.

engine     src/, resources/pixelshift.bin and pixelshift-af.bin: card scan, NEF decoder, merge, NEFX writer, worker task.
           Its bytes are those of v0.5.6; one call is redirected here (PROBE_SITE).  The screens it also contains are not
           used any more.
screens    ui/, resources/pixelshift-ui.bin: group list, question, progress and result.  pages.py makes their pages from
           stock pages, languages.py their texts.
menu row   seventh row of the stock page "Pixel shift shooting" (state BDh).
"""
import re
import struct
from pathlib import Path

from patches.z8patch.image import branch, table_copy
from patches.z8prores.menu import Image
from patches.z8prores.package import require
from . import languages
from .pages import BASE, CLEAR_DIALOG, CLEAR_LIST, DIALOG, LIST, OK, PROGRESS, STATES, STAY, Pages, offset

# write_log() of the engine: returns at once, unless the build asks for PSMERGE.LOG (verify.py knows both forms)
LOG_SITE, LOG_ON, LOG_OFF = 0x409AAA58, bytes.fromhex('ff8301d1'), bytes.fromhex('c0035fd6')
LOG_PURPOSE = 'merge engine: no log file'
ENGINE, AF_KERNEL = 0x40990000, 0x409D8000
UI_CODE, UI_CODE_END = 0x409B8000, 0x409C0000           # SPECS['pixelshift-ui'] in z8patch/compiled.py
PAGES, DATA, DATA_END = 0x409DA000, 0x409DE000, 0x409E2000           # DATA is UI_DATA in ui/ui.c
RUNTIME_SOURCE, RUNTIME_END = 0x409ED000, 0x409F0000    # zeros, copied to the private page A0FFED000h at a cold start
# Photo menu callbacks of the engine: after the stock ones they settle a merge whose page was left.
CALLBACKS = {0x4bf1670: 'psm_photo_entry', 0x4bf1690: 'psm_photo_refresh'}
PROBE_SITE = 0x4099CC8C                                 # card scan: bl psm_probe_metadata, now ui_probe
# The menu row
HOST, HOST_ROWS, HOST_POINTERS, HOST_COUNT = 0xBD, 0x43DFAE20, 0x43DFAF28, 6
HOST_ITEM = 0x3B97                                      # in no row, MOVZ immediate or aligned u32 of the image
OK_EVENTS, OK_ACTION = (0x286, 0x28B, 0x29F, OK), 0x403B1BA8
TABLES, BLOBS = 0x311C5A0, 0x387AF58                    # string tables and texts per language


def check_sources(symbols):
    """ui/ uses functions and the private structure of the engine by address: both must be those of the engine."""
    folder = Path(__file__).parent
    names = dict(re.findall(r'#define ENGINE_(\w+) (0x\w+)u\n', (folder / 'ui/engine.h').read_text(encoding='utf-8')))
    require(len(names) > 15 and all(int(symbols[n]['va'], 16) == int(a, 16) for n, a in names.items()),
            'merge screens: engine addresses')
    engine = (folder / 'src/firmware.c').read_text(encoding='utf-8')
    runtime = (folder / 'ui/runtime.h').read_text(encoding='utf-8')
    for first, last in (('typedef struct {\n    int fd;', '} native_file;'), ('typedef struct {\n    native_file files',
                        '} native_context;'), ('typedef struct {\n    uint32_t magic', '} psm_runtime;')):
        part = engine[engine.index(first):engine.index(last) + len(last)]
        require(part in runtime, 'merge screens: engine structures')


def menu_row(stock, ids, open_page, available):
    """Rows, pointers and events of "Pixel shift shooting" with the merge as the seventh row: (data, offsets)."""
    page = struct.unpack_from('<Q', stock, STATES + 96 * HOST + 80)[0]
    host = struct.unpack_from('<4QH', stock, offset(page))
    require(host == (0x80001000, 0x43DFAD10, HOST_ROWS, HOST_POINTERS, HOST_COUNT), 'stock Pixel shift shooting page')
    rows = stock[HOST_ROWS - BASE:HOST_ROWS - BASE + 44 * HOST_COUNT]
    pointers = struct.unpack_from(f'<{HOST_COUNT}Q', stock, HOST_POINTERS - BASE)
    row = list(struct.unpack_from('<11I', rows, 44 * (HOST_COUNT - 1)))     # "Starting storage folder": no value
    require(row[4:7] == [0x101040, 0xFFFF, 0x2DBD], 'stock Starting storage folder row')
    row[0], row[1], row[2], row[6] = ids['label'], ids['help'], ids['label'], HOST_ITEM
    seen = []

    def event(key, action, guard, target):
        if key in OK_EVENTS:
            require(action == OK_ACTION and target == 0xBE, 'stock Pixel shift shooting OK transition')
            seen.append(key)
            return key, open_page, available, STAY
        return key, action, guard, target
    table = table_copy(stock, pointers[0], event)                   # the table of row 0 has the help events
    require(sorted(seen) == sorted(OK_EVENTS), 'stock Pixel shift shooting OK events')
    return offset(page) + 16, rows + struct.pack('<11I', *row), pointers, table


def write_log(img):
    """Option: the merge writes its log to the memory card."""
    edit, = (e for e in img.edits if e['offset'] == LOG_SITE - BASE)
    require(edit['new'] == LOG_OFF and edit['purpose'].endswith(LOG_PURPOSE), 'merge log switch')
    edit.update(new=LOG_ON, purpose='pixelshift: merge engine: log file')
    img.new[edit['offset']:edit['end']] = LOG_ON


def build_main(stock, engine, symbols, af_kernel, ui, ui_symbols, strings):
    img = Image(stock)

    def put(why, at, new, zero=False):
        img.put(at, new, why, expect_zero=zero)

    check_sources(symbols)
    calls = ui_symbols
    languages.check(stock, TABLES, BLOBS, BASE)
    ids = dict(zip(('label', 'help', 'all', 'merge', 'question'), strings.add('pixelshift', languages.menu())))
    ids.update(zip(('format', 'incomplete', 'failed'), strings.add_tail('pixelshift', languages.dialogs())))

    probe = int(symbols['psm_probe_metadata']['va'], 16)
    engine = bytearray(engine)
    require(engine[PROBE_SITE - ENGINE:PROBE_SITE - ENGINE + 4] == branch(PROBE_SITE, probe, link=True),
            'merge engine: header check of the card scan')
    engine[PROBE_SITE - ENGINE:PROBE_SITE - ENGINE + 4] = branch(PROBE_SITE, calls['ui_probe'], link=True)
    require(ENGINE + len(engine) <= UI_CODE and UI_CODE + len(ui) <= UI_CODE_END, 'merge engine reaches the screens')
    log = LOG_SITE - ENGINE
    require(symbols['write_log']['va'] == hex(LOG_SITE) and engine[log:log + 4] == LOG_ON, 'merge engine: log writer')
    put('merge engine: scan, NEF decoder, merge, NEFX writer, worker', ENGINE - BASE, bytes(engine[:log]), zero=True)
    put(LOG_PURPOSE, LOG_SITE - BASE, LOG_OFF, zero=True)
    put('merge engine: second part', LOG_SITE + 4 - BASE, bytes(engine[log + 4:]), zero=True)
    put('merge engine: AF kernel', AF_KERNEL - BASE, af_kernel, zero=True)
    put('merge screens: code', UI_CODE - BASE, ui, zero=True)
    for at, name in CALLBACKS.items():
        put(f'photo menu callback -> {name}', at, struct.pack('<Q', int(symbols[name]['va'], 16)))

    pages = Pages(stock, PAGES, calls, ids)
    records = {LIST: pages.list(), PROGRESS: pages.progress()}
    dialogs = pages.dialogs()
    footer = pages.footer()
    at, rows, pointers, table = menu_row(stock, ids, calls['ui_open'], int(symbols['psm_menu_available']['va'], 16))
    rows, table = pages.put(rows), pages.put(table)
    pointers = pages.put(struct.pack(f'<{HOST_COUNT + 1}Q', *pointers, table))
    require(PAGES + len(pages.data) <= DATA, 'merge pages reach their texts')
    put('merge screens: rows, layouts and events', PAGES - BASE, bytes(pages.data), zero=True)
    put('Pixel shift shooting page: rows and events with the merge row', at,
        struct.pack('<QQH', rows, pointers, HOST_COUNT + 1))
    for where, new, why in footer:
        put('merge screens: ' + why, where, new)

    def state(number):
        return struct.unpack_from('<12Q', stock, STATES + 96 * number)
    dialog_record = state(DIALOG)[10]
    data = struct.pack('<Q', dialog_record) + b''.join(dialogs)
    data += languages.table(DATA + len(data))
    require(DATA + len(data) <= DATA_END, 'merge texts too long')
    put('merge screens: dialogs and texts in all menu languages', DATA - BASE, data, zero=True)
    records[DIALOG] = dialogs[0]
    for number, clear, name in ((LIST, CLEAR_LIST, 'list'), (DIALOG, CLEAR_DIALOG, 'dialog'),
                                (PROGRESS, CLEAR_DIALOG, 'merge')):
        put(f'state {number:#x}: page of the merge {name}', offset(state(number)[10]), records[number])
        put(f'state {number:#x}: callbacks of the merge {name}', offset(state(number)[5]),
            struct.pack('<5Q', calls[f'ui_{name}_entry'], calls[f'ui_{name}_exit'], clear, 0, calls[f'ui_{name}_refresh']))
    return img, dict(engine_bytes=len(engine), af_bytes=len(af_kernel), screen_bytes=len(ui), page_bytes=len(pages.data),
                     text_bytes=len(data), string_ids=ids)
