import re,collections,json
s=open('src.ma',encoding='cp1252',errors='replace').read()
# placeholder index -> node.attr
phl={}
for m in re.finditer(r'5 4 "hero_t1_rigRN" "([^"]+)"\s*\n\s*"hero_t1_rigRN\.placeHolderList\[(\d+)\]"',s):
    path,idx=m.group(1),int(m.group(2)); node,attr=path.rsplit('.',1); phl[idx]=(node.split('|')[-1].replace('hero_t1_rig:',''),attr)
print('placeholders',len(phl))
# curve -> phl idx
cmap={}
for m in re.finditer(r'connectAttr "(\w+)\.o" "hero_t1_rigRN\.phl\[(\d+)\]";',s): cmap[m.group(1)]=int(m.group(2))
# non-reference connections
other={m.group(1):m.group(2) for m in re.finditer(r'connectAttr "(\w+)\.o" "(?!hero_t1_rigRN)([^"]+)";',s)}
curves={}
for m in re.finditer(r'createNode (animCurve\w+) -n "(\w+)";(.*?)(?=\ncreateNode |\Z)',s,re.S):
    typ,name,body=m.groups()
    k=re.search(r'setAttr -s (\d+) "\.ktv\[0:\d+\]"\s+(.*?);',body,re.S) or re.search(r'setAttr -s (\d+) "\.ktv\[0:\d+\]"([^;]*);',body)
    if not k: 
        k2=re.search(r'setAttr "\.ktv\[0\]"\s+([-\d.e+]+)\s+([-\d.e+]+);',body)
        pts=[(float(k2.group(1)),float(k2.group(2)))] if k2 else []
    else:
        nums=[float(x) for x in re.findall(r'[-+]?\d*\.?\d+(?:e[-+]?\d+)?',k.group(2))]
        pts=list(zip(nums[0::2],nums[1::2]))
    curves[name]=(typ,pts)
res=collections.OrderedDict()
for c,idx in cmap.items():
    if idx in phl and c in curves:
        node,attr=phl[idx]; res.setdefault(node,{})[attr]=curves[c][1]
json.dump(res,open('anim.json','w'))
print(len(res),'controls animated')
for n,a in res.items():
    print(n,{k:len(v) for k,v in a.items()})
print('other',{k:other[k] for k in list(other)[:12]})
