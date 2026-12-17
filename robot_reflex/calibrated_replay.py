"""Calibrate static sensor offsets on one recorded sequence, test on held-out sequences."""
import argparse,json,math
from pathlib import Path
from statistics import median,mean
from .recorded_replay import fetch,read_csv,align,SENSORS,COMMIT

def load(seq,cache):
    streams=[];sources=[]
    for sensor in SENSORS:
        t,tm=fetch(seq,sensor,"time",cache);v,vm=fetch(seq,sensor,"mag",cache)
        sources.extend((tm,vm));streams.append(([r[0] for r in read_csv(t,1)],read_csv(v,3)))
    return align(streams),sources

def fit(rows):
    if not rows:raise ValueError("empty calibration sequence")
    # Offsets relative to first sensor on training data only.
    return [median(v[i][0]-v[0][0] for _,v in rows) for i in range(3)]

def evaluate(rows,offsets,bias=30):
    if len(rows)<20 or len(offsets)!=3:raise ValueError("invalid test data")
    start=len(rows)//4;end=len(rows)//2
    results={}
    for policy in ("raw_mean","raw_median","calibrated_mean","calibrated_median"):
        errors=[];fault_errors=[]
        for i,(_,v) in enumerate(rows):
            clean=[x[0]-o for x,o in zip(v,offsets)]
            reference=median(clean)
            noisy=[x[0] for x in v]
            if start<=i<end:noisy[0]+=bias
            if policy.startswith("calibrated"):noisy=[x-o for x,o in zip(noisy,offsets)]
            prediction=median(noisy) if policy.endswith("median") else mean(noisy)
            e=(prediction-reference)**2;errors.append(e)
            if start<=i<end:fault_errors.append(e)
        results[policy]={"rmse_vs_calibrated_clean_median":math.sqrt(mean(errors)),
                         "fault_rmse":math.sqrt(mean(fault_errors))}
    return results

def run(cache):
    train,sources=load(1,cache);offsets=fit(train);rows=[]
    for seq in (2,3,4,5):
        data,inputs=load(seq,cache)
        rows.append({"sequence":seq,"samples":len(data),"inputs":inputs,"metrics":evaluate(data,offsets)})
    return {"scope":"held-out recordings; static calibration and clean median proxy, no field ground truth",
            "source_commit":COMMIT,"train_sequence":1,"train_samples":len(train),"train_inputs":sources,
            "offsets":offsets,"rows":rows}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cache",type=Path,default=Path("results/external-cache"))
    p.add_argument("--output",type=Path,default=Path("results/calibrated.json"))
    a=p.parse_args();r=run(a.cache);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in r.items() if k!="train_inputs"}|{"rows":[{k:v for k,v in x.items() if k!="inputs"} for x in r["rows"]]},indent=2))
if __name__=="__main__":main()
