# Fills order_template.md with the work packages of every blueprint it names and writes roadmap/EXECUTION-ORDER.md.
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import gen_order
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # the directory that holds all the repositories side by side
T=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'order_template.md'),encoding='utf-8').read()
total=0
def fill(m):
    global total
    t,n=gen_order.render(f'{R}/{m.group(1)}'); total+=n
    return t.rstrip()+'\n'
out=re.sub(r'\{\{([^}]+)\}\}',fill,T)
out=out.replace('@@TOTAL@@',str(total))
open(f'{R}/npkgui/roadmap/EXECUTION-ORDER.md','w',encoding='utf-8').write(out)
print('work packages listed:',total,'lines:',out.count('\n'))
