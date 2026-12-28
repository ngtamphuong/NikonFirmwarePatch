"""Public source adapted from the pinned research implementation; regular files only."""
from patches.z8prores.package import require
import struct
from patches.z8prores.menu import Image
from patches.z8prores.a64 import Block
from patches.z8patch.image import branch, table_copy
BASE = 1075183616
CAVE, SLOT_END = (1083768832, 1084162048)
RUNTIME_SOURCE, RUNTIME = (1084149760, 43218030592)
UI_VA = 1084071936
AF_VA = 1084063744
TABLES_VA = 1083047936
LOADER = 1092111756
STOCK_LOADER = '081e9fd26811a8f2'
GAP = (7731440, 11141120)
STOCK_SHA = 'f85e0138e2f5e660ece8560de62e0d12cb795e0e14983e50f20b61dce906c46c'
FACTORY_SHA = 'd67413c2ede6b9ce8887175f20700bd9fbad2a973a4820968c45503d15d80d96'
INIT_VA, INIT_OFF = (42991648768, 78721024)
FLAGS = ['--target=aarch64-none-elf', '-O2', '-ffreestanding', '-fno-builtin', '-fno-stack-protector', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '-mgeneral-regs-only', '-mstrict-align', '-Wall', '-Wextra', '-Werror']
ENTRY = 'psm_menu_action'
SOURCES = ('ps8.c', 'firmware.c', 'job.c', 'job.h', 'nefx.c', 'nefx.h', 'nef.c', 'nef.h', 'psm.c', 'psm.h', 'crc32_slice8.inc', 'group.c', 'group.h', 'af_window.c', 'af_window.h', 'afrow.c', 'afrow.h', 'afrow_fma_a64.c', 'io_pipe.c', 'io_pipe.h', 'browser.c', 'browser.h', 'browser_fw.inc', 'thumbnail.c', 'thumbnail.h', 'ui_strings.h')
TABLE_DIR, BLOB_DIR, LANGUAGES, STOCK_ENTRIES = (51496352, 59223896, 36, 3137)
PIXEL_SHIFT_STRING = 2222
ROW_ALL = 2
ROW_ALL_STOCK = (1082, 65535, 65535, 0, 1052737, 2884, 11434, 262148, 4294967295, 4294967295, 2)
ROW_EVENTS = 63373224
STATES, PAGES, PAGES_END = (79690944, 79440912, 79560192)
SUBMENU = 29
SUB_CALLBACKS, SUB_PAGE = (79632464, 79525312)
SUB_CALLBACKS_STOCK = (1079925436, 0, 1077617168, 1079925444, 0)
SUB_LAYOUT, SUB_TITLE = (63375352, 933)
CURSOR = 1077608520
TEMPLATE_STATE, TEMPLATE_PAGE = (30, 79525392)
TEMPLATE_LAYOUT, TEMPLATE_ROWS, TEMPLATE_TITLE = (63375664, 63375936, 346)
TEMPLATE_ROW = 2
TEMPLATE_ROW_STOCK = (748, 65535, 65535, 0, 1052736, 65535, 10640, 262148, 4294967295, 4294967295, 2)
TEMPLATE_OK = ((646, 34), (651, 34), (671, 34), (686, 34))
LAYOUT_BYTES = 272
PROGRESS_LAYOUT, FOOTER_RESOURCE, FOOTER_OK = (1136180440, 15, 2713)
REVIEW_LAYOUT_VA, TITLE_RESOURCE, LAYOUT_RESOURCES = (1084147712, 2, 17)
C5_PAGE_RAM = 42992466496
# Browser page inside the stock menu frame, as the stock page "Pixel shift shooting" (state 0xBD, layout 0x43DFAD10):
# header from x = 76 beside the sidebar, back icon node 6.  Page flag 0x10 is set on every full-width stock menu page and
# on none with the sidebar; 0x800 makes the page entry skip drawing the parent page (state 1, the sidebar).
MENU_LAYOUT, MENU_PAGE_FLAGS, MENU_TOUCH = (0x43DFAD10, 0x80001008, (0x43ED1278, 1))
MENU_LEFT, MENU_VIEW = (76, (76, 58, 708, 424))
BACK_ICON, BACK_NODE, BACK_EVENT, MENU_EVENT = (0x3A5, 6, 0x306, 0x27E)   # stock 0x403AE748 gives node 6 event 0x306
# Browser hooks, between the review layout and the runtime image.  The compiled unit is unchanged; two of its
# instructions are redirected here.
UI_HOOKS_VA = 0x409ECD00
SCAN_SITE, SCAN_WORD, SCAN_BLANK = (0x40993370, 0x529B6A88, 0x409932F0)    # mov w8,#0xdb54; empty-label path
COUNTER_SITE, COUNTER_WORD = (0x409931A0, 0x52800021)                      # mov w1,#1 before FW_DYNAMIC(counter, w1)
SCAN_TEXT_POLLS = 10                                                       # GUI polls of 100 ms
CLEAR_SITE, CLEAR_WORD = (0x40994BF4, 0xD63F0100)                          # blr x8: page entry's own FW_SCREEN(3,7)
ENTRY_SCAN_SITE, ENTRY_SCAN_WORD, ENTRY_SCANNED = (0x40994C04, 0x889FFEBF, 0x40994C70)     # stlr wzr,[x21]
ENTRY_POLL_SITE = 0x40994C80                                               # bl browser_poll
# mov w1,#0x19 (photo shooting menu) before FW_TRANSITION: progress page MENU (2) and OK, browser MENU
PARENT_SITES, PARENT_WORD = ((0x409922A4, 0x409922C4, 0x40992344, 0x40995378), 0x52800321)
# Runtime page offsets (psm_runtime); OPENING is past the structure, inside its private 12 KiB page.
STATE, STATUS, SERIAL, CLAIMED, WAIT_POLLS, BROWSER_PAGE, OPENING = (0x4, 0xC, 0x10, 0x14, 0x24, 0x688, 0x2FF0)
NO_MEMORY, REQUEST_TARGET, STAY = (5, 0xC, 0x68C)
OPEN_POLLS = 50                                                            # of 10 ms: at most half a second
FW_SLEEP, FW_TIMER_CANCEL, FW_CHANGE_PAGE = (0x40D2D654, 0x403D7144, 0x403AD6D8)   # change page, no redraw
# The menu row: seventh in the stock page "Pixel shift shooting" (state 0xBD)
HOST_STATE, HOST_PAGE, HOST_ROWS, HOST_POINTERS, HOST_COUNT = (0xBD, 0xA028CF7C0, 0x43DFAE20, 0x43DFAF28, 6)
HOST_ITEM = 0x3B97                                 # census: in no row, MOVZ immediate or aligned u32 of the all-feature EG
HIDE_LIST = 1118992264
CALLBACKS = {79631984: (1079875332, 'psm_photo_entry'), 79632016: (1079875592, 'psm_photo_refresh')}
OK_EVENTS = (646, 651, 671, 686)
OK_ACTION, NEW_TARGET = (1077615528, 197)
EVENTS_ALL, OK_EVENTS_ALL, OK_TARGET_ALL = (1138791584, (646, 671, 686), 29)
FS_DISPATCH = 1076734092
FS = {1076734540: ('open', 4), 1076734636: ('close', 5), 1076734796: ('read', 7), 1076734904: ('write', 8), 1076735012: ('seek', 9), 1076735236: ('create', 12), 1076735320: ('rename', 13), 1076735400: ('remove', 14), 1076736156: ('list', 23), 1076736428: ('exists', 26)}
STOCK_CALLS = {1087554568: 'heap allocate (bytes, 0)', 1087554632: 'heap free', 1087551672: 'dc cvac by line (clean before a write)', 1087551944: 'dc civac by line (around a read)', 1079027440: 'menu child by item id', 1077881120: 'set text slot', 1077042504: 'menu item content kind', 1079875332: 'stock photo menu entry callback', 1079875592: 'stock photo menu refresh callback', 1077445792: 'power timer kind', 1077445816: 'power timer hold', 1077445376: 'power timer set', 1077855128: 'settings get', 1077855132: 'settings set', 1077870296: 'redraw request'}
STOCK_CALLS.update({1087558808: 'create persistent worker task', 1087559116: 'start worker', 1087559252: 'sleep worker', 1077768324: 'arm GUI one-shot timer', 1077768516: 'cancel GUI timer', 1077536784: 'find page container', 1077037356: 'find child node', 1077895708: 'dynamic text', 1077877464: 'progress percentage', 1077536840: 'mark container', 1077597860: 'transition menu state', 1077872528: 'screen redraw setup', 1077896284: 'text content slot', 1077895860: 'mark enclosing progress container dirty', 1087552552: 'create persistent event flag (12 bytes, multiple waiters)', 1087552652: 'set event bits', 1087552712: 'clear event bits', 1087552940: 'timed OR event wait, auto-clear matched bits (0x21)', 1076797476: 'stock raw image submission', 1076786900: 'stock graphics completion fence', 1077011416: 'current drawing surface extent', 1077011504: 'native text/image intrinsic size', 1077466712: 'native menu orientation', 1077011112: 'native widget rectangle setter', 1077602420: 'arrange native list rows after a visibility change', 1077603128: 'rebuild native scroll view', 1077603364: 'native scrollbar geometry', 1077616336: 'set native row disabled state and colors', 1077613604: 'native previous row, focus and scroll', 1077613396: 'native next row, focus and scroll', 1077608148: 'native enabled row count', 1077608312: 'native focus state', 1077537988: 'set native drawing view rectangle', 1077874104: 'native drawing view id', 1077538156: 'native view rectangle'})
STOCK_CALLS.update({1077877228: 'append embedded primitive child to native row list', 1077076380: 'stock language-specific text font family', 1077010808: 'native text kind reset and rebind with glyph release', 1077074772: 'current native text language', 1077881432: 'bounded UTF-16 dynamic text slot'})
STOCK_CALLS.update({0x4032E2A0: 'menu text size for language and label',
                    0x4032E364: 'menu horizontal and vertical glyph scales',
                    0x4032E554: 'menu glyph tracking for language and label'})
STOCK_POINTERS = {1077014624: 'stock native folder row draw including its children', 1077870196: 'GUI redraw predicate', 1077870152: 'container render predicate'}
REDRAW_TAIL = 1079474776
STOCK_CALLS.update({a: f'FS request {op:#x} ({name})' for a, (name, op) in FS.items()})
RAM_WORDS = [(43002800208 + 18432 - 10529, 43002800208 + 18432 - 10529 + 24, 'borrowed item disabled bytes; saved and restored'), (RUNTIME, RUNTIME + 12288, 'private task/UI state; zeroed by the cold-start copy only (PS5: revalidated each job)'), (43002877096 + 252 * 24, 43002877096 + 297 * 24, 'borrowed dynamic text slots; content and descriptor restored at browser exit'), (43002117640, 43002117640 + 769 * 16, 'stock task registry 0x40D2CAA8 kind 0 (read only)')]
RAM_WORDS += [(C5_PAGE_RAM + 8, C5_PAGE_RAM + 16, 'C5 page record layout pointer (RAM copy of image 0x4BDAA40): stock or PS11 review layout')]
RAM_WORDS += [(43002884296 + 16 * f, 43002884296 + 16 * (f + 1), 'native dynamic font cache; browser save/restore, persistent photo-row status at font 4') for f in (4, 519, 520, 522, 523, 525, 526, 528, 529, 531, 532, 543)]
DELETE_WRAPPER = 1082538988
MENU_TEXT = {'zh-TW': ('像素位移合成', '選擇兩張卡的 4/8/16/32 張組，選擇後確認合成。已合成的組可再次合成，原有檔案保留。MENU 返回。合成時按 MENU 取消。', '\uefff選擇', '\uea82\uea83返回', '上次合成結果'), 'zh-CN': ('像素变化合成', '选择两张卡的 4/8/16/32 张组，选择后确认合成。已合成的组可再次合成，原有文件保留。MENU 返回。合成时按 MENU 取消。', '\uefff选择', '\uea82\uea83返回', '上次合成结果'), 'en': ('Pixel shift merge', 'Browse 4/8/16/32-shot groups on both cards. Select groups, then confirm the merge. Merged groups can be merged again. Existing files are kept. MENU returns. MENU cancels a running merge.', '\uefffSelect', '\uea82\uea83Back', 'Last merge result')}

def strings(base, entries):
    """PS7: four new strings for all 36 languages (row 45's label and help, the submenu's two rows; PS11: a fifth, the
    progress page title for a result shown later), appended after the base's `entries`
    table entries (stock: 3136 strings + end); the language family is chosen from each language's stock "pixel shift"
    string (the collaborator's choice)."""
    tables, blobs, new_tables, labels = ([], [], [], [])
    for k in range(LANGUAGES):
        tables.append(struct.unpack_from('<Q', base, TABLE_DIR + 8 * k)[0] - BASE)
        blobs.append(struct.unpack_from('<Q', base, BLOB_DIR + 8 * k)[0] - BASE)
    for k in range(LANGUAGES):
        offsets = list(struct.unpack_from(f'<{entries}i', base, tables[k]))
        stock = base
        a, b = (offsets[PIXEL_SHIFT_STRING], offsets[PIXEL_SHIFT_STRING + 1])
        stock_label = stock[blobs[k] + a:blobs[k] + b].decode('utf-16le')
        texts = MENU_TEXT['zh-TW' if '像素' in stock_label and '攝' in stock_label else 'zh-CN' if '像素' in stock_label else 'en']
        pool = set(stock[blobs[k] + offsets[0]:blobs[k] + offsets[entries - 1]].decode('utf-16le', 'replace'))
        ok = stock[blobs[k] + offsets[FOOTER_OK]:blobs[k] + offsets[FOOTER_OK + 1]].decode('utf-16le')
        require(ok.lstrip('\u200f').startswith('\uefff'), ('stock OK button string', k, ok))
        missing = sorted({c for c in ''.join(texts) if c != ' ' and c not in pool})
        require(not missing, ('glyphs absent from the stock strings of language', k, missing))
        labels.append(dict(language=k, stock=stock_label, label=texts[0], help=texts[1], row_newest=texts[2], row_all=texts[3], review_title=texts[4], glyphs_in_stock_strings=True))
        new_tables.append((offsets, list(texts)))
    return (tables, blobs, new_tables, labels)

def ui_hooks(symbols):
    """Small routines for the browser page and its menu row: (code, {name: address}).

    scan        label of the only row while the cards are scanned: empty at first, "Scanning cards..." after about one
                second.  It counts in wait_polls, which browser_poll uses only until a worker has taken the job
                (claimed == serial) and browser_post clears for each job.
    counter     the page counter is visible only with more than one page (over 20 groups).  x26 - 0xC = &browser.scan.
    back        the back icon's event acts as MENU: confirmation -> list -> Pixel shift shooting menu.
    open        OK on the menu row.  The stock page entry clears the screen, calls the page callbacks and only then
                places the rows, so a page that starts its scan there first shows an empty list.  This routine scans
                while the previous menu is still on screen (at most OPEN_POLLS * 10 ms; a longer scan goes on behind
                the page as before), changes the page with the callbacks held back (OPENING), and draws once.  A result
                waiting for review still goes to the progress page through the stock transition.
    entry_scan  page entry: keeps the scan made by `open` instead of starting another.
    poll        page entry's first poll, and
    refresh     the page's refresh callback: nothing while `open` changes the page.
    """
    va = {k: int(v['va'], 16) for k, v in symbols.items()}
    b = Block(UI_HOOKS_VA)

    def ldar_w(rt, rn):
        b.raw(0x88DFFC00 | rn << 5 | rt)

    def opening(rt, base):                          # rt = OPENING, base = runtime
        b.mov_x64(base, RUNTIME)
        b.ldr_w(rt, base, OPENING)

    b.label('scan')
    b.mov_x64(9, RUNTIME)
    b.ldr_w(10, 9, WAIT_POLLS)
    b.ldr_w(11, 9, SERIAL)
    b.ldr_w(12, 9, CLAIMED)
    b.cmp_w(11, 12)
    b.b_cond('ne', 'scan_test')                     # browser_poll is counting
    b.add_xi(10, 10, 1)
    b.str_w(10, 9, WAIT_POLLS)
    b.label('scan_test')
    b.cmp_wi(10, SCAN_TEXT_POLLS)
    b.b_cond('hs', 'scan_text')
    b.b(SCAN_BLANK)
    b.label('scan_text')
    b.raw(SCAN_WORD)
    b.b(SCAN_SITE + 4)

    b.label('counter')
    b.raw(0xF85F4349)                               # ldur x9,[x26,#-0xc]  scan
    b.mov_w(1, 0)
    b.cbz_x(9, 'counter_out')
    b.raw(0x9141E129)                               # add x9,x9,#0x78,lsl #12
    b.ldr_w(9, 9, 0x16F8)                           # ngroups
    b.cmp_wi(9, 20)
    b.raw(0x1A9F97E1)                               # cset w1,hi
    b.label('counter_out')
    b.ret()

    b.label('back')
    b.mov_w(1, MENU_EVENT)
    b.b(va['ps8_browser_event'])

    b.label('entry_scan')                           # x21 = &state (not 1 here), x19 = &browser
    opening(9, 8)
    b.cmp_wi(9, 2)
    b.b_cond('eq', 'entry_kept')
    b.raw(ENTRY_SCAN_WORD)
    b.b(ENTRY_SCAN_SITE + 4)
    b.label('entry_kept')
    b.b(ENTRY_SCANNED)

    b.label('poll')
    opening(9, 8)
    b.cbnz_w(9, 'held')
    b.b(va['browser_poll'])
    b.label('refresh')
    opening(9, 8)
    b.cbnz_w(9, 'held')
    b.b(va['ps8_browser_refresh'])
    b.label('held')
    b.mov_w(0, 0)
    b.ret()

    b.label('open')                                 # x0 = transition request, target at +0xC (0x68C: stay)
    b.stp_pre(29, 30, -48)
    b.add_xi(29, 31, 0)
    b.stp(19, 20, 16)
    b.str_x(21, 31, 32)
    b.mov_x(19, 0)
    b.mov_x64(20, RUNTIME)
    b.mov_w(9, 0)                                   # the runtime page survives a power cycle
    b.str_w(9, 20, OPENING)
    b.mov_w(9, SUBMENU)
    b.str_w(9, 19, REQUEST_TARGET)
    b.bl(va[ENTRY])                                 # may turn the target into 0xC5 (review)
    b.ldr_w(9, 19, REQUEST_TARGET)
    b.cmp_wi(9, SUBMENU)
    b.b_cond('ne', 'open_out')
    b.mov_w(9, STAY)
    b.str_w(9, 19, REQUEST_TARGET)
    b.mov_w(9, 1)
    b.str_w(9, 20, OPENING)
    b.mov_w(0, 0)
    b.bl(va['ps8_browser_entry'])                   # no page yet: borrow the text slots, start the scan
    b.mov_w(21, OPEN_POLLS)
    b.label('open_wait')
    b.add_xi(9, 20, STATE)
    ldar_w(9, 9)
    b.cmp_wi(9, 1)
    b.b_cond('ne', 'open_ready')
    b.mov_w(0, 10)
    b.bl(FW_SLEEP)
    b.subs_wi(21, 21, 1)
    b.b_cond('ne', 'open_wait')
    b.b('open_page')
    b.label('open_ready')
    b.ldr_w(9, 20, STATUS)
    b.cmp_wi(9, NO_MEMORY)                          # no worker: put everything back and open as before
    b.b_cond('ne', 'open_page')
    b.mov_w(0, 0)
    b.bl(va['ps8_browser_exit'])
    b.mov_w(9, 0)
    b.b('open_change')
    b.label('open_page')
    b.mov_w(9, 2)
    b.label('open_change')
    b.str_w(9, 20, OPENING)
    b.mov_w(0, 2)
    b.mov_w(1, SUBMENU)
    b.bl(FW_CHANGE_PAGE)
    b.mov_w(9, 0)
    b.str_w(9, 20, OPENING)
    b.ldr_x(9, 20, BROWSER_PAGE)
    b.cbz_x(9, 'open_failed')
    b.mov_w(0, 0x1A)                                # one poll timer only
    b.bl(FW_TIMER_CANCEL)
    b.bl(va['browser_poll'])                        # publishes the scan, draws the page, starts the timer
    b.b('open_out')
    b.label('open_failed')
    b.mov_w(0, 0)
    b.bl(va['ps8_browser_exit'])
    b.label('open_out')
    b.mov_w(0, 0)
    b.ldr_x(21, 31, 32)
    b.ldp(19, 20, 16)
    b.ldp_post(29, 30, 48)
    b.ret()

    raw = b.bytes()
    require(UI_HOOKS_VA + len(raw) <= RUNTIME_SOURCE, 'Browser hooks reach the runtime image')
    return raw, dict(b.labels)

def build_main(stock, code, symbols, af_code, strings_context):
    base = stock
    img = Image(stock)
    facts = {}

    def put(why, at, new, zero=False):
        img.put(at, new, why, expect_zero=zero)

    def data_off(va):
        return va - INIT_VA + INIT_OFF if va >= INIT_VA else va - BASE
    entries = strings(stock, STOCK_ENTRIES)[2]
    strings_context.add('pixelshift', [r[1] for r in entries])
    ids = dict(zip(('label', 'help', 'row_newest', 'row_all', 'review_title'), range(3142, 3147)))
    entry = {k: int(symbols[k]['va'], 16) for k in ('psm_photo_entry', 'psm_photo_refresh')}
    hooks, hook_at = ui_hooks(symbols)
    code = bytearray(code)
    for site, old, new in ((SCAN_SITE, SCAN_WORD, branch(SCAN_SITE, hook_at['scan'])),
                           (COUNTER_SITE, COUNTER_WORD, branch(COUNTER_SITE, hook_at['counter'], link=True)),
                           (CLEAR_SITE, CLEAR_WORD, struct.pack('<I', 0xD503201F)),
                           (ENTRY_SCAN_SITE, ENTRY_SCAN_WORD, branch(ENTRY_SCAN_SITE, hook_at['entry_scan'])),
                           (ENTRY_POLL_SITE, struct.unpack('<I', branch(ENTRY_POLL_SITE, int(symbols['browser_poll']['va'], 16), link=True))[0],
                            branch(ENTRY_POLL_SITE, hook_at['poll'], link=True)),
                           *((at, PARENT_WORD, struct.pack('<I', 0x52800001 | HOST_STATE << 5)) for at in PARENT_SITES)):
        require(struct.unpack_from('<I', code, site - CAVE)[0] == old, 'Compiled browser differs at a hook site')
        code[site - CAVE:site - CAVE + 4] = new
    code = bytes(code)
    put('P1 PS3 code and read-only tables (merge, NEF decoder, NEFX writer, native adapter)', CAVE - BASE, code, zero=True)
    put('PS11 AF kernel', AF_VA - BASE, af_code, zero=True)
    for at, (_, name) in CALLBACKS.items():
        put(f'P3 photo menu callback -> {name}', at, struct.pack('<Q', entry[name]))
    page = list(struct.unpack_from('<10Q', stock, 79464272))
    require(page[:5] == [2147754248, PROGRESS_LAYOUT, 1136181596, 1136181640, 1], 'Unexpected firmware structure')
    footer = struct.unpack_from('<17I', stock, PROGRESS_LAYOUT - BASE + 68 * FOOTER_RESOURCE)
    require(footer[0] == 2786 and footer[1] == 35 and (footer[14] == 4929), 'stock progress footer button')
    c5 = struct.unpack_from('<12Q', base, STATES + 96 * 197)
    require(c5[0] == 12910594 and c5[10] == C5_PAGE_RAM and (data_off(C5_PAGE_RAM) == 79538752), 'state C5 page record')
    title = struct.unpack_from('<17I', stock, PROGRESS_LAYOUT - BASE + 68 * TITLE_RESOURCE)
    require(title[0] == 2638 and title[1] == 31 and (title[14] == 4915), 'stock progress title resource')
    require(not any(stock[PROGRESS_LAYOUT - BASE + 68 * 16:PROGRESS_LAYOUT - BASE + 68 * 17]), 'resource 16 ends the layout')
    facts['progress_footer'] = dict(layout=hex(PROGRESS_LAYOUT), resource=FOOTER_RESOURCE, words=[hex(x) for x in footer], running_string='0xae2', result_string=hex(FOOTER_OK))
    events_ui = []
    for i in range(64):
        e, action, guard, target = struct.unpack_from('<4Q', stock, 1136503936 - BASE + 32 * i)
        if e == 638:
            action = int(symbols['psm_modal_action']['va'], 16)
            guard = 0
        elif e in (646, 651, 686):
            action = int(symbols['psm_modal_ok']['va'], 16)
            guard = 0
        else:
            action = 1077615528
            guard = 1077615708
        events_ui.extend((e, action, guard, 1676))
        if e == 955:
            break
    else:
        raise AssertionError('progress event terminator')
    ui = struct.pack('<Q', UI_VA + 8) + struct.pack('<' + 'Q' * len(events_ui), *events_ui)
    sub_at = UI_VA + (len(ui) + 15 & ~15)

    def resource(va, index=0):
        return list(struct.unpack_from('<17I', stock, va - BASE + index * 68))

    def rect(r, coords):
        x0, y0, x1, y1 = coords
        r[6:10] = [x0 | y0 << 16, x1 | y1 << 16] * 2
        return r
    menu = [resource(MENU_LAYOUT, i) for i in range(4)]
    require(menu[0][1] == 6 and menu[0][6] == MENU_LEFT and menu[0][14] == 3 and menu[1][0] == PIXEL_SHIFT_STRING
            and menu[1][1] == 1 and menu[2][:2] == [BACK_ICON, 4] and menu[2][14] == BACK_NODE and not any(menu[3]),
            'stock Pixel shift shooting layout')
    header, title, back = menu[:3]
    title = rect(title, (82, 8, 525, 48))
    title[0] = ids['label']
    title[14] = 5120
    background = rect(resource(1138697736, 0), (0, 56, 720, 426))
    background[10:14] = [35] * 4
    background[14] = 5121
    footer = rect(resource(1138697736, 7), (MENU_LEFT, 426, 720, 480))
    footer[14] = 5122
    # Factory two-button group 149 builds distinct touch targets from real keys.
    # Its designer supplies icon spacing and right-to-left ordering.
    buttons = resource(0x43DF0E74)
    require(buttons[:3] == [149, 11, 2], 'Unexpected native footer group')
    group_ptr, = struct.unpack_from('<Q', stock, 0x42AC1C58 - BASE + 8 * 149)
    require(struct.unpack_from('<3I', stock, data_off(group_ptr)) == (0xAE2, 0xABD, 0xFFFF),
            'Unexpected native MENU and OK key list')
    keys = struct.iter_unpack('<2I', stock[0x42AD0110-BASE:0x42AD0110-BASE+164*8])
    first_event = {}
    for key, event in keys:
        first_event.setdefault(key, event)
    require((first_event[0xAE2], first_event[0xABD]) == (0x27E, 0x2AE),
            'Unexpected native footer actions')
    buttons[14] = 5123
    counter = rect(resource(1138697736, 5), (529, 8, 645, 48))
    counter[0] = 276
    counter[2:4] = [2, 2]                                                  # right-aligned beside the back icon
    counter[14] = 5125
    counter[10:14] = [56, 56, 39, 39]
    layout = b''.join((struct.pack('<17I', *r) for r in [header, title, footer, buttons, counter, back])) + bytes(68)
    rows_va = sub_at + len(layout)
    count = 24
    rows_blob = bytearray()
    template = list(struct.unpack_from('<11I', stock, 1139930884 - BASE))
    for i in range(count):
        row = template.copy()
        row[0] = 252 + i
        row[4] |= 65
        row[6] = 18432 + i
        rows_blob += struct.pack('<11I', *row)
    ptrs_va = rows_va + len(rows_blob)
    table_va = ptrs_va + 8 * count
    browser_events = (638, 643, 644, 645, 646, 651, 669, 670, 671, 672, 686, BACK_EVENT, 955)
    actions = {BACK_EVENT: hook_at['back'], 955: 0}
    tables_blob = b''.join((struct.pack('<4Q', e, actions.get(e, int(symbols['ps8_browser_event']['va'], 16)), 0, 1676) for e in browser_events))
    page_va = table_va + len(tables_blob)
    sub_page = bytearray(stock[79558672:79558672 + 80])
    struct.pack_into('<4Q', sub_page, 0, MENU_PAGE_FLAGS, sub_at, rows_va, ptrs_va)
    struct.pack_into('<H', sub_page, 32, count)
    struct.pack_into('<8h', sub_page, 34, *MENU_VIEW, *MENU_VIEW)            # both orientations, as stock menu pages
    struct.pack_into('<QH', sub_page, 64, *MENU_TOUCH)
    sub_blob = layout + rows_blob + struct.pack('<' + 'Q' * count, *[table_va] * count) + tables_blob + sub_page
    ui += bytes(sub_at - UI_VA - len(ui)) + sub_blob
    # Seventh row of the stock Pixel shift shooting page; the six stock rows and their event tables are kept.
    host = struct.unpack_from('<10Q', stock, data_off(HOST_PAGE))
    host_state = struct.unpack_from('<12Q', stock, STATES + 96 * HOST_STATE)
    require(host_state[10] == HOST_PAGE and host[:4] == (0x80001000, MENU_LAYOUT, HOST_ROWS, HOST_POINTERS)
            and host[4] & 0xFFFF == HOST_COUNT, 'stock Pixel shift shooting page')
    host_rows = stock[HOST_ROWS - BASE:HOST_ROWS - BASE + 44 * HOST_COUNT]
    host_pointers = struct.unpack_from(f'<{HOST_COUNT}Q', stock, HOST_POINTERS - BASE)
    merge_row = list(struct.unpack_from('<11I', host_rows, 44 * (HOST_COUNT - 1)))      # "Starting storage folder": no value
    require(merge_row[4:7] == [0x101040, 0xFFFF, 0x2DBD], 'stock Starting storage folder row')
    merge_row[0], merge_row[1], merge_row[2], merge_row[6] = ids['label'], ids['help'], ids['label'], HOST_ITEM
    seen = []

    def merge_event(event, action, guard, target):
        if event in OK_EVENTS:
            require(action == OK_ACTION and target == 0xBE, 'stock Pixel shift shooting OK transition')
            seen.append(event)
            return event, hook_at['open'], int(symbols['psm_menu_available']['va'], 16), STAY
        return event, action, guard, target
    merge_table = table_copy(stock, host_pointers[0], merge_event)                      # row 0's table: has the help events
    require(sorted(seen) == sorted(OK_EVENTS), 'stock Pixel shift shooting OK events')
    ui += bytes(-len(ui) % 16)
    host_rows_va = UI_VA + len(ui)
    host_blob = host_rows + struct.pack('<11I', *merge_row)
    host_blob += bytes(-len(host_blob) % 16)
    host_pointers_va = host_rows_va + len(host_blob)
    merge_table_va = host_pointers_va + 8 * (HOST_COUNT + 2)
    host_blob += struct.pack(f'<{HOST_COUNT + 2}Q', *host_pointers, merge_table_va, 0) + merge_table
    ui += host_blob
    put('P3 Pixel shift shooting page: rows and event tables with the merge row', data_off(HOST_PAGE) + 16,
        struct.pack('<QQH', host_rows_va, host_pointers_va, HOST_COUNT + 1))
    submenu_page = dict(page=hex(page_va), layout=hex(sub_at), rows=hex(rows_va), row_tables=[hex(table_va)], template_page='0x4bdf810', template_row=0, row_count=count, frame_template='0x43df2608', menu_template=hex(MENU_LAYOUT))
    require(UI_VA + len(ui) <= REVIEW_LAYOUT_VA, 'Unexpected firmware structure')
    review_layout = bytearray(stock[PROGRESS_LAYOUT - BASE:PROGRESS_LAYOUT - BASE + 68 * LAYOUT_RESOURCES])
    struct.pack_into('<I', review_layout, 68 * TITLE_RESOURCE, ids['review_title'])
    require(REVIEW_LAYOUT_VA + len(review_layout) <= RUNTIME_SOURCE, 'Unexpected firmware structure')
    require(REVIEW_LAYOUT_VA + len(review_layout) <= UI_HOOKS_VA, 'Unexpected firmware structure')
    put('P8 browser hooks: menu row, single drawing at opening, scan label, page counter, back icon', UI_HOOKS_VA - BASE, hooks, zero=True)
    page[3] = UI_VA
    put('P5 private progress events; P6 submenu page (layout, rows, row tables, page record)', UI_VA - BASE, ui, zero=True)
    put(f'P6 state {SUBMENU:#x} page -> the new submenu page {page_va:#x}', STATES + 96 * SUBMENU + 80, struct.pack('<Q', page_va))
    put('P6 PS8 browser state callbacks', SUB_CALLBACKS, struct.pack('<5Q', int(symbols['ps8_browser_entry']['va'], 16), int(symbols['ps8_browser_exit']['va'], 16), 1079280800, 0, hook_at['refresh']))
    put('P5 hidden C5 page becomes modal progress page', 79538752, struct.pack('<10Q', *page))
    put('P7 PS11 review copy of the progress layout (title resource 2 -> "Last merge result")', REVIEW_LAYOUT_VA - BASE, bytes(review_layout), zero=True)
    callbacks = [int(symbols[k]['va'], 16) for k in ('psm_modal_entry', 'psm_modal_exit')]
    callbacks += [1079280800, 0, int(symbols['psm_modal_refresh']['va'], 16)]
    require(struct.unpack_from('<5Q', stock, 79639424) == (1079913516, 1079913612, 1077617168, 1079913616, 0), 'Unexpected firmware structure')
    put('P5 private modal state callbacks', 79639424, struct.pack('<5Q', *callbacks))
    return (img, dict(code_bytes=len(code), af_code_bytes=len(af_code), string_ids=ids))
