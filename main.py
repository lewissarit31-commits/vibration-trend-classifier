import json,math,os
def md(a):
 a=sorted(a);n=len(a)
 return a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2
def q(a,p):
 a=sorted(a);return a[min(len(a)-1,int(p*len(a)))]
def cl(t,v):
 n=len(t)
 if n<4:return "insufficient_data",None
 z=[math.log10(x) if x>0 else -9 for x in v]
 s=sorted(z);g=0;cut=None;m=md(z)
 for j in range(n-1):
  d=s[j+1]-s[j]
  if d>g and s[j+1]<=m+.3 and j+1>=3 and n-j-1>=10:g=d;cut=s[j]
 A=[i for i in range(n) if g<.5 or z[i]>cut]
 T=[t[i] for i in A];Y=[z[i] for i in A]
 if len(T)<15 or T[-1]-T[0]<14 or T[-1]-T[0]<.5*(t[-1]-t[0]):return "insufficient_data",None
 L=[q(Y[max(0,i-4):i+5],.8) for i in range(len(T))]
 k=max(3,len(L)//4);b0=md(L[:k]);b1=md(L[-k:]);pk=max(L);ip=L.index(pk);df=b1-b0
 if pk-b0>=.2 and df<=.6*(pk-b0) and df>=-.1 and ip<len(L)-5 and T[-1]-T[ip]>=7:
  th=b0+.4*(pk-b0);o=None
  for i in range(1,len(L)):
   if L[i]>=th and all(x>=b0+.2*(pk-b0) for x in L[i:i+3]):o=(T[i-1]+T[i])/2;break
  if o is None:o=T[ip]
  if sum(x<o-1 for x in T)<6 or T[-1]-o<7:return "insufficient_data",None
  return "spike_recovery",round(o,4)
 bs=-1;bk=None
 for kk in range(6,len(Y)-5):
  d=abs(md(Y[kk:])-md(Y[:kk]));sc=d*(kk*(len(Y)-kk)/len(Y))**.5
  if sc>bs:bs=sc;bk=kk
 if bs<.25 and abs(df)<.07:return "no_change",None
 th=b0+.15*df;o=None
 for i in range(1,len(L)):
  if (df>0 and L[i]>=th or df<0 and L[i]<=th) and all((x>=b0+.1*df) if df>0 else (x<=b0+.1*df) for x in L[i:i+3]):o=(T[i-1]+T[i])/2;break
 if o is None:o=T[len(L)//2]
 P=[(T[i],L[i]) for i in range(len(L)) if T[i]>=o];h=max(2,len(P)//3)
 s0=md([x[1] for x in P[:h]]);s1=md([x[1] for x in P[-h:]]);du=P[-1][0]-P[0][0] or 1;sl=(s1-s0)/du
 if df>0 and sl>=.006 and s1-s0>=.2:
  lab="sustained_rise";on=o
 else:
  lab="step_stable"
  W=[md(Y[max(0,i-4):i+5]) for i in range(len(T))];k2=max(3,len(W)//4);c0=md(W[:k2]);c1=md(W[-k2:]);th2=c0+.5*(c1-c0);on=None
  for i in range(1,len(W)):
   if (c1>c0 and W[i]>=th2 or c1<c0 and W[i]<=th2) and all((x>=c0+.3*(c1-c0)) if c1>c0 else (x<=c0+.3*(c1-c0)) for x in W[i:i+3]):on=(T[i-1]+T[i])/2;break
  if on is None:on=(T[bk-1]+T[bk])/2 if bk else o
 if sum(x<on-1 for x in T)<6 or T[-1]-on<7:return "insufficient_data",None
 return lab,round(on,4)
I=os.environ.get("MAKEFUN_INPUT_DIR","");O=os.environ.get("MAKEFUN_OUTPUT_DIR","")
for f in sorted(os.listdir(I)):
 if f.endswith(".in"):
  d=json.load(open(os.path.join(I,f),encoding="utf-8"));l,o=cl(d["timestamps"],d["values"])
  open(os.path.join(O,f[:-3]+".out"),"w").write(json.dumps({"label":l,"onset_time":o})+"\n")
