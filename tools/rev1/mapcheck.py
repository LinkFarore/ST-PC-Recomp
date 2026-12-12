# Verify the Rev0->Rev1 function map: every Rev 0 call relocation inside an
# exactly-matched function must decode, in the Rev 1 bytes, to the mapped target.
import re,struct,json,yaml,bisect,collections
mp={(k.split(':')[0],int(k.split(':')[1],16)):v for k,v in json.load(open('stport/symmap.json')).items()}
EX='extract/usa1'; ST='st/config/usa/arm9'
ov1=yaml.safe_load(open(f'{EX}/arm9_overlays/overlays.yaml'))['overlays']
img={'main':(0x02000000,open(f'{EX}/arm9/arm9.bin','rb').read()),'itcm':(0x01ff8000,open(f'{EX}/arm9/itcm.bin','rb').read())}
for o in ov1: img[f'ov{o["id"]:03d}']=(o['base_address'],open(f'{EX}/arm9_overlays/ov{o["id"]:03d}.bin','rb').read())
# function lookup per module (overlays overlap in address space)
bymod=collections.defaultdict(list)
for (mm,a),v in mp.items(): bymod[mm].append(a)
for k in bymod: bymod[k].sort()
def find(mod,addr):
    L=bymod[mod]; i=bisect.bisect_right(L,addr)-1
    if i<0: return None
    a=L[i]; v=mp[(mod,a)]
    return (a,v) if addr<a+v[2] else None
def tmods(spec,cur):
    if spec=='main': return ['main']
    if spec=='itcm': return ['itcm']
    if spec=='overlay': return [cur]
    m=re.match(r'overlays?\(([\d,]+)\)',spec)
    return [f'ov{int(x):03d}' for x in m.group(1).split(',')] if m else []
def rel(m): return f'{ST}/relocs.txt' if m=='main' else (f'{ST}/itcm/relocs.txt' if m=='itcm' else f'{ST}/overlays/{m}/relocs.txt')
ok=bad=skip=0; badf=collections.Counter()
for m in img:
    b1,data=img[m]
    for line in open(rel(m)):
        f=re.search(r'from:0x([0-9a-f]+) kind:(\S+) to:0x([0-9a-f]+) module:(\S+)',line)
        if not f or f.group(2)=='load' or f.group(2).startswith('link'): continue
        fr=int(f.group(1),16); kind=f.group(2); to=int(f.group(3),16)
        src=find(m,fr)
        if not src or src[1][4]!='exact': skip+=1; continue
        a1=src[1][0]+(fr-src[0]); o=a1-b1
        exp=set()
        for tm in tmods(f.group(4),m):
            t=find(tm,to&~1)
            if t: exp.add(t[1][0]+((to&~1)-t[0]))
        if not exp: skip+=1; continue
        if kind.startswith('thumb'):
            lo,hi=struct.unpack_from('<HH',data,o); off=((lo&0x7ff)<<12)|((hi&0x7ff)<<1)
            if off&0x400000: off-=1<<23
            t=a1+4+off
            if kind=='thumb_call_arm': t&=~3; exp={e&~3 for e in exp}
        else:
            w=struct.unpack_from('<I',data,o)[0]; off=w&0xffffff
            if off&0x800000: off-=1<<24
            t=a1+8+off*4+(((w>>24)&1)*2 if kind=='arm_call_thumb' else 0)
        if t in exp: ok+=1
        else: bad+=1; badf[(m,src[1][1])]+=1
print('calls ok',ok,'bad',bad,'skipped',skip)
for k,v in badf.most_common(15): print(k,v)
