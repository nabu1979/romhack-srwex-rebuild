# SPDX-License-Identifier: MIT
"""Cold-start private state initialization; not a game-root cancellation hook."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'analysis/music-cache'))
from assembler import Assembler, need
from layout import CODE, DATA, validate

def emit(map_index=False,diagnostics=False):
    validate()
    a=Assembler(CODE['init_lifecycle'][0])
    a.label('init');a.add('sp','sp',-24);a.sw('ra',20,'sp')
    for name in ('battle_receipt','display_receipt','display_state','capture_state')+(('index_state','index_pairs') if map_index else ())+(('diagnostic_state','diagnostic_metadata') if diagnostics else ()):
        lo,hi=DATA[name];need(lo%4==hi%4==0,'Aligned private initialization')
        a.li('t0',lo);a.li('t1',hi);a.label(name)
        a.sw('zero',0,'t0');a.add('t0','t0',4);a.b(5,'t0','t1',name);a.nop()
    a.j(CODE['music_init'][0],True);a.nop()
    a.lw('ra',20,'sp');a.nop();a.add('sp','sp',24);a.jr('ra');a.nop()
    blob=a.finish();need(len(blob)<=CODE['init_lifecycle'][1]-CODE['init_lifecycle'][0],'Init slot')
    return blob,a.rows,a.labels
