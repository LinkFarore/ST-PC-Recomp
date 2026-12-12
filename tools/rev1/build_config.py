"""Build a Rev 1 (USA) dsd-style config for the recompiler.

Inputs:
  st/config/usa/arm9      zeldaret/st's hand-refined USA Rev 0 config (CC0)
  cfg_usa1/arm9           `dsd init` on the Rev 1 ROM (function bounds, relocs)
  stport/symmap.json      Rev 0 -> Rev 1 function map (tools/symmap.py)
Output:
  root/config/usa1/arm9   symbols.txt / relocs.txt per module in Rev 1 addresses.
    Functions: dsd's bounds, the decomp's names where matched.
    Relocations: the decomp's, translated to Rev 1 (both ends), wherever the
    source address lies in an exactly matched function or in the module's data;
    dsd's own for the functions Rev 1 changed. Relocations dsd found that the
    decomp dropped (data the decomp knows isn't a pointer) are dropped too.
"""
import re, json, os, bisect, collections, shutil, yaml
A='st/config/usa/arm9'; B='cfg_usa1/arm9'; OUT='root/config/usa1/arm9'
mp={(k.split(':')[0],int(k.split(':')[1],16)):v for k,v in json.load(open('stport/symmap.json')).items()}
MODS=[('main','')]+[('itcm','itcm/'),('dtcm','dtcm/')]+[(f'ov{i:03d}',f'overlays/ov{i:03d}/') for i in range(114)]
SUB=dict(MODS)
# per module: sorted rev0 starts -> (rev1 start, size, exact)
fm=collections.defaultdict(list)
for (m,a),v in mp.items(): fm[m].append((a,v[0],v[2],v[4]=='exact'))
for m in fm: fm[m].sort()
def base0(m):
    s=open(f'{A}/{SUB[m]}delinks.txt').read().split('\n\n')[0]
    return min(int(x,16) for x in re.findall(r'start:0x([0-9a-f]+)',s))
ov1={o['id']:o for o in yaml.safe_load(open('extract/usa1/arm9_overlays/overlays.yaml'))['overlays']}
def base1(m): return ov1[int(m[2:])]['base_address'] if m.startswith('ov') else base0(m)
def sections(path):
    s=open(path).read().split('\n\n')[0]
    return {mm.group(1):(int(mm.group(2),16),int(mm.group(3),16)) for mm in re.finditer(r'(\.\w+)\s+start:0x([0-9a-f]+) end:0x([0-9a-f]+)',s)}
SEC0={m:sections(f'{A}/{sub}delinks.txt') for m,sub in MODS}
SEC1={m:sections(f'{B}/{sub}delinks.txt') for m,sub in MODS}
def xlate(m,a):
    """Rev 0 address in module m -> (Rev 1 address, reliable?)."""
    L=fm.get(m,[])
    i=bisect.bisect_right(L,(a,1<<40))-1
    if i>=0:
        s0,s1,sz,ex=L[i]
        if a<s0+sz: return s1+(a-s0), ex
    for name,(lo,hi) in SEC0[m].items():
        if lo<=a<hi or (a==hi and name!='.text'):
            if name in SEC1[m]: return SEC1[m][name][0]+(a-lo), True
    return a-base0(m)+base1(m), False
REL=re.compile(r'^from:0x([0-9a-f]+) kind:(\S+) to:0x([0-9a-f]+) module:(\S+)')
def tmods(spec,cur):
    if spec in('main','itcm','dtcm'): return [spec]
    if spec=='overlay': return [cur]
    mm=re.match(r'overlays?\(([\d,]+)\)',spec)
    return [f'ov{int(x):03d}' for x in mm.group(1).split(',')] if mm else []
st=collections.Counter(); diffs=[]
for m,sub in MODS:
    os.makedirs(f'{OUT}/{sub}',exist_ok=True)
    names={v[0]:v[1] for k,v in mp.items() if k[0]==m}
    out=[]
    for line in open(f'{B}/{sub}symbols.txt'):
        f=re.match(r'^(\S+) kind:function',line); a=re.search(r'addr:0x([0-9a-f]+)',line)
        if f and a and int(a.group(1),16) in names:
            line=names[int(a.group(1),16)]+line[len(f.group(1)):]
        out.append(line)
    open(f'{OUT}/{sub}symbols.txt','w').writelines(out)
    # dsd's relocs, by rev1 source
    db={}
    for l in open(f'{B}/{sub}relocs.txt'):
        r=REL.match(l)
        if r: db[int(r.group(1),16)]=(r.group(2),int(r.group(3),16),r.group(4))
    # which rev1 ranges are "changed" (not exactly matched) functions: keep dsd there
    changed=[]
    for l in open(f'{B}/{sub}symbols.txt'):
        f=re.search(r'kind:function\(\w+,size=0x([0-9a-f]+)[^)]*\) addr:0x([0-9a-f]+)',l)
        if f:
            a1=int(f.group(2),16)
            if a1 not in {v[0] for k,v in mp.items() if k[0]==m and v[4]=='exact'}: changed.append((a1,a1+int(f.group(1),16)))
    changed.sort()
    def in_changed(a):
        i=bisect.bisect_right(changed,(a,1<<40))-1
        return i>=0 and a<changed[i][1]
    res={}
    for l in open(f'{A}/{sub}relocs.txt'):
        r=REL.match(l)
        if not r: continue
        fr0=int(r.group(1),16); kind=r.group(2); to0=int(r.group(3),16); spec=r.group(4)
        fr1,okf=xlate(m,fr0)
        if not okf or in_changed(fr1): st['src_in_changed']+=1; continue
        if kind.startswith('link_time'): res[fr1]=(kind,to0,spec); continue
        tms=tmods(spec,m)
        tos=set()
        for tm in tms:
            t,okt=xlate(tm,to0&~1) if tm in fm or tm in('main','itcm','dtcm') else (None,False)
            if t is not None: tos.add(t|(to0&1))
        if len(tos)!=1: st['target_ambiguous']+=1
        to1=sorted(tos)[0] if tos else to0
        d=db.get(fr1)
        if d and d[0]==kind and d[1]==to1: st['agree']+=1
        elif d and d[0]==kind:
            # the word in the Rev 1 bytes is the truth for the address; the decomp
            # still says which module it points into
            st['target_from_rom' if d[1] in tos or len(tos)!=1 else 'target_differs']+=1
            if d[1] not in tos and len(tos)==1: diffs.append((m,fr1,kind,to1,d))
            to1=d[1]
        elif d: st['kind_differs']+=1
        else: st['decomp_only']+=1
        res[fr1]=(kind,to1,spec)
    for fr1,d in db.items():
        if fr1 not in res:
            if in_changed(fr1): res[fr1]=d; st['dsd_in_changed']+=1
            else: st['dsd_only_dropped']+=1
    with open(f'{OUT}/{sub}relocs.txt','w') as f:
        for fr1 in sorted(res):
            k,t,s=res[fr1]; f.write(f'from:0x{fr1:08x} kind:{k} to:0x{t:08x} module:{s}\n')
    if os.path.exists(f'{B}/{sub}delinks.txt'): shutil.copy(f'{B}/{sub}delinks.txt',f'{OUT}/{sub}delinks.txt')
os.makedirs('root/extract',exist_ok=True)
if not os.path.exists('root/extract/usa1'): os.symlink(os.path.abspath('extract/usa1'),'root/extract/usa1')
print(dict(st))
json.dump([[m,hex(a),k,hex(t),list(map(str,d))] for m,a,k,t,d in diffs],open('stport/reloc_target_diffs.json','w'),indent=0)
