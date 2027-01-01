"""Focus shift shooting: live view and focus peaking from the first shot to the last, for Nikon Z8 C3.11.

Stock C3.11 switches the monitor and the viewfinder off when focus shift shooting starts and keeps them off to the end,
although live view itself goes on.  Four places do it, and each gets a question first: is this a focus shift series that
is not combined with pixel shift (0400056Ah is not 0)?  If not, the stock code runs unchanged.

404A2800h: "focus shift, and less than 2 s to the next shot" - asked before the picture is switched on.  Becomes no, so the
           shooting screen starts with the picture, as without a series.
40409CACh: switches the screens off when 2 s or less are left.  Goes on behind that, as when they are already off.
40FC052Ch: the capture service tells the shooting screen its state (+0 state, 1 = started, 2 = waiting, 3 = shooting;
           +Ch action; +10h the picture is on).  While a series runs, the picture is on, and the action "put live view to
           sleep" (2; 4 = blank at once) becomes 0 (nothing).
40409480h: the shooting screen handles that message.  When the picture is already there, nothing has to be drawn again.
           Actions 1 and 3 (start live view) first get the mark that a stock button sets, so the picture follows.

The plane of focus moves with each shot, and focus peaking can show it.  Stock shows peaking in manual focus only, or while
the focus ring is turned in autofocus; focus shift needs autofocus.
40F09CF8h: that question.  Bit 200h of the camera state 40000100h is set while a series runs, so peaking is also allowed
           then, and setting or clearing the bit makes the camera ask again.  Custom Setting a13 still decides whether
           peaking is shown, its level and its color, and the other stock conditions stay.

The i menu tile Focus peaking takes its value from the state "peaking is showing now" (2300h).  In autofocus that is off, so
the tile says OFF although a13 is on.
404DC3D4h: that value, used by this tile only (photo 2Eh and 7Dh, movie CDh).  Becomes the setting a13 itself (07001A80h).

The time of the shots is not touched.  Interval timer and time-lapse photography are not changed.
"""
import struct

from patches.z8opengate.a64x import Block
from patches.z8prores.package import require

BASE = 0x40160000
AT, END = 0x40B74000, 0x40B74200                # zeros after the NEF processing HEIF code
GET, NOT_COMBINED = 0x403EC398, 0x0400056A      # setting; 0 = combined with pixel shift
RUNNING = 0x403971AC

SOON, LEFT = 0x404A2800, 0x403973FC             # the question; ms to the next shot
OFF, OFF_NEXT, OFF_BEHIND = 0x40409CAC, 0x40409CB4, 0x40409CF0
MESSAGE, COMBINED_COPY = 0x40FC052C, 0xA03BC8180        # and w11,w11,w12; the setting as the series started
SITE, HANDLER = 0x40409480, 0x40409E10          # bl HANDLER (action, picture on)
STATE, ACTION, SHOWN = 0x0, 0xC, 0x10
ASK, SCREEN, ASKED = 0x40410798, 0xA7, 0xA032D0660
WAS_SHOWN, BLANKED, MODE = 0xA032CFB7C, 0xA032F68A4, 0xA0282C174
PEAKING, SERIES_BIT = 0x40F09CF8, 9              # ldrb w8,[sp,#10h]: the focus ring is in use; w1 = state 40000100h
NOT_COMBINED_TABLE = 0xA03B985B0                # 0400056Ah in the table of this rule
TILE, PEAKING_SETTING = 0x404DC3D4, 0x07001A80  # mov w0,#2300h before a jump to GET; setting a13
PICTURE, PICTURE_PLAIN = 9, 4                   # live view display modes of the stock picture
SLEEP, BLANK = 2, 4


def setting(b):
    b.mov_w(0, NOT_COMBINED & 0xFFFF)
    b.movk_w16(0, NOT_COMBINED >> 16)
    b.bl(GET)


def code():
    b = Block(AT)
    at = {}
    # 404A2800h: 1 = less than 2 s to the next shot
    at[SOON] = b.here
    b.stp_pre(29, 30, -16)
    b.bl(RUNNING)
    b.tbz_w(0, 0, 'no')
    setting(b)
    b.cbnz_w(0, 'no')
    b.bl(LEFT)
    b.cmp_wi(0, 2001)
    b.cset_w(0, 'lo')
    b.b('answer')
    b.label('no')
    b.mov_w(0, 0)
    b.label('answer')
    b.ldp_post(29, 30, 16)
    b.ret()
    # 40409CACh: its first instruction keeps the return address on the stack
    at[OFF] = b.here
    b.raw(0xF81F0FFE)                           # str x30,[sp,#-16]!
    b.bl(RUNNING)
    b.tbz_w(0, 0, 'off')
    setting(b)
    b.cbz_w(0, 'off')
    b.b(OFF_BEHIND)
    b.label('off')
    b.mov_w(0, 1)
    b.b(OFF_NEXT)
    # 40FC052Ch: w2 state, w11 picture on, [sp,#14h] action; the flags are still needed afterwards
    at[MESSAGE] = b.here
    b.raw(0x0A0C016B)                           # and w11,w11,w12
    b.cbz_w(2, 'send')
    b.mov_x64(13, COMBINED_COPY)
    b.ldr_w(13, 13)
    b.cbz_w(13, 'send')
    b.mov_w(11, 1)
    b.ldr_w(13, 31, 0x14)
    b.sub_wi(14, 13, SLEEP)
    b.cbz_w(14, 'nothing')
    b.sub_wi(14, 13, BLANK)
    b.cbnz_w(14, 'send')
    b.label('nothing')
    b.str_w(31, 31, 0x14)
    b.label('send')
    b.b(MESSAGE + 4)
    # 40409480h: x19 = message
    at[SITE] = b.here
    b.stp_pre(29, 30, -16)
    setting(b)
    b.cbz_w(0, 'stock')
    b.ldrb_w(8, 19, SHOWN)
    b.cbz_w(8, 'stock')
    b.ldr_w(8, 19, ACTION)
    b.cbz_w(8, 'there')
    b.mov_w(0, 1)
    b.mov_w(1, SCREEN)
    b.bl(ASK)
    b.b('stock')
    b.label('there')
    b.mov_x64(8, WAS_SHOWN)
    b.ldrb_w(8, 8)
    b.cbz_w(8, 'stock')
    b.mov_x64(8, BLANKED)
    b.ldrb_w(8, 8)
    b.cbnz_w(8, 'stock')
    b.mov_x64(8, ASKED)
    b.ldrb_w(8, 8)
    b.cbnz_w(8, 'stock')
    b.mov_x64(8, MODE)
    b.ldr_w(8, 8)
    b.cmp_wi(8, PICTURE)
    b.b_cond('eq', 'done')
    b.cmp_wi(8, PICTURE_PLAIN)
    b.b_cond('eq', 'done')
    b.label('stock')
    b.ldr_w(0, 19, ACTION)
    b.ldrb_w(1, 19, SHOWN)
    b.bl(HANDLER)
    b.label('done')
    b.ldp_post(29, 30, 16)
    b.ret()
    # 40F09CF8h: autofocus; w8 = 1 allows peaking, x9 is free
    at[PEAKING] = b.here
    b.raw(0x394043E8)                           # ldrb w8,[sp,#10h]
    b.tbz_w(1, SERIES_BIT, 'rule')
    b.mov_x64(9, NOT_COMBINED_TABLE)
    b.ldr_w(9, 9)
    b.cbz_w(9, 'rule')
    b.mov_w(8, 1)
    b.label('rule')
    b.b(PEAKING + 4)
    # 404DC3D4h: the value of the i menu tile
    at[TILE] = b.here
    b.mov_w(0, PEAKING_SETTING & 0xFFFF)
    b.movk_w16(0, PEAKING_SETTING >> 16)
    b.b(GET)
    raw = b.bytes()
    require(AT + len(raw) <= END, 'Focus shift code exceeds its area')
    return raw, at


def edits(eg):
    raw, at = code()
    offset = AT - BASE
    # address, stock instruction, opcode of the new one, purpose
    sites = ((SOON, 0xF81F0FFE, 0x14000000, 'the picture stays when a shot is near'),
             (OFF, 0xF81F0FFE, 0x14000000, 'the screens stay on before a shot'),
             (MESSAGE, 0x0A0C016B, 0x14000000, 'state message with the picture on'),
             (SITE, 0x94000000 | ((HANDLER - SITE) // 4 & 0x3FFFFFF), 0x94000000, 'message of the shooting screen'),
             (PEAKING, 0x394043E8, 0x14000000, 'focus peaking during the series'),
             (TILE, 0x52846000, 0x14000000, 'i menu tile Focus peaking shows a13'))
    require(eg[SITE - BASE - 8:SITE - BASE] == bytes.fromhex('600e40b961424039'), 'Focus shift message: stock arguments')
    require(eg[OFF + 4 - BASE:OFF + 8 - BASE] == bytes.fromhex('e0030032'), 'Focus shift screens off: stock code')
    require(eg[PEAKING + 4 - BASE:PEAKING + 8 - BASE] == bytes.fromhex('68000037'), 'Focus peaking rule: stock code')
    require(eg[TILE + 4 - BASE:TILE + 8 - BASE] == struct.pack('<I', 0x14000000 | ((GET - TILE - 4) // 4 & 0x3FFFFFF)),
            'Focus peaking tile: stock code')
    require(not any(eg[offset:offset + END - AT]), 'Focus shift code area is not empty')
    out = [dict(offset=offset, new=raw, old=bytes(len(raw)), purpose='focus shift shooting: live view during the series')]
    for site, old, op, purpose in sites:
        old = struct.pack('<I', old)
        require(eg[site - BASE:site - BASE + 4] == old, f'Focus shift: stock code at {site:X}h')
        out.append(dict(offset=site - BASE, new=struct.pack('<I', op | ((at[site] - site) // 4 & 0x3FFFFFF)), old=old,
                        purpose='focus shift shooting: ' + purpose))
    return out
