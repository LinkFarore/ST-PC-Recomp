"""montage.py out.png frame1.png frame2.png ... (side by side, same size)"""
import sys, zlib, struct
def readpng(p):
    d=open(p,'rb').read(); i=8; idat=b''; w=h=0
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]; t=d[i+4:i+8]; c=d[i+8:i+8+ln]
        if t==b'IHDR': w,h=struct.unpack('>II',c[:8])
        if t==b'IDAT': idat+=c
        i+=12+ln
    raw=zlib.decompress(idat); return w,h,[raw[y*(w*3+1)+1:(y+1)*(w*3+1)] for y in range(h)]
imgs=[readpng(p) for p in sys.argv[2:]]
w,h=imgs[0][0],imgs[0][1]; n=len(imgs); W=w*n+4*(n-1)
raw=b''.join(b'\x00'+b''.join(r[2][y]+(b'\x40\x40\x40'*4 if k<n-1 else b'') for k,r in enumerate(imgs)) for y in range(h))
ch=lambda t,dd: struct.pack('>I',len(dd))+t+dd+struct.pack('>I',zlib.crc32(t+dd)&0xffffffff)
open(sys.argv[1],'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
