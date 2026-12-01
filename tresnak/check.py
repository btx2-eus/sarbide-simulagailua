import re,glob,collections
for y in range(2022,2027):
    toks=collections.Counter()
    for f in glob.glob(f'img_{y}-*.tsv'):
        for l in open(f):
            t=l.rstrip('\n').split('\t',4)[4]
            for m in re.findall(r'\d{1,2}[,.]\d{3}',t): toks[m.replace('.',',')]+=1
    keys=collections.Counter()
    miss=[]
    for l in open(f't{y}.csv'):
        c,k,p,v=l.rstrip('\n').split('|')
        keys[(c,k)]+=1
        m=re.search(r'\d{1,2},\d{3}',v)
        if m and toks[m.group()]==0: miss.append((c,k,v))
    dup=[k for k,n in keys.items() if n>1]
    print(y,'rows',sum(keys.values()),'notInOCR',miss,'dups',dup)
