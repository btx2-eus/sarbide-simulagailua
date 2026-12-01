import re,json,subprocess,collections
def load(f):
    R=[]
    for l in open(f):
        x,y,w,h,t=l.rstrip('\n').split('\t',4); R.append((float(x),float(y),float(w),float(h),t.strip()))
    return R
SKIP=r'GRADOS|Se utilizar|favorables|RAMA|Dobles|Se tendr|Si uno|^0|estudiantado|^NO$|Bachillerato|Par[aá]metros|^EHU|Analisis|ARTE Y HUM|CIENCIAS$|^CIENCIAS DE LA SALUD|SOCIALES Y JUR|INGENIER[IÍ]A Y ARQ'
out={}
hist=collections.Counter()
for p in range(1,6):
    rot=load(f'iturriak/parr-{p}.tsv'); org=load(f'iturriak/par-{p}.tsv')
    x0=[x for x,y,w,h,t in rot if 'Bachillerato' in t][0]
    heads=sorted([(y+h/2,t) for x,y,w,h,t in rot if abs(x-x0)<0.05 and re.search('[a-záéíóú]{3}',t)])
    bp=heads[0]; heads=heads[1:]
    if p==4 and not any('nalisis' in t for _,t in heads):
        heads.insert(0,(heads[0][0]-(heads[1][0]-heads[0][0]),'Análisis Musical II'))
    names=[(y+h/2,t,x) for x,y,w,h,t in org if x<0.31 and y>0.25 and not re.search(SKIP,t)]
    pts=[]
    for ny,nm,_ in names:
        for hx,ht in heads: pts.append(f"{hx} {ny}")
    res=subprocess.run(['tresnak/sample',f'iturriak/par-{p}.png'],input='\n'.join(pts),capture_output=True,text=True).stdout.split()
    i=0
    for ny,nm,_ in names:
        row={}
        for hx,ht in heads:
            v=int(res[i]); i+=1; hist[v//10*10]+=1
            row[ht]=v
        # bachillerato prioritario text
        bpt=[t for x,y,w,h,t in org if abs(y+h/2-ny)<0.008 and abs(x+w/2-bp[0])<0.03]
        out[nm]=dict(page=p,bp=' '.join(bpt),cells=row)
json.dump(out,open('iturriak/param_raw.json','w'),ensure_ascii=False,indent=1)
print(sorted(hist.items()))
