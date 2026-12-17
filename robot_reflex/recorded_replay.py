"""Fault injection on recorded, calibrated three-magnetometer measurements.

Reference is the clean cross-sensor median, not magnetic-field ground truth.
"""
import argparse,bisect,csv,hashlib,io,json,math,urllib.request
from pathlib import Path
from statistics import median,mean

COMMIT="b45da3bc7ab623fdef6e01247021daebf7983f29"
ROOT=f"https://raw.githubusercontent.com/AaltoML/magnetic-data/{COMMIT}/data"
SENSORS=("invensense","nexus","trivisio")

def read_csv(data,width):
    rows=[tuple(float(x) for x in row) for row in csv.reader(io.StringIO(data.decode("utf-8"))) if row]
    if not rows or any(len(r)!=width or not all(math.isfinite(x) for x in r) for r in rows):
        raise ValueError("invalid input CSV")
    return rows

def fetch(sequence,sensor,kind,cache):
    path=cache/f"{sensor}-{sequence}-{kind}.csv"
    url=f"{ROOT}/{sensor}/{sequence}-{kind}.csv"
    if not path.exists():
        with urllib.request.urlopen(url,timeout=60) as response:data=response.read(5_000_001)
        if len(data)>5_000_000:raise ValueError("unexpected file size")
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    data=path.read_bytes()
    return data,{"url":url,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)}

def align(streams,tolerance=.015):
    reference=streams[0][0]
    for times,values in streams:
        if len(times)!=len(values) or any(b<=a for a,b in zip(times,times[1:])):
            raise ValueError("invalid timestamps or lengths")
    result=[]
    for i,t in enumerate(reference):
        chosen=[streams[0][1][i]]
        for times,values in streams[1:]:
            j=bisect.bisect_left(times,t)
            candidates=[k for k in (j-1,j) if 0<=k<len(times)]
            k=min(candidates,key=lambda k:abs(times[k]-t))
            if abs(times[k]-t)>tolerance:break
            chosen.append(values[k])
        if len(chosen)==len(streams):result.append((t,chosen))
    if len(result)<20:raise ValueError("insufficient aligned samples")
    return result

def evaluate(rows,bias=30.):
    if not rows or not math.isfinite(bias):raise ValueError("invalid replay")
    start=len(rows)//4;end=len(rows)//2
    output={}
    for policy in ("mean","median"):
        errors=[];fault_errors=[]
        for i,(_,readings) in enumerate(rows):
            truth=median(v[0] for v in readings)
            values=[v[0] for v in readings]
            if start<=i<end:values[0]+=bias
            predicted=mean(values) if policy=="mean" else median(values)
            error=(predicted-truth)**2
            errors.append(error)
            if start<=i<end:fault_errors.append(error)
        output[policy]={"rmse_vs_clean_median":math.sqrt(mean(errors)),
                        "fault_rmse_vs_clean_median":math.sqrt(mean(fault_errors))}
    return output

def run(sequences,cache):
    rows=[]
    for seq in sequences:
        sources=[];streams=[]
        for sensor in SENSORS:
            t,tm=fetch(seq,sensor,"time",cache);v,vm=fetch(seq,sensor,"mag",cache)
            sources.extend((tm,vm))
            streams.append(([r[0] for r in read_csv(t,1)],read_csv(v,3)))
        aligned=align(streams)
        rows.append({"sequence":seq,"reference_samples":len(streams[0][0]),"aligned_samples":len(aligned),
                     "inputs":sources,"metrics":evaluate(aligned)})
    return {"scope":"recorded robot magnetometer samples, synthetic +30 bias on first sensor x component; reference clean median is not ground truth",
            "source_commit":COMMIT,"alignment_tolerance_s":.015,"rows":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cache",type=Path,default=Path("results/external-cache"))
    p.add_argument("--output",type=Path,default=Path("results/recorded-replay.json"));p.add_argument("--sequences",type=int,nargs="+",default=[1,2,3])
    a=p.parse_args();r=run(a.sequences,a.cache);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n");print(json.dumps(r,indent=2,allow_nan=False))
if __name__=="__main__":main()
