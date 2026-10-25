#!/usr/bin/env python3
"""Read-only ZIP verification across ordered split parts without joining copies.
Only names, sizes, CRC and hashes are output; member content is not extracted.
"""
import argparse, bisect, hashlib, io, json, os, stat, zipfile
from pathlib import Path

class Parts(io.RawIOBase):
    def __init__(self, paths):
        self.files=[]; self.ends=[]; self.position=0; self.before=[]
        for path in paths:
            p=Path(path).absolute()
            if p.resolve()!=p: raise ValueError('Symlink input refused')
            f=open(p,'rb')
            s=os.fstat(f.fileno())
            if not stat.S_ISREG(s.st_mode): raise ValueError('Regular input required')
            self.files.append(f); self.before.append((s.st_size,s.st_mtime_ns,s.st_ctime_ns))
            self.ends.append((self.ends[-1] if self.ends else 0)+s.st_size)
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.position
    def seek(self, offset, whence=0):
        pos=offset+(self.position if whence==1 else self.ends[-1] if whence==2 else 0)
        if pos<0: raise ValueError('Negative seek')
        self.position=pos; return pos
    def read(self, n=-1):
        n=max(0,self.ends[-1]-self.position) if n<0 else min(n,max(0,self.ends[-1]-self.position))
        out=[]
        while n:
            idx=bisect.bisect_right(self.ends,self.position)
            start=0 if idx==0 else self.ends[idx-1]
            f=self.files[idx]; f.seek(self.position-start)
            data=f.read(min(n,self.ends[idx]-self.position))
            if not data: raise EOFError('Input shortened')
            out.append(data); self.position+=len(data); n-=len(data)
        return b''.join(out)
    def unchanged(self):
        return all((s.st_size,s.st_mtime_ns,s.st_ctime_ns)==before for f,before in zip(self.files,self.before) for s in [os.fstat(f.fileno())])
    def close(self):
        for f in self.files: f.close()
        super().close()

def inspect(paths):
    with Parts(paths) as stream:
        parts=[]; joined=hashlib.sha256()
        for path,f in zip(paths,stream.files):
            h=hashlib.sha256(); f.seek(0)
            for block in iter(lambda:f.read(1048576),b''): h.update(block); joined.update(block)
            parts.append({'name':Path(path).name,'size':os.fstat(f.fileno()).st_size,'sha256':h.hexdigest()})
        members=[]
        with zipfile.ZipFile(stream) as archive:
            for info in archive.infolist():
                if info.flag_bits&1: raise ValueError('Encrypted archive unsupported')
                if info.file_size>2**31: raise ValueError('Unexpected member size')
                h=hashlib.sha256(); total=0
                with archive.open(info) as f:
                    for block in iter(lambda:f.read(1048576),b''): h.update(block); total+=len(block)
                if total!=info.file_size: raise ValueError('Member size mismatch')
                members.append({'name':info.filename,'size':total,'compressed_size':info.compress_size,'crc32':f'{info.CRC:08x}','sha256':h.hexdigest()})
        if not stream.unchanged(): raise ValueError('Inputs changed during read')
        return {'schema':'split-zip-read-only-v1','parts':parts,'joined_sha256':joined.hexdigest(),'members':members,'zip_crc_verified':True,'inputs_unchanged':True,'extracted':False}
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('parts',nargs='+'); a=parser.parse_args()
    print(json.dumps(inspect(a.parts),ensure_ascii=False,indent=2))
