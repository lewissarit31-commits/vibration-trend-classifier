import json,math,os,sys
def med(a):
  a=sorted(a);n=len(a)
  return a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2
def reg(t,y):
  n=len(t);mt=sum(t)/n;my=sum(y)/n
  d=sum((x-mt)**2 for x in t)
  s=sum((x-mt)*(v-my) for x,v in zip(t,y))/d if d else 0.0
  return my-s*mt,s
def solve(ts,vs):
  p=sorted(zip(ts,vs));t=[x[0] for x in p];y=[math.log10(max(x[1],1e-9)) for x in p]
  m=med(y);ys=sorted(y);cut=None;bg=0.0
  for i in range(len(ys)-1):
    g=ys[i+1]-ys[i]
    if g>0.9 and ys[i+1]<=m+0.3 and g>bg:
      bg=g;cut=ys[i]
  a=[i for i,v in enumerate(y) if cut is None or v>cut]
  t=[t[i] for i in a];y=[y[i] for i in a];n=len(t)
  if n<15 or t[-1]-t[0]<14:
    return "insufficient_data",None
  z=[med(y[max(0,i-1):i+2]) for i in range(n)]
  k=max(3,n//4);b0=med(z[:k]);b1=med(z[-k:]);pk=max(z);pi=z.index(pk)
  el=[i for i,v in enumerate(z) if v-b0>=0.25]
  if pk-b0>=0.35 and abs(b1-b0)<0.20 and pi<n-3 and len(el)>=3:
    runs=1
    for j in range(1,len(el)):
      if t[el[j]]-t[el[j-1]]>7: runs+=1
    if runs==1 and t[el[-1]]-t[el[0]]>=2:
      o=el[0];on=(t[o-1]+t[o])/2 if o>0 else t[o]
      return "spike_recovery",on
  if b1-b0<0.18 and pk-b0<0.30:
    return "no_change",None
  best=None
  for kk in range(6,n-6):
    pre=z[:kk];pm=sum(pre)/len(pre)
    sse=sum((v-pm)**2 for v in pre)
    a0,sl=reg(t[kk:],z[kk:])
    sse+=sum((v-(a0+sl*x))**2 for x,v in zip(t[kk:],z[kk:]))
    if best is None or sse<best[0]: best=(sse,kk)
  sse,kk=best;fm=sum(z)/n;tot=sum((v-fm)**2 for v in z)
  if tot<=0 or sse/tot>0.75:
    return "no_change",None
  on=(t[kk-1]+t[kk])/2
  if t[-1]-on<7:
    return "insufficient_data",None
  a0,sl=reg(t[kk:],z[kk:])
  if a0+sl*t[-1]-(a0+sl*t[kk])>=0.15:
    return "sustained_rise",on
  return "step_stable",on
def main():
  ind=os.environ.get("MAKEFUN_INPUT_DIR","");outd=os.environ.get("MAKEFUN_OUTPUT_DIR","")
  if ind and outd:
    fs=[f for f in os.listdir(ind) if f.endswith(".in")]
    if not fs: fs=os.listdir(ind)
    for f in fs:
      d=json.load(open(os.path.join(ind,f),encoding="utf-8"))
      ts=d.get("timestamps") or d.get("times") or d.get("t")
      vs=d.get("values") or d.get("amplitudes") or d.get("v")
      lab,on=solve(ts,vs)
      o=f.rsplit(".",1)[0]+".out" if "." in f else f+".out"
      with open(os.path.join(outd,o),"w",encoding="utf-8") as h: h.write(json.dumps({"label":lab,"onset_time":on})+"\n")
    return
  d=json.load(sys.stdin);lab,on=solve(d.get("timestamps"),d.get("values"));print(json.dumps({"label":lab,"onset_time":on}))
if __name__=="__main__": main()
