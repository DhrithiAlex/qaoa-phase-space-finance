"""Run a small synthetic benchmark; no market, hardware, or investment claims."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from qaoa_engine import cost,cut_values,density,extrapolate
from market_graph import EDGES,VENUES
from wigner_calibrate import WignerNoiseProfiler

def run(seed=42,noise=.025):
    n=len(VENUES);rng=np.random.default_rng(seed);E=cut_values(n,EDGES)
    scales=[1,2,3];starts=rng.uniform(0,np.pi,(3,2));rows={}
    for mode in ("ideal","noisy","zne"):
        def objective(t):
            if mode=="ideal":return cost(n,EDGES,*t,0.)
            if mode=="noisy":return cost(n,EDGES,*t,noise)
            return extrapolate(scales,[cost(n,EDGES,*t,noise*s) for s in scales])
        results=[minimize(objective,x,method="COBYLA",options={"maxiter":100}) for x in starts]
        opt=min(results,key=lambda r:r.fun);g,b=opt.x
        raw=0 if mode=="ideal" else noise
        p=np.clip(np.diag(density(n,EDGES,g,b,raw)).real,0,1);p/=p.sum()
        counts=rng.multinomial(4096,p);best=int(np.argmax(np.where(counts>0,E,-np.inf)))
        rows[mode]={"parameters":opt.x.tolist(),"objective":float(opt.fun),"optimizer_success":bool(opt.success),
                    "ideal_cost_at_parameters":cost(n,EDGES,g,b),"raw_cost_at_parameters":cost(n,EDGES,g,b,raw),
                    "best_sampled_cut":float(E[best]),"optimal_cut_probability":float(p[np.isclose(E,E.max())].sum()),
                    "shots":4096}
    return dict(seed=seed,pauli_error_probability=noise,scales=scales,exact_max_cut=float(E.max()),results=rows,
                independent_wigner_diagnostic=WignerNoiseProfiler().run())

if __name__=="__main__":
    j=run();Path("results_verified.json").write_text(json.dumps(j,indent=2)+"\n");print(json.dumps(j,indent=2))
