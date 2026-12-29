# Recomputes every count in the stack from the blueprints and the seed logs, and writes them into the
# ledgers, the stack manifest and the Phase-0 checklists. Run through regen.sh, which produces the logs.
# usage: reconcile.py <dir holding one verify_seed log per repository, named <repo>.log>
import re,glob,os,sys
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # the directory that holds all the repositories side by side
LOGS=sys.argv[1]
ORDER='npkcompress npkimg npktext-bidi npktext-shape npksvg npkshader npkbus npkvulkan npkrender-gpu npkrender-fb npkrender-scene npkaudio npkgui npkvideo npkterm npkdocview npktest-ui npkforge'.split()
def defs(path):
    s=open(path,encoding='utf-8').read(); out={}
    for line in s.split('\n'):
        m=re.match(r'^\|\s*\**`((?:WP|PORT|AT)-[A-Z0-9]*-?\d+)`\**(?:\s*\*\([^|]*\)\*)?\s*\|(.*)$', line) or re.match(r'^\s*(?:\d+\.|-|\*)\s+\**`((?:WP|PORT|AT)-[A-Z0-9]*-?\d+)`(.*)$', line)
        if m:
            i=m.group(1); rest=m.group(2)
            first=rest.split('|')[0].strip().lower() if '|' in rest else ''
            if i not in out: out[i]=(i.split('-')[0], first.startswith('moved') or first.startswith('retired'))
    c={'WP':0,'PORT':0,'AT':0}
    for i,(k,dead) in out.items():
        if not dead: c[k]+=1
    return (c['WP'],c['PORT'],c['AT'])
C={}; REPO={}
for r in ORDER:
    tot=[0,0,0]
    for p in sorted(glob.glob(f'{R}/{r}/research/*.md')):
        c=list(defs(p)); b=os.path.basename(p)
        if b=='NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md': c[1]=17   # PORT-TK-01..14 are listed in the tree, 15..17 in a table
        C[b]=tuple(c); tot=[a+x for a,x in zip(tot,c)]
    REPO[r]=tuple(tot)
SEEDS={}
for r in ORDER:
    SEEDS[r]=[]
    for l in open(f'{LOGS}/{r}.log'):
        m=re.search(r'\] (\w+): (?:NIKOS safe on the harness|Phase-0 NIKOS counts): (\d+) checks, (\d+) ok, (\d+) unreachable',l)
        if m: SEEDS[r].append((m.group(1),int(m.group(2)),int(m.group(3)),int(m.group(4))))
    assert SEEDS[r],r
GT=tuple(sum(REPO[r][i] for r in ORDER) for i in range(3))
NSEED=sum(len(v) for v in SEEDS.values()); CHK=sum(x[1] for v in SEEDS.values() for x in v); OK=sum(x[2] for v in SEEDS.values() for x in v); UN=sum(x[3] for v in SEEDS.values() for x in v)
def fmt(n): return f'{n:,}'
num=re.compile(r'^(\**)`(\d+)`(\**)$')
def set_row(line, c):
    cells=line.split('|')
    for i in range(1,len(cells)-3):
        ms=[num.match(cells[i+k].strip()) for k in range(3)]
        if all(ms):
            for k in range(3):
                cells[i+k]=f" {ms[k].group(1)}`{c[k]}`{ms[k].group(3)} "
            return '|'.join(cells)
    l2,n=re.subn(r'`\d+` WPs / `\d+` Ports / `\d+` Gates', f'`{c[0]}` WPs / `{c[1]}` Ports / `{c[2]}` Gates', line)
    if n: return l2
    l2,n=re.subn(r'\| `\d+` / `\d+` / `\d+` \|', f'| `{c[0]}` / `{c[1]}` / `{c[2]}` |', line, count=1)
    if n: return l2
    return line
def get_row(line):
    cells=line.split('|')
    for i in range(1,len(cells)-3):
        ms=[num.match(cells[i+k].strip()) for k in range(3)]
        if all(ms): return tuple(int(m.group(2)) for m in ms)
    m=re.search(r'`(\d+)` WPs / `(\d+)` Ports / `(\d+)` Gates',line) or re.search(r'\| `(\d+)` / `(\d+)` / `(\d+)` \|',line)
    return tuple(int(x) for x in m.groups()) if m else None
def sumc(names): return tuple(sum(C[n][i] for n in names) for i in range(3))
F='NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md'
T12=sumc(['NPKCOMPRESS-MASTER-BLUEPRINT.md','NPKTEXT-BIDI-MASTER-BLUEPRINT.md','NPKIMG-MASTER-BLUEPRINT.md','NPKTEXT-SHAPE-MASTER-BLUEPRINT.md',F])
T34=sumc(['NPKVULKAN-MASTER-BLUEPRINT.md','NPKRENDER-GPU-MASTER-BLUEPRINT.md','NPKRENDER-FB-MASTER-BLUEPRINT.md','NPKRENDER-SCENE-MASTER-BLUEPRINT.md','NPKRENDER-INTEGRATION-BLUEPRINT.md'])
def table_file(path, own):
    L=open(path,encoding='utf-8').read().split('\n'); out=[]; acc=None; changed=0
    for l in L:
        o=l
        if l.startswith('|'):
            key=None
            for b in C:
                if b in l: key=b
            if key is None and re.search(r'\*\*This (Document|Master Blueprint)\*\*',l): key=own
            if re.match(r'^\|\s*\**(TOTAL|Total|GRAND TOTAL)\**\s*\|',l):
                if acc is not None: l=set_row(l,acc)
                acc=None
            elif 'Core T1–T2' in l: l=set_row(l,T12); l=l.replace('`NPKGUI-FONTS-*` (`24` WPs)',f'`NPKGUI-FONTS-*` (`{C[F][0]}` WPs)')
            elif 'Core T3–T4' in l: l=set_row(l,T34)
            elif key and get_row(l): l=set_row(l,C[key])
            g=get_row(l)
            if g and not re.match(r'^\|\s*\**(TOTAL|Total|GRAND TOTAL)',l):
                acc=g if acc is None else tuple(a+b for a,b in zip(acc,g))
            if l.startswith('| :') or l.startswith('|:'): acc=None
        else:
            pass
        if l!=o: changed+=1
        out.append(l)
    open(path,'w',encoding='utf-8').write('\n'.join(out)); return changed
def sub(path, pairs):
    s=open(path,encoding='utf-8').read()
    for pat,repl in pairs:
        s2,n=re.subn(pat,repl,s)
        if n==0: print('  NOTE no match in',os.path.basename(path),':',pat[:70])
        s=s2
    open(path,'w',encoding='utf-8').write(s)
G=f'{R}/npkgui/research/'
for f,own in [(G+'NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md','NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md'),(G+F,F),(G+'NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md','NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md'),(G+'NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md','NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md'),(G+'NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md','NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md'),(f'{R}/npkrender-scene/research/NPKRENDER-INTEGRATION-BLUEPRINT.md','NPKRENDER-INTEGRATION-BLUEPRINT.md')]:
    print(os.path.basename(f), 'rows changed:', table_file(f,own))
# group totals for text
b8=['NPKCOMPRESS-MASTER-BLUEPRINT.md','NPKTEXT-BIDI-MASTER-BLUEPRINT.md','NPKIMG-MASTER-BLUEPRINT.md','NPKTEXT-SHAPE-MASTER-BLUEPRINT.md','NPKVULKAN-MASTER-BLUEPRINT.md','NPKRENDER-GPU-MASTER-BLUEPRINT.md','NPKRENDER-FB-MASTER-BLUEPRINT.md','NPKRENDER-SCENE-MASTER-BLUEPRINT.md','NPKRENDER-INTEGRATION-BLUEPRINT.md',F,'NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md']
S8=sumc(b8); S5=sumc(b8[:4]+[F])
b11=b8+['NPKBUS-MASTER-BLUEPRINT.md','NPKSVG-MASTER-BLUEPRINT.md','NPKSHADER-MASTER-BLUEPRINT.md','NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md']; S11=sumc(b11)
b15=b11+['NPKAUDIO-MASTER-BLUEPRINT.md','NPKVIDEO-MASTER-BLUEPRINT.md','NPKTERM-MASTER-BLUEPRINT.md','NPKDOCVIEW-MASTER-BLUEPRINT.md','NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md']; S15=sumc(b15)
assert sumc(list(C))==GT
sub(G+'NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md',[(r'Master 9-Repository Ledger \(`[^`]+` Work Packages, `[^`]+` Frozen Ports, `[^`]+` Acceptance Gates\)',f'Master 9-Repository Ledger (`{S8[0]}` Work Packages, `{S8[1]}` Frozen Ports, `{S8[2]}` Acceptance Gates)'),(r'\*\*`@@WP8@@`\*\* \| \*\*`@@PORT8@@`\*\* \| \*\*`@@GATE8@@`\*\*',f'**`{S8[0]}`** | **`{S8[1]}`** | **`{S8[2]}`**')] if '@@WP8@@' in open(G+'NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md',encoding='utf-8').read() else [(r'Master 9-Repository Ledger \(`[^`]+` Work Packages, `[^`]+` Frozen Ports, `[^`]+` Acceptance Gates\)',f'Master 9-Repository Ledger (`{S8[0]}` Work Packages, `{S8[1]}` Frozen Ports, `{S8[2]}` Acceptance Gates)')])
sub(G+F,[(r'comprise \*\*`[^`]+` granular Work Packages, `[^`]+` frozen cross-module Ports, and `[^`]+` machine-checkable Acceptance Gates\*\*',f'comprise **`{S5[0]}` granular Work Packages, `{S5[1]}` frozen cross-module Ports, and `{S5[2]}` machine-checkable Acceptance Gates**')])
sub(G+'NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md',[(r'the full stack totals \*\*`\d+` granular Work Packages, `\d+` frozen Ports, and `\d+` machine-checkable Acceptance Gates\*\*',f'the full stack totals **`{S11[0]}` granular Work Packages, `{S11[1]}` frozen Ports, and `{S11[2]}` machine-checkable Acceptance Gates**')])
sub(G+'NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md',[(r'`20` Master Blueprints, `\d+` WPs, `\d+` Ports, `\d+` Gates\)',f'`20` Master Blueprints, `{S15[0]}` WPs, `{S15[1]}` Ports, `{S15[2]}` Gates)'),(r'verifying all `\d+` ecosystem gates',f'verifying all `{S15[2]}` ecosystem gates'),(r'`\d+` Live NIKOS `SAFE` Phase-0 Seeds',f'`{NSEED-3}` Live NIKOS `SAFE` Phase-0 Seeds')])
sub(G+'NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md',[(r'`\d+` WPs, `\d+` Ports, `\d+` Gates, `\d+(/\d+)?` live NIKOS `SAFE` Phase-0 seeds',f'`{GT[0]}` WPs, `{GT[1]}` Ports, `{GT[2]}` Gates, `{NSEED}` live NIKOS `SAFE` Phase-0 seeds'),(r'`\d+` Live NIKOS `SAFE` Phase-0 Seeds',f'`{NSEED}` Live NIKOS `SAFE` Phase-0 Seeds'),(r'\*\*\d+ live `npkc --extra-picky=no-wildx` \+ NIKOS `SAFE` Phase-0 seeds\*\*',f'**{NSEED} live `npkc --extra-picky=no-wildx` + NIKOS `SAFE` Phase-0 seeds**'),(r'and all `\d+` Phase-0 seeds / contract ports',f'and all `{NSEED}` Phase-0 seeds / contract ports')])
# checklists
for r in ['npkgui','npkrender-scene']:
    p=f'{R}/{r}/roadmap/PHASE0-CHECKLIST.md'; s=open(p,encoding='utf-8').read()
    s=re.sub(r'(\*\*Scope\*\*: )`\d+` Work Packages \| `\d+` Frozen Interface Ports \| `\d+` Acceptance Gates', lambda m: f'{m.group(1)}`{REPO[r][0]}` Work Packages | `{REPO[r][1]}` Frozen Interface Ports | `{REPO[r][2]}` Acceptance Gates', s)
    open(p,'w',encoding='utf-8').write(s)
# stack manifest
p=f'{R}/npkgui/roadmap/STACK-MANIFEST.md'; L=open(p,encoding='utf-8').read().split('\n'); out=[]
for l in L:
    m=re.match(r'^\| (\d+) \| `Tier \d` \| `shaglama/([\w-]+)`',l)
    if m:
        r=m.group(2); cells=l.split('|')
        cells[4]=f" `{REPO[r][0]}` / `{REPO[r][1]}` / `{REPO[r][2]}` "
        cells[5]=' '+', '.join(f'`{n}.npk` (`{c}` chk)' for n,c,_,_ in SEEDS[r])+' '
        l='|'.join(cells)
    out.append(l)
s='\n'.join(out)
s=re.sub(r'One table for the whole stack: `[\d,]+` Work Packages, `[\d,]+` Ports, `[\d,]+` Acceptance Gates, `\d+` blueprints and `\d+` Phase-0 seeds\.',f'One table for the whole stack: `{GT[0]}` Work Packages, `{GT[1]}` Ports, `{GT[2]}` Acceptance Gates, `{len(C)}` blueprints and `{NSEED}` Phase-0 seeds.',s)
s=re.sub(r'All `\d+` seeds compile under `npkc --extra-picky=no-wildx`, exit `0` at `-O0` and `-O2`, and give `[\d,]+` NIKOS checks \(`[\d,]+` `Ok`, `[\d,]+` `Unreachable`',f'All `{NSEED}` seeds compile under `npkc --extra-picky=no-wildx`, exit `0` at `-O0` and `-O2`, and give `{fmt(CHK)}` NIKOS checks (`{fmt(OK)}` `Ok`, `{fmt(UN)}` `Unreachable`',s)
open(p,'w',encoding='utf-8').write(s)
print('per repo:'); [print(f'  {r:14s} {REPO[r]}  seeds {[(n,c) for n,c,_,_ in SEEDS[r]]}') for r in ORDER]
print('S5',S5,'S8',S8,'S11',S11,'S15',S15,'GT',GT,'seeds',NSEED,'checks',CHK,OK,UN)
# seed result lines in every checklist
for r in ORDER:
    ck=f'{R}/{r}/roadmap/PHASE0-CHECKLIST.md'; s=open(ck,encoding='utf-8').read()
    for n,c,ok,un in SEEDS[r]:
        pat=r'(- `src/seed/'+re.escape(n)+r'\.npk`: NIKOS `0` errors, `0` warnings \()`\d+` checks: `\d+` `Ok`, `\d+` `Unreachable`\)'
        s2,k=re.subn(pat,lambda m: f'{m.group(1)}`{c}` checks: `{ok}` `Ok`, `{un}` `Unreachable`)',s)
        if k!=1: print('  SEED LINE not found',r,n,k)
        s=s2
    open(ck,'w',encoding='utf-8').write(s)
# leaf checklists vs computed
for r in ORDER:
    ck=f'{R}/{r}/roadmap/PHASE0-CHECKLIST.md'
    for l in open(ck,encoding='utf-8'):
        m=re.search(r'\*\*Scope\*\*: `(\d+)` Work Packages \| `(\d+)` Frozen Interface Ports \| `(\d+)` Acceptance Gates',l)
        if m and tuple(int(x) for x in m.groups())!=REPO[r]: print('  CHECKLIST MISMATCH',r,m.groups(),REPO[r])
