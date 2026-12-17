import math
import random
from statistics import mean
from . import estimate

def quarantine(samples, threshold=4.0, recovery=3):
    if threshold<=0 or recovery<1:
        raise ValueError("invalid gating configuration")
    x,p=0.,0.04
    blocked=set()
    healthy={}
    out=[]
    for velocity,readings in samples:
        x+=velocity
        p+=0.01
        accepted=[]
        for i,z in enumerate(readings):
            good=z is not None and math.isfinite(z) and abs(z-x)<=threshold*math.sqrt(p+0.04)
            if not good:
                blocked.add(i)
                healthy[i]=0
            elif i in blocked:
                healthy[i]=healthy.get(i,0)+1
                if healthy[i]>=recovery:
                    blocked.remove(i)
            if i not in blocked and good:
                accepted.append(z)
        for z in accepted:
            k=p/(p+0.04)
            x+=k*(z-x)
            p*=1-k
        out.append((x,tuple(sorted(blocked))))
    return out

def scenario(seed,kind,steps=100):
    rng=random.Random(seed)
    truth=[]
    samples=[]
    labels=[]
    x=0.
    for t in range(steps):
        v=0.1+0.04*math.sin(t/10)
        x+=v+rng.gauss(0,0.04)
        readings=[x+rng.gauss(0,0.2) for _ in range(2)]
        fault=kind!="clean" and steps//4<=t<steps//2
        if fault:
            if kind=="bias": readings[0]+=3
            elif kind=="drift": readings[0]+=(t-steps//4)*0.12
            elif kind=="dropout": readings[0]=None
            elif kind=="spike": readings[0]+=rng.choice([-4,4])
            else: raise ValueError("unknown fault")
        samples.append((v,readings))
        labels.append(fault)
        truth.append(x)
    return truth,samples,labels

def benchmark(seeds=30,steps=100):
    if seeds<1 or steps<8: raise ValueError("invalid benchmark size")
    rows=[]
    for kind in ("clean","bias","drift","dropout","spike"):
        for seed in range(seeds):
            truth,samples,labels=scenario(seed,kind,steps)
            outputs={"ungated":estimate(samples,False),"gated":estimate(samples,True),"quarantine":quarantine(samples)}
            row={"seed":seed,"regime":kind}
            for name,out in outputs.items():
                row[name]={"rmse":math.sqrt(mean((v-x)**2 for (v,_),x in zip(out,truth))),
                           "tp":sum(f and 0 in r for f,(_,r) in zip(labels,out)),
                           "fp":sum(not f and 0 in r for f,(_,r) in zip(labels,out)),
                           "fault_ticks":sum(labels)}
            rows.append(row)
    summary={}
    for kind in sorted({r["regime"] for r in rows}):
        group=[r for r in rows if r["regime"]==kind]
        summary[kind]={p:{"mean_rmse":mean(r[p]["rmse"] for r in group),
                          "tp":sum(r[p]["tp"] for r in group),"fp":sum(r[p]["fp"] for r in group),
                          "fault_ticks":sum(r[p]["fault_ticks"] for r in group)} for p in ("ungated","gated","quarantine")}
    return {"rows":rows,"summary":summary}

if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description="Multi-seed synthetic benchmark")
    parser.add_argument("--seeds",type=int,default=30)
    parser.add_argument("--steps",type=int,default=100)
    parser.add_argument("--output",type=Path,default=Path("results/advanced.json"))
    args=parser.parse_args()
    result=benchmark(args.seeds,args.steps)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],indent=2))
