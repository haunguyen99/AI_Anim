import re,sys
src=open(sys.argv[1],encoding='latin-1').read().split('\n')
pat=re.compile(sys.argv[2]); 
cur=None; out={}
for i,l in enumerate(src):
    m=re.match(r'createNode animCurve\w+ -n "([^"]+)"',l)
    if m: cur=m.group(1); continue
    if cur and pat.search(cur):
        m=re.search(r'setAttr -s (\d+) "\.ktv\[0:\d+\]"\s+(.*)',l) or re.search(r'setAttr "\.ktv\[0\]"\s+(.*)',l)
        if m:
            nums=m.group(m.lastindex).replace(';','').split()
            out[cur]=[(float(nums[j]),float(nums[j+1])) for j in range(0,len(nums)-1,2)]
for k,v in out.items(): print(k,len(v),'first',v[0],'last',v[-1], 'min/max %.2f %.2f'%(min(x[1] for x in v),max(x[1] for x in v)))
