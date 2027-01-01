"""Pages of Pixel shift merge: rows, layouts, event tables and records, made from stock pages of the camera.

    list        state 1Dh, a stock menu page with the footer of "Delete > Select date" (state 261h)
    dialogs     state 4E7h, a stock page that nothing opens: one record per dialog, copied into its place before it opens.
                The question is made from "Copy image(s)?" (28Dh), the messages from "Copy complete" and "Copy failed"
                (289h, 290h)
    progress    state C5h, from "Copying" (288h)

ui/ui.c has the code.  The dialogs keep the sidebar and the dimmed list behind them, as the stock ones.
"""
import struct

from patches.z8prores.package import require

BASE = 0x40160000
INIT_VA, INIT_OFF = 0xA02808000, 0x4B13000
STATES = 0x4BFFCC0                                          # 96 bytes each: +28h callbacks, +50h page record
STAY, MAIN_MENU, END = 0x68C, 1, 0x3BB
SWALLOW = (0x403B1BA4, 0x403B1C5C)                          # action and guard of a stock key that does nothing
CLEAR_LIST, CLEAR_DIALOG = 0x405484A0, 0x403B2210           # third callback of the stock pages
LIST, PROGRESS, DIALOG = 0x1D, 0xC5, 0x4E7
# The list: header and view of the stock page "Pixel shift shooting" (state BDh), footer bar and buttons of state 261h
MENU_LAYOUT, DELETE_LAYOUT, TITLE_STYLE = 0x43DFAD10, 0x43D3C750, 0x43DF2608
MENU_FLAGS, MENU_TOUCH, VIEW = 0x80001008, (0x43ED1278, 1), (76, 58, 708, 424)
ROW_TEMPLATE = 0x43F1F704                                   # folder list row: text, icons and thumbnail as children
ROWS, ROW_ITEM, SLOT = 20, 0x4800, 0xFC                     # as in ui.c
QUESTION_ITEM, MESSAGE_ITEM, PROGRESS_ITEM = 0x4814, 0x4816, 0x4817
NODE_COUNTER, NODE_MESSAGE, NODE_BAR, NODE_TEXT = 0x1405, 0x1406, 0x1334, 0x133F
COUNTER_SLOT, MESSAGE_SLOT = SLOT + 24, SLOT + 22
# Footer: list of string IDs per group, and the key each string stands for
GROUPS, GROUP = 0x42AC1C58, 148                             # an unused group: a single "Disable"
KEYS, KEY_ALL, KEY_MERGE = 0x42AD0110, 119, 106             # entries for "Disable" behind the one that is found
DISABLE, SELECT = 0x43A, 0xAFB                              # "Disable", "[right] Select"
OK, ZOOM_OUT, MENU, BACK = 0x2AE, 0x2B0, 0x27E, 0x306
NOTICE = 0x2E9                                              # "Could not download file.": "!", text and OK
COMPLETE, NO_ACCESS, NO_FILE = 0xA4F, 0xBAD, 0x22           # stock messages
SHORT = 0x150                                               # "Yes", one line in every language: the stock code takes the height from the title


def offset(va):
    return va - INIT_VA + INIT_OFF if va >= INIT_VA else va - BASE


def rect(words, x0, y0, x1, y1):
    words[6:10] = [x0 | y0 << 16, x1 | y1 << 16] * 2
    return words


class Pages:
    def __init__(self, stock, at, calls, strings):
        """calls: addresses of ui.c; strings: IDs of the added strings by name."""
        self.stock, self.at, self.data, self.calls, self.strings = stock, at, bytearray(), calls, strings

    def put(self, raw, align=8):
        self.data += bytes(-len(self.data) % align)
        where = self.at + len(self.data)
        self.data += raw
        return where

    def resources(self, layout, count):
        out = [list(struct.unpack_from('<17I', self.stock, layout - BASE + 68 * i)) for i in range(count)]
        require(not any(struct.unpack_from('<17I', self.stock, layout - BASE + 68 * count)), 'merge pages: stock layout')
        return out

    def page(self, state):
        """Stock record of a state: 10 words of 64 bits."""
        record, = struct.unpack_from('<Q', self.stock, STATES + 96 * state + 80)
        return list(struct.unpack_from('<10Q', self.stock, offset(record)))

    def layout(self, resources):
        return self.put(b''.join(struct.pack('<17I', *r) for r in resources) + bytes(68))

    def events(self, call, keys, ignored=(), menu=False):
        """menu: MENU opens the main menu, as in the stock pages."""
        raw = struct.pack('<4Q', MENU, 0, 0, MAIN_MENU) if menu else b''
        raw += b''.join(struct.pack('<4Q', e, *((self.calls[call], 0) if e in keys else SWALLOW), STAY)
                        for e in sorted((*keys, *ignored)))
        return self.put(raw + struct.pack('<4Q', END, 0, 0, STAY))

    def rows(self, rows, table):
        return self.put(b''.join(struct.pack('<11I', *r) for r in rows)), self.put(struct.pack('<Q', table) * len(rows))

    def list(self):
        header, title, back = self.resources(MENU_LAYOUT, 3)
        _, bar, _, buttons, _ = self.resources(DELETE_LAYOUT, 5)
        style = list(struct.unpack_from('<17I', self.stock, TITLE_STYLE - BASE + 68 * 5))
        require(header[1] == 6 and title[:2] == [2222, 1] and back[:2] == [0x3A5, 4] and back[14] == 6
                and buttons[:3] == [0x85, 0xB, 2] and bar[1] == 6, 'merge pages: stock list layout')
        title[0], title[14] = self.strings['label'], 0x1400
        rect(title, 82, 8, 525, 48)
        bar[14], buttons[0], buttons[14] = 0x1402, GROUP, 0x1403
        counter = rect(style.copy(), 529, 8, 645, 48)
        counter[0], counter[2:4], counter[10:15] = COUNTER_SLOT, [2, 2], [56, 56, 39, 39, NODE_COUNTER]
        message = rect(style.copy(), 82, 210, 702, 250)
        message[0], message[2:4], message[10:15] = MESSAGE_SLOT, [0, 0], [56, 56, 0, 0, NODE_MESSAGE]    # on black
        layout = self.layout([header, title, bar, buttons, counter, message, back])
        row = struct.unpack_from('<11I', self.stock, ROW_TEMPLATE - BASE)
        rows = [[SLOT + i, *row[1:4], row[4] | 0x41, row[5], ROW_ITEM + i, *row[7:]] for i in range(ROWS)]
        table = self.events('ui_list_event', (MENU, 0x283, 0x284, 0x285, 0x286, 0x28B, 0x29D, 0x29E, 0x29F, 0x2A0, OK,
                                              ZOOM_OUT, BACK))
        rows, tables = self.rows(rows, table)
        # the view for both orientations, as in the stock menu pages
        return struct.pack('<4QH8h14x2Q', MENU_FLAGS, layout, rows, tables, ROWS, *VIEW, *VIEW, *MENU_TOUCH)

    def dialog(self, state, title, rows, frame=None, shift=0, button=True, layout=None):
        """Record of a dialog with another title and rows and its second text line as NODE_TEXT; layout is the state whose
        layout it takes.  The progress has another frame (top, bottom), and all else is moved down by shift.
        Stock code makes a dialog higher for a longer title."""
        record = self.page(state)
        source = self.page(layout or state)[1]
        resources = []
        for i in range(40):
            words = list(struct.unpack_from('<17I', self.stock, source - BASE + 68 * i))
            if not any(words):
                break
            resources.append(words)
        out = []
        for r in resources:
            if r[1] in (0x27, 0x28) or r[1] == 0x23 and not button:     # the word after the number; the box behind the text
                continue
            for i in (6, 8):                                # for both orientations; 0: the same for both
                x0, y0, x1, y1 = struct.unpack('<4H', struct.pack('<2I', *r[i:i + 2]))
                if x1 and frame:
                    y0, y1 = frame if r[1] in (0x1E, 0x20) else (y0 + shift, y1 + shift)
                    r[i:i + 2] = struct.unpack('<2I', struct.pack('<4H', x0, y0, x1, y1))
            if r[1] == 0x1F:
                r[0] = title
                if title == SHORT:                          # unseen: in the background colour, behind the percentage
                    r[10:12] = r[12:14]
                    for i in (6, 8):
                        r[i], r[i + 1] = r[i] + (50 << 16), r[i + 1] + (50 << 16)
            if r[1] == 0x25:
                box = resources[0]
                r[12:15] = [box[12], box[13], NODE_TEXT]
            if r[1] == 0x2A:
                r[14] = NODE_BAR
            out.append(r)
        require(sum(r[1] == 0x1F for r in out) == 1 and sum(r[14] == NODE_TEXT for r in out) == (layout is None)
                and sum(r[1] == 0x23 for r in out) == button, 'merge pages: dialog')
        record[1] = self.layout(out)
        record[2], record[3] = rows
        return struct.pack('<10Q', *record)

    def dialogs(self):
        """Records in the order of the enumeration D_... in ui.c.  Each has the keys of a stock dialog of its kind."""
        s = self.strings
        up_down = 0x283, 0x284, 0x29D, 0x29E
        page = self.page(0x28D)
        answers = [list(struct.unpack_from('<11I', self.stock, page[2] - BASE + 44 * i)) for i in range(2)]
        require([r[0] for r in answers] == [0x150, 0x151] and page[4] == 2, 'merge pages: stock question')
        for i, r in enumerate(answers):
            r[6] = QUESTION_ITEM + i
        # "Copy?": OK, right and centre choose, left goes back, MENU opens the main menu
        answers = self.rows(answers, self.events('ui_dialog_event', (*up_down, 0x285, 0x286, 0x28B, 0x2A0, OK, BACK),
                                                 (0x29F,), menu=True))
        row = list(struct.unpack_from('<11I', self.stock, self.page(0x289)[2] - BASE))
        require(row[0] == 0 and row[4] == 0x400, 'merge pages: stock message')
        row[6] = MESSAGE_ITEM
        # "This option is not available ...": OK and left close it, MENU opens the main menu
        reason = self.rows([row], self.events('ui_dialog_event', (0x285, 0x2A0, OK, BACK),
                                              (*up_down, 0x286, 0x28B, 0x29F), menu=True))
        # "Copy complete.", "Copy failed.": OK, right and centre close them, MENU does nothing
        result = self.rows([row], self.events('ui_dialog_event', (0x286, 0x28B, OK, BACK),
                                              (MENU, *up_down, 0x285, 0x29F, 0x2A0)))
        reasons = s['format'], s['incomplete'], NO_ACCESS
        return ([self.dialog(0x28D, s['question'], answers, button=False), self.dialog(0x289, COMPLETE, result)]
                + [self.dialog(0x290, t, reason, layout=NOTICE) for t in reasons]
                + [self.dialog(0x290, t, result) for t in (*reasons, NO_FILE, s['failed'])])

    def progress(self):
        row = list(struct.unpack_from('<11I', self.stock, self.page(0x288)[2] - BASE))
        require(row[0] == 0 and row[4] == 0x400, 'merge pages: stock progress')
        row[6] = PROGRESS_ITEM
        rows = self.rows([row], self.events(None, (), (MENU, 0x283, 0x284, 0x285, 0x286, 0x28B, 0x29D, 0x29E,
                                                                       0x29F, 0x2A0, OK, BACK)))
        # stock code makes this one 54 pixels higher, half of it above and half below
        return self.dialog(0x288, SHORT, rows, (214, 266), 23, button=False)

    def footer(self):
        """Edits of the two stock tables: (offset, bytes, purpose)."""
        group = GROUPS - BASE + 8 * GROUP
        old, = struct.unpack_from('<Q', self.stock, group)
        require(struct.unpack_from('<2I', self.stock, offset(old)) == (DISABLE, 0xFFFF), 'merge pages: unused footer group')
        keys = list(struct.iter_unpack('<2I', self.stock[KEYS - BASE:KEYS - BASE + 8 * 164]))
        require(all(keys[i][0] == DISABLE and any(k[0] == DISABLE for k in keys[:i]) for i in (KEY_ALL, KEY_MERGE))
                and (SELECT, 0x286) in keys, 'merge pages: footer keys')
        labels = self.put(struct.pack('<4I', self.strings['all'], SELECT, self.strings['merge'], 0xFFFF))
        return [(group, struct.pack('<Q', labels), 'footer of the group list: select all, select, merge'),
                (KEYS - BASE + 8 * KEY_ALL, struct.pack('<2I', self.strings['all'], ZOOM_OUT), 'key of "select all"'),
                (KEYS - BASE + 8 * KEY_MERGE, struct.pack('<2I', self.strings['merge'], OK), 'key of "merge"')]
