"""All menu languages for the screens of Pixel shift merge (texts.py).

menu() and dialogs() are strings of the shared provider, for the menu row, the footer and the dialogs.  table() is the
data of the short texts that ui/ui.c puts together with numbers and file names, in UTF-16.
"""
import struct

from patches.z8patch.translations import LANGUAGES, slot
from patches.z8prores.package import require
from . import texts

SELECT_ALL, OK = '\uedd0\uedd1', '\uefff'       # key symbols in front of the footer labels, as in the stock labels
ARABIC, RIGHT_TO_LEFT = 34, '\u200f'            # the stock Arabic footer labels start with this mark
LINE = 24                                       # UTF-16 units of a dynamic text slot


def check(stock, tables_at, blobs_at, base):
    """Each text has only characters for which the menu font of its language has a glyph: those of the stock strings."""
    require(set(texts.MENU) == set(texts.SCREENS) == set(texts.LABELS) == {slot(k) for k in range(LANGUAGES)},
            'merge texts: languages')
    for k in texts.MENU:
        name, help_text = texts.MENU[k]
        screens, labels = texts.SCREENS[k], texts.LABELS[k]
        require(len(screens) == len(texts.SCREEN_NAMES) and len(labels) == len(texts.LABEL_NAMES), 'merge texts: count')
        table, blob = (struct.unpack_from('<Q', stock, d + 8 * k)[0] - base for d in (tables_at, blobs_at))
        first, last = (struct.unpack_from('<i', stock, table + 4 * i)[0] for i in (0, 3136))
        known = set(stock[blob + first:blob + last].decode('utf-16le', 'replace')) | {' ', '\n'}
        require(set(''.join((name, help_text, *screens, *labels))) <= known,
                f'merge texts: characters without a stock string, language {k}')
        label = dict(zip(texts.LABEL_NAMES, labels))
        longest = ['31/32' + label['shots'] + label[n] for n in ('duplicate', 'missing', 'merged', 'new')]
        for t in (*labels, *longest):
            require(t and len(t) <= LINE and all(ord(c) < 0x10000 for c in t), f'merge text too long, language {k}: {t}')


def menu():
    """Menu item, its help, footer buttons and question in the 36 language slots (string IDs 3142..3146)."""
    out = []
    for k in range(LANGUAGES):
        mark = RIGHT_TO_LEFT if k == ARABIC else ''
        every, merge, question = texts.SCREENS[slot(k)][:3]
        out.append([*texts.MENU[slot(k)], mark + SELECT_ALL + every, mark + OK + merge, question])
    return out


def dialogs():
    """The reasons why a group was not merged (string tail)."""
    return [list(texts.SCREENS[slot(k)][3:]) for k in range(LANGUAGES)]


def table(at):
    """ui_data.row and ui_data.texts of ui/ui.c for address at, and the texts."""
    languages = sorted(texts.LABELS)
    rows = bytes(languages.index(slot(k)) for k in range(LANGUAGES)) + bytes(40 - LANGUAGES)
    text_at = at + len(rows) + 8 * len(texts.LABEL_NAMES) * len(languages)
    pointers, blob, place = [], bytearray(), {}
    for k in languages:
        for t in texts.LABELS[k]:
            if t not in place:
                place[t] = text_at + len(blob)
                blob += t.encode('utf-16le') + b'\0\0'
            pointers.append(place[t])
    return rows + struct.pack(f'<{len(pointers)}Q', *pointers) + bytes(blob)
