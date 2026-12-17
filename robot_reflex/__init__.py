import math
import random

def estimate(samples, gated=True, threshold=4.0):
    """Fuse two independent scalar sensors; prediction uses known velocity."""
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    x, p = 0.0, 0.04
    out = []
    for velocity, readings in samples:
        x += velocity
        p += 0.01
        accepted, rejected = [], []
        for i, z in enumerate(readings):
            if z is None or not math.isfinite(z):
                rejected.append(i)
                continue
            if gated and abs(z-x) > threshold*math.sqrt(p+0.04):
                rejected.append(i)
            else:
                accepted.append(z)
        for z in accepted:
            k = p/(p+0.04)
            x += k*(z-x)
            p *= 1-k
        out.append((x, tuple(rejected)))
    return out

def trial(seed=42, steps=100, bias=4.0):
    if steps < 4:
        raise ValueError("steps must be at least four")
    rng = random.Random(seed)
    truth, samples, labels = [], [], []
    for t in range(steps):
        x = (t+1)*0.1
        fault = steps//4 <= t < steps//2
        truth.append(x)
        labels.append(fault)
        samples.append((0.1, [x+rng.gauss(0,0.2)+bias*fault,
                              x+rng.gauss(0,0.2)]))
    result = {}
    for name, gated in [("ungated",False),("gated",True)]:
        out = estimate(samples,gated)
        tp=sum(f and 0 in r for f,(_,r) in zip(labels,out))
        fp=sum(not f and 0 in r for f,(_,r) in zip(labels,out))
        result[name]={"rmse":math.sqrt(sum((a-x)**2 for (a,_),x in zip(out,truth))/steps),
                      "true_positive":tp,"false_positive":fp,
                      "fault_ticks":sum(labels),"rejections":sum(len(r) for _,r in out)}
    return result
