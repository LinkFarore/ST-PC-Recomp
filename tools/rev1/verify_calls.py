# Every call relocation in the final Rev 1 config: does the branch encoded in the ROM
# bytes reach the relocation's target address? (the recompiler calls rel.dst directly)
import re, struct, yaml, collections
R='root/config/usa1/arm9'; EX='extract/usa1'
ov=yaml.safe_load(open(f'{EX}/arm9_overlays/overlays.yaml'))['overlays']
mods={'main':('',0x02000000,open(f'{EX}/arm9/arm9.bin','rb').read()),'itcm':('itcm/',0x01ff8000,open(f'{EX}/arm9/itcm.bin','rb').read())}
for o in ov: mods[f"ov{o['id']:03d}"]=(f"overlays/ov{o['id']:03d}/",o['base_address'],open(f"{EX}/arm9_overlays/ov{o['id']:03d}.bin",'rb').read())
REL=re.compile(r'^from:0x([0-9a-f]+) kind:(\S+) to:0x([0-9a-f]+) module:(\S+)')
bad=collections.Counter(); ex=[]; ok=0
for m,(sub,base,data) in mods.items():
    for l in open(f'{R}/{sub}relocs.txt'):
        r=REL.match(l)
        if not r or 'call' not in r.group(2) and r.group(2)!='arm_branch': continue
        fr=int(r.group(1),16); k=r.group(2); to=int(r.group(3),16); o=fr-base
        if k.startswith('thumb'):
            lo,hi=struct.unpack_from('<HH',data,o); off=((lo&0x7ff)<<12)|((hi&0x7ff)<<1)
            if off&0x400000: off-=1<<23
            t=fr+4+off
            if k=='thumb_call_arm': t&=~3
        else:
            w=struct.unpack_from('<I',data,o)[0]; off=w&0xffffff
            if off&0x800000: off-=1<<24
            t=fr+8+off*4+((((w>>24)&1)*2) if k=='arm_call_thumb' else 0)
        if (t&~1)==(to&~1) or (k=='thumb_call_arm' and (t&~3)==(to&~3)): ok+=1
        else:
            bad[m]+=1
            if len(ex)<10: ex.append((m,hex(fr),k,hex(to),hex(t)))
print('calls ok',ok,'bad',sum(bad.values())); print(bad.most_common(10)); print(ex)
