# Check decomp (Rev 0) relocations against Rev 1 module bytes, assuming each
# module only moved by its base-address shift. Reports per-module pass rates
# and the first failing offsets.
import re, struct, sys, yaml, collections
ST='st/config/usa/arm9'; EX='extract/usa1'
ov1=yaml.safe_load(open(f'{EX}/arm9_overlays/overlays.yaml'))['overlays']
def base0(path):
    s=open(path).read().split('\n\n')[0]
    return min(int(m.group(1),16) for m in re.finditer(r'start:0x([0-9a-f]+)',s))
mods={}
mods['main']=(0x02000000,0x02000000,open(f'{EX}/arm9/arm9.bin','rb').read())
mods['itcm']=(0x01ff8000,0x01ff8000,open(f'{EX}/arm9/itcm.bin','rb').read())
mods['dtcm']=(0x027e0000,0x027e0000,open(f'{EX}/arm9/dtcm.bin','rb').read())
for o in ov1:
    n=o['id']; mods[f'ov{n}']=(base0(f'{ST}/overlays/ov{n:03d}/delinks.txt'),o['base_address'],open(f"{EX}/arm9_overlays/ov{n:03d}.bin",'rb').read())
def relfile(m):
    if m=='main': return f'{ST}/relocs.txt'
    if m in('itcm','dtcm'): return f'{ST}/{m}/relocs.txt'
    return f'{ST}/overlays/ov{int(m[2:]):03d}/relocs.txt'
def tdelta(spec):
    if spec in ('main','itcm','dtcm'): return [0]
    m=re.match(r'overlays?\(([\d,]+)\)',spec)
    if m: return [mods[f'ov{int(x)}'][1]-mods[f'ov{int(x)}'][0] for x in m.group(1).split(',')]
    return None
def bl_target(word,addr,kind):
    if kind in('arm_call','arm_branch','arm_call_thumb'):
        off=word&0xffffff
        if off&0x800000: off-=1<<24
        t=addr+8+off*4
        if kind=='arm_call_thumb': t+=((word>>24)&1)*2  # BLX H bit
        return t
    return None
def thumb_target(lo,hi,addr):
    off=((lo&0x7ff)<<12)|((hi&0x7ff)<<1)
    if off&0x400000: off-=1<<23
    return addr+4+off
res={}
for m,(b0,b1,data) in mods.items():
    d=b1-b0; ok=bad=0; fails=[]
    for line in open(relfile(m)):
        f=re.search(r'from:0x([0-9a-f]+) kind:(\S+) to:0x([0-9a-f]+) module:(\S+)',line)
        if not f: continue
        fr=int(f.group(1),16); kind=f.group(2); to=int(f.group(3),16); spec=f.group(4)
        if spec=='overlay': spec=f'overlay({m[2:]})' if m.startswith('ov') else 'main'
        tds=tdelta(spec)
        if tds is None: continue
        a1=fr+d; o=a1-b1
        if o<0 or o+4>len(data): bad+=1; fails.append(fr-b0); continue
        w=struct.unpack_from('<I',data,o)[0]
        if kind=='load': cand=[w]; exp=[to+x for x in tds]; good=any(w==e or (w&~1)==(e&~1) for e in exp)
        elif kind in('thumb_call','thumb_call_arm'):
            lo,hi=struct.unpack_from('<HH',data,o); t=thumb_target(lo,hi,a1)
            good=any((t&~3 if kind=='thumb_call_arm' else t)==((to+x)&~3 if kind=='thumb_call_arm' else (to+x)&~1) for x in tds)
        else:
            t=bl_target(w,a1,kind); good=any((t&~1)==((to+x)&~1) for x in tds)
        if good: ok+=1
        else: bad+=1; fails.append(fr-b0)
    res[m]=(ok,bad,fails[:3],len(data),d)
same=[m for m,r in res.items() if r[1]==0]
print('modules fully consistent:',len(same),'of',len(res))
for m,r in res.items():
    if r[1]: print(m,'ok',r[0],'bad',r[1],'first fail offs',[hex(x) for x in r[2]],'shift',hex(r[4]))
