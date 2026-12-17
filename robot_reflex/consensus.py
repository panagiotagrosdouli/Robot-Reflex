import math,random
from statistics import median,mean
from . import estimate

def consensus(samples,tolerance=0.65):
    if tolerance<=0: raise ValueError("positive tolerance required")
    x,p=0.,0.04
    out=[]
    for velocity,readings in samples:
        x+=velocity;p+=0.01
        valid=[(i,z) for i,z in enumerate(readings) if z is not None and math.isfinite(z)]
        accepted=[]
        if len(valid)>=2:
            center=median(z for _,z in valid)
            accepted=[(i,z) for i,z in valid if abs(z-center)<=tolerance]
            if len(accepted)<2: accepted=[]
        rejected=tuple(i for i in range(len(readings)) if i not in {j for j,_ in accepted})
        for _,z in accepted:
            k=p/(p+0.04);x+=k*(z-x);p*=1-k
        out.append((x,rejected))
    return out

def trial(seed,kind,steps=120):
    if steps<20 or kind not in ("clean","bias","drift","dropout","common"):
        raise ValueError("invalid scenario")
    rng=random.Random(seed)
    x=0.;truth=[];samples=[];labels=[]
    for t in range(steps):
        v=.1+.05*math.sin(t/10)
        x+=v+rng.gauss(0,.05)
        z=[x+rng.gauss(0,.2) for _ in range(3)]
        faulty=set()
        if steps//4<=t<steps//2 and kind!="clean":
            faulty={0} if kind!="common" else {0,1,2}
            for i in faulty:
                if kind=="dropout": z[i]=None
                elif kind=="drift": z[i]+=.15*(t-steps//4)
                else: z[i]+=3.
        truth.append(x);samples.append((v,z));labels.append(faulty)
    result={}
    for name,out in (("ungated",estimate(samples,False)),("gated",estimate(samples,True)),("consensus",consensus(samples))):
        result[name]={"rmse":math.sqrt(mean((v-x)**2 for (v,_),x in zip(out,truth))),
                      "tp":sum(len(set(r)&f) for (_,r),f in zip(out,labels)),
                      "fp":sum(len(set(r)-f) for (_,r),f in zip(out,labels)),
                      "fault_observations":sum(map(len,labels))}
    return result

def benchmark(seeds=30,steps=120):
    if seeds<1: raise ValueError("positive seed count required")
    kinds=("clean","bias","drift","dropout","common")
    rows=[{"seed":s,"regime":k,"metrics":trial(s,k,steps)} for k in kinds for s in range(seeds)]
    summary={k:{p:{"mean_rmse":mean(r["metrics"][p]["rmse"] for r in rows if r["regime"]==k),
             "tp":sum(r["metrics"][p]["tp"] for r in rows if r["regime"]==k),
             "fp":sum(r["metrics"][p]["fp"] for r in rows if r["regime"]==k)}
             for p in ("ungated","gated","consensus")} for k in kinds}
    return {"rows":rows,"summary":summary}

if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description="Phase 3 stress benchmark")
    p.add_argument("--seeds",type=int,default=30)
    p.add_argument("--steps",type=int,default=120)
    p.add_argument("--output",type=Path,default=Path("results/phase3.json"))
    a=p.parse_args()
    result=benchmark(a.seeds,a.steps)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],indent=2))
