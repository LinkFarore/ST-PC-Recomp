# Map the decomp's USA Rev 0 functions onto USA Rev 1 (the later cartridge revision).
# Rev 0 metadata: zeldaret/st config/usa. Rev 1 function list: `dsd init` on the
# Rev 1 ROM. Per module, function sequences are aligned by (size, mode); the
# result is checked with every Rev 0 call relocation re-targeted through the map.
import re, sys, difflib, collections, json
A='st/config/usa/arm9'; B='cfg_usa1/arm9'
def mods():
    yield 'main', 'symbols.txt'
    yield 'itcm', 'itcm/symbols.txt'
    for i in range(114): yield f'ov{i:03d}', f'overlays/ov{i:03d}/symbols.txt'
R=re.compile(r'^(\S+) kind:function\((arm|thumb),size=0x([0-9a-f]+)[^)]*\) addr:0x([0-9a-f]+)',re.M)
def funcs(p):
    out=[(int(m.group(4),16),int(m.group(3),16),m.group(2),m.group(1)) for m in R.finditer(open(p).read())]
    return sorted(set(out))
amap={}; stats={}; allmap={}
for m,p in mods():
    fa=funcs(f'{A}/{p}'); fb=funcs(f'{B}/{p}')
    ka=[(s,md) for a,s,md,n in fa]; kb=[(s,md) for a,s,md,n in fb]
    sm=difflib.SequenceMatcher(None,ka,kb,autojunk=False)
    mp={}
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): mp[fa[i1+k][0]]=(fb[j1+k][0],'exact')
        elif tag=='replace' and i2-i1==j2-j1:
            for k in range(i2-i1):
                if fa[i1+k][2]==fb[j1+k][2]: mp[fa[i1+k][0]]=(fb[j1+k][0],'resized')
    stats[m]=(len(fa),len(fb),sum(1 for v in mp.values() if v[1]=='exact'),sum(1 for v in mp.values() if v[1]=='resized'))
    for a,s,md,n in fa:
        if a in mp: allmap[(m,a)]=(mp[a][0],n,s,md,mp[a][1],m)
tot=collections.Counter()
for m,(na,nb,ex,rz) in stats.items():
    tot['a']+=na; tot['b']+=nb; tot['ex']+=ex; tot['rz']+=rz
    if na-ex>0: print(m,'rev0',na,'rev1',nb,'exact',ex,'resized',rz,'unmapped',na-ex-rz)
print(dict(tot))
json.dump({f"{k[0]}:{k[1]:08x}":v for k,v in allmap.items()},open('stport/symmap.json','w'))
