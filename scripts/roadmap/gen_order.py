# Reads the work-package table of one blueprint and renders it as rounds of checkboxes.
import re,glob,os,sys,json
def split_row(l):
    # split on | not inside backticks
    cells=[];cur='';tick=False
    for ch in l.strip():
        if ch=='`': tick=not tick
        if ch=='|' and not tick: cells.append(cur.strip());cur=''
        else: cur+=ch
    cells.append(cur.strip())
    return cells[1:-1] if l.strip().endswith('|') else cells[1:]
def expand(text,prefix_default=None):
    ids=set()
    for m in re.finditer(r'`(WP-[A-Z0-9]+-|WP-)(\d+)(?:\.\.(?:WP-[A-Z0-9]*-?)?(\d+))?`',text):
        pre,a,b=m.group(1),int(m.group(2)),m.group(3)
        w=len(m.group(2))
        if b:
            for k in range(a,int(b)+1): ids.add(f'{pre}{k:0{w}d}')
        else: ids.add(f'{pre}{a:0{w}d}')
    return ids
def parse(path):
    L=open(path,encoding='utf-8').read().split('\n'); hdr=None; rows=[]
    for l in L:
        if l.startswith('| WP ID'): hdr=split_row(l); continue
        m=re.match(r'^\|\s*\**`(WP-[A-Z0-9]*-?\d+)`',l)
        if m and hdr:
            c=split_row(l)
            if len(c)<len(hdr): c+=['']*(len(hdr)-len(c))
            d=dict(zip(hdr,c)); d['_id']=m.group(1); d['_raw']=l; rows.append(d)
    return hdr,rows
def col(d,*names):
    for k in d:
        for n in names:
            if k.startswith(n): return d[k]
    return ''
def short_files(f,n=2):
    fs=re.findall(r'`([^`]+)`',f)
    fs=[x for x in fs if '/' in x or '.' in x]
    s=', '.join(f'`{x}`' for x in fs[:n])
    if len(fs)>n: s+=f' (+{len(fs)-n})'
    return s
def gates(text):
    out=[]
    for m in re.finditer(r'`(AT-[A-Z0-9]+-)(\d+)(?:\.\.(\d+))?`',text):
        pre,a,b=m.group(1),m.group(2),m.group(3)
        out.append(f'{pre}{a}'+(f'..{b}' if b else ''))
    seen=[];[seen.append(x) for x in out if x not in seen]
    return ', '.join(f'`{g}`' for g in seen)
def build(path):
    hdr,rows=parse(path); ids=[r['_id'] for r in rows]; idset=set(ids)
    items=[]
    for r in rows:
        second=list(r.values())[1].strip().lower()
        if second.startswith('moved') or second.startswith('retired'): continue
        title=col(r,'Work Package Title'); files=col(r,'Exclusive','Owned'); deliver=col(r,'Exact','Primary','Granular')
        dep=col(r,'Depends','Prereq'); gate=col(r,'Gate','Verification')
        track=col(r,'Stage','Track','Milestone')
        if not gate: gate=deliver
        label=re.sub(r'\s*\(`PORT-[^)]*\)','',title).strip() if title else short_files(files)
        if title and len(label)>90: label=label[:88].rstrip()+'…'
        deferred=bool(re.search(r'\(deferred\)',title,re.I) or re.match(r'^\**(deferred|not in the first release)',deliver.strip(),re.I) or re.search(r'\*\*Deferred',deliver[:40]))
        deps=(expand(dep)&idset)-{r['_id']}
        ext=[]
        for m in re.finditer(r'`(EXT-[A-Z]+-\d+)`',dep): ext.append(m.group(1))
        cross=sorted(x for x in expand(dep) if x not in idset)
        items.append(dict(id=r['_id'],track=re.sub(r'[*`]','',track).strip(),label=label,deps=deps,gate=gates(gate),deferred=deferred,ext=ext,cross=cross,hasdep=bool(dep)))
    alive={i['id'] for i in items}
    hasdeps=any(i['hasdep'] for i in items)
    lvl={}
    if hasdeps:
        byid={i['id']:i for i in items}
        def L(x,stack=()):
            if x in lvl: return lvl[x]
            if x in stack: return 0
            ds=[d for d in byid[x]['deps'] if d in alive]
            lvl[x]=1+max([L(d,stack+(x,)) for d in ds],default=0); return lvl[x]
        for i in items: L(i['id'])
    else:
        # Stage/Track tables: round = order of first appearance of the stage number
        order=[]
        for i in items:
            m=re.match(r'Stage (\d+)',i['track']); s=int(m.group(1)) if m else 99
            lvl[i['id']]=s+1
    return items,lvl,hasdeps
def render(path,head=None):
    items,lvl,hasdeps=build(path)
    out=[]
    rounds=sorted(set(lvl.values()))
    for n,rd in enumerate(rounds,1):
        its=[i for i in items if lvl[i['id']]==rd]
        if hasdeps: out.append(f'Round {n}' + (' (these can run side by side)' if len(its)>1 else '')+':')
        else:
            out.append(f'{its[0]["track"].split("/")[0].strip() if its else ""}' + (' (tracks can run side by side; within a track, in the order listed)' if len(its)>1 else '')+':')
        for i in its:
            extra=[]
            if not hasdeps and '/' in i['track']: extra.append(re.sub(r'\s*\(deferred\)','',i['track'].split('/',1)[1].strip(),flags=re.I))
            if i['deferred'] or re.search(r'deferred',i['track'],re.I): extra.append('deferred: skip for the first release')
            if i['ext']: extra.append('waits on '+', '.join(f'`{e}`' for e in i['ext']))
            if i['cross']: extra.append('needs '+', '.join(f'`{c}`' for c in i['cross'][:4]))
            line=f"- [ ] `{i['id']}` {i['label']}"
            if extra: line+=' ('+'; '.join(extra)+')'
            if i['gate']: line+=f" — {i['gate']}"
            out.append(line)
        out.append('')
    return '\n'.join(out), len(items)
if __name__=='__main__':
    for p in sys.argv[1:]:
        t,n=render(p); print(f'#### {os.path.basename(p)} ({n})\n'); print(t)
