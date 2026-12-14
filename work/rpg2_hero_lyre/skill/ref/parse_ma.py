import re, json, sys, collections
F=sys.argv[1]
txt=open(F,encoding='latin-1').read()
# animCurve blocks
curves={}
for m in re.finditer(r'createNode (animCurve[A-Z]+) -n "([^"]+)";(.*?)(?=\ncreateNode |\Z)',txt,re.S):
    typ,name,body=m.groups()
    ks=[]
    k=re.search(r'setAttr -s (\d+) "\.ktv\[0:(\d+)\]"\s+(.*?);',body,re.S)
    if k:
        nums=k.group(3).split()
        for i in range(0,len(nums),2): ks.append((float(nums[i]),float(nums[i+1])))
    else:
        k=re.search(r'setAttr "\.ktv\[0\]"\s+(\S+)\s+(\S+);',body)
        if k: ks=[(float(k.group(1)),float(k.group(2)))]
    curves[name]=(typ,ks)
json.dump(curves,open(sys.argv[2],'w'))
groups=collections.defaultdict(list)
for n,(t,ks) in curves.items():
    ctl,_,attr=n.rpartition('_')
    groups[ctl].append((attr,len(ks),ks[0][1] if ks else None))
for c in sorted(groups): print(c,[(a,k) for a,k,v in groups[c]])
print(len(curves))
