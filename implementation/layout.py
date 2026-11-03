# SPDX-License-Identifier: MIT
"""Reserved EX resident layout; reservations are not installation approval."""
CODE = {
    'battle_commit': (0x80200000, 0x80200800),
    'battle_input': (0x80200800, 0x80201000),
    'battle_control': (0x80201000, 0x80202000),
    'result_display': (0x80202000, 0x80205000),
    'metadata_capture': (0x80205000, 0x80206000),
    'prologue': (0x80206000, 0x80207000),
    'init_lifecycle': (0x80207000, 0x80208000),
    'music_pool': (0x80208000, 0x8020C000),
    'music_bridge': (0x8020C000, 0x8020D000),
    'music_observer': (0x8020D000, 0x8020D100),
    'music_init': (0x8020D100, 0x8020D200),
    'diagnostics': (0x8020D200, 0x8020E000),
    'map_index': (0x8020E000, 0x80210000),
}
DATA = {
    'music_metadata': (0x80210000, 0x80210C20),
    'music_state': (0x80214000, 0x80214050),
    'music_generations': (0x80214100, 0x80214120),
    'battle_receipt': (0x80216000, 0x80216060),
    'display_receipt': (0x80216100, 0x80216200),
    'display_state': (0x80217000, 0x80218500),
    'capture_state': (0x80219000, 0x80219100),
    'capture_payload': (0x80219100, 0x80219500),
    'index_state': (0x8021E000, 0x8021E100),
    'index_pairs': (0x8021E100, 0x8021E118),
    'diagnostic_state': (0x8021F000, 0x8021F100),
    'diagnostic_metadata': (0x80220000, 0x80250000),
    'capture_script': (0x80250000, 0x80260000),
    'display_packet_backup': (0x80260000, 0x80261400),
    'music_raw_payload': (0x80300000, 0x80800000),
}
def validate():
    regions = sorted((lo, hi, name) for name, (lo, hi) in (CODE | DATA).items())
    for i, (lo, hi, name) in enumerate(regions):
        if not 0x80200000 <= lo < hi <= 0x80800000:
            raise ValueError('Invalid region: ' + name)
        if i and regions[i-1][1] > lo:
            raise ValueError('Overlapping regions: ' + name)
    return True

def fit(name, blob):
    lo, hi = CODE[name]
    if len(blob) > hi-lo:
        raise ValueError('Code reservation overflow: ' + name)
    return lo
validate()
