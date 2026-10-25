# SPDX-License-Identifier: MIT
"""Synthetic-only writer tests. Planner identity constants are fixture-mocked;
production CLI has no identity override. Never open actual EX input media.
"""
import json,tempfile
from pathlib import Path
from unittest.mock import patch
import apply_media as a
import plan_media as p
import sector_math as s

def sector(lba,byte):
    raw=bytearray(p.RAW);raw[:12]=s.SYNC;raw[12:15]=s.address(lba);raw[15]=2
    raw[16:24]=bytes((0,0,8,0))*2;raw[24:2072]=bytes((byte,))*2048
    return s.regenerated(raw)

def rejects(fn):
    try:fn()
    except (ValueError,FileExistsError,OSError):return
    raise AssertionError('Unsafe/mismatched request accepted')

def run():
    with tempfile.TemporaryDirectory()as td:
        r=Path(td);t1=r/'track1.bin';t2=r/'track2.bin';cue=r/'input.cue';core=r/'core';core.mkdir()
        old=[sector(i,i)for i in range(4)]
        # Deliberate original final parity exception, to verify unchanged copy.
        last=bytearray(old[-1]);last[-1]^=1;old[-1]=bytes(last)
        t1.write_bytes(b''.join(old));t2.write_bytes(b'fixture audio only'*100)
        cue.write_text('FILE "track1.bin" BINARY\n TRACK 01 MODE2/2352\n INDEX 01 00:00:00\nFILE "track2.bin" BINARY\n TRACK 02 AUDIO\n INDEX 01 00:00:00\n')
        for name in ['BUILD.json','CORE.bin','WRAP.EXE']:(core/name).write_bytes(('fixture '+name).encode())
        new=sector(1,99);pairs={1:(old[1],new)}
        report={'changed_sectors':[{'lba':1,'before_sha256':p.sha(old[1]),'after_sha256':p.sha(new)}],
                'track1_sectors':4,'preserved_last_data_sector_sha256':p.sha(old[-1])}
        plan=r/'plan.json';plan.write_text(json.dumps(report));planhash=p.sha(plan.read_bytes());buildhash=p.sha((core/'BUILD.json').read_bytes())
        src=[t1,t2,cue];hashes=[p.sha(x.read_bytes())for x in src]
        def call(out,ph=planhash):return a.apply(t1,t2,cue,core,plan,ph,buildhash,out)
        with patch.object(p,'TRACK1_SHA',hashes[0]),patch.object(p,'TRACK2_SHA',hashes[1]),patch.object(p,'CUE_SHA',hashes[2]),patch.object(p,'_prepare_media',return_value=(report,pairs)):
            result=call(r/'valid')
            assert result['verification']['changed_sector_count']==1
            assert result['verification']['inverse_restoration_sha256']==hashes[0]
            assert (r/'valid/track1.bin').read_bytes()==old[0]+new+old[2]+old[3]
            assert (r/'valid/track2.bin').read_bytes()==t2.read_bytes()
            assert (r/'valid/input.cue').read_bytes()==cue.read_bytes()
            assert [p.sha(x.read_bytes())for x in src]==hashes
            rejects(lambda:call(r/'valid'))
            rejects(lambda:call(r/'bad-plan','0'*64));assert not (r/'bad-plan').exists()
            link=r/'link';link.symlink_to(r/'valid',target_is_directory=True)
            rejects(lambda:call(link))
            original=t1.read_bytes();t1.write_bytes(original+b'bad')
            rejects(lambda:call(r/'changed-source'))
            t1.write_bytes(original)
            alias=r/'alias.bin';alias.symlink_to(t1)
            rejects(lambda:a.apply(alias,t2,cue,core,plan,planhash,buildhash,r/'alias-output'))
        # Every sector pair must match the reviewed hashes; no hidden changes.
        rejects(lambda:a.verify_sector_pairs(report,{1:(old[1],sector(1,98))}))
        rejects(lambda:a.verify_sector_pairs(report,{1:(old[1],new),2:(old[2],sector(2,8))}))
        # Detect a changed output during independent reread.
        bad=r/'valid/track1.bin';x=bytearray(bad.read_bytes());x[2*p.RAW+30]^=1;bad.write_bytes(x)
        with p.regular(t1)as f:
            rejects(lambda:a.verify_track(f,bad,pairs,4,hashes[0],result['verification']['output_sha256'],report['preserved_last_data_sector_sha256']))
        # Parent symlink cannot be used for output creation.
        rejects(lambda:a.fresh_directory(link/'nested'))
        return {'status':'PASS','synthetic_end_to_end':True,'negative_cases':9,
                'whole_output_and_inverse_verified':True,'audio_cue_and_last_parity_exception_preserved':True,
                'actual_game_media_read':False,'production_planner_identity_mocked_only_in_test':True}
if __name__=='__main__':print(json.dumps(run(),indent=2))
