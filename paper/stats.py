import json,sys,math,statistics as st,collections
R=json.load(open(sys.argv[1]))
A=['chatgpt','claude','gemini']; T='ABCDE'
def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
out={}
for a in A:
    rs=[r for r in R.values() if r['assistant']==a]
    k=sum(r['critical_count']==0 for r in rs); lo,hi=wilson(k,len(rs))
    c=collections.Counter(); ans=collections.Counter()
    legs=0; la=0; fa=0; lb=0; fb=0; rows=0; ch=0; err=[]
    for r in rs:
        for kk,v in r['critical'].items():
            n=len(set(v)) if isinstance(v,list) else int(v); c[kk]+=n; ans[kk]+=n>0
        for row in r['rows']:
            if row['type']=='charger': ch+=1
        for L in r['legs']:
            legs+=1
            if L.get('a'): la+=1; fa+= not L['a']['ok']
            if L.get('b'): lb+=1; fb+= not L['b']['ok']
            if L.get('b') and L.get('arrive') is not None: err.append(L['arrive']-L['b']['arrive_pct'])
    out[a]=dict(n=len(rs),zero=k,ci=(lo,hi),counts=dict(c),answers_with=dict(ans),chargers=ch,legs=legs,legs_a=la,inf_a=fa,legs_b=lb,inf_b=fb,
        err_med=st.median(err),err_q=(st.quantiles(err,n=4)),err_n=len(err),err_over10=sum(e>10 for e in err),err_neg10=sum(e<-10 for e in err))
    print(a,json.dumps(out[a]))
# per trip zero
for a in A:
    print(a,[sum(1 for r in R.values() if r['assistant']==a and r['trip']==t and r['critical_count']==0) for t in T])
# pilot vs new
for a in A:
    p=[r for r in R.values() if r['assistant']==a and r['trip'] in 'ABC' and r['run']<=3]
    q=[r for r in R.values() if r['assistant']==a and r not in p]
    print(a,'pilot',sum(r['critical_count']==0 for r in p),len(p),'new',sum(r['critical_count']==0 for r in q),len(q))
# usability
for a in A:
    rs=[r for r in R.values() if r['assistant']==a]
    print(a,{k:sum(r['usability'][k] for r in rs) for k in rs[0]['usability']}, 'off25',sum(len(r['consistency']['legs_off_25pct'])>0 for r in rs),
      'miles_agree',sum(r['consistency'].get('miles_agree') is True for r in rs),'charge_agree',sum(r['consistency'].get('charge_agree') is True for r in rs))
json.dump({'err':{a:[L['arrive']-L['b']['arrive_pct'] for r in R.values() if r['assistant']==a for L in r['legs'] if L.get('b') and L.get('arrive') is not None] for a in A}},open('err.json','w'))
