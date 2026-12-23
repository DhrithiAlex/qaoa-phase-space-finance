import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"src"))
import numpy as np
def number(label,default,lo,hi,step=None,integer=False):
    return dict(label=label,default=default,min=lo,max=hi,step=step,integer=integer)
def choice(label,default,choices):return dict(label=label,default=default,choices=choices)
def series(name,x,y):return dict(name=name,x=np.asarray(x,float).tolist(),y=np.asarray(y,float).tolist())
def result(metrics,xlabel,ylabel,curves,note):return dict(metrics=metrics,plot=dict(xlabel=xlabel,ylabel=ylabel,series=curves),note=note)

from qaoa_engine import cut_values,density,extrapolate
from market_graph import EDGES
TITLE="Noisy weighted Max-Cut laboratory"
DESCRIPTION="Examine a six-node illustrative graph, exact density simulation and quadratic zero-noise extrapolation."
PARAMS={"gamma":number("Cost angle (rad)",.35,0,3.14,.01),"beta":number("Mixer angle (rad)",.4,0,3.14,.01),"noise":number("Pauli-error probability",.025,0,.3,.005)}
def run(gamma,beta,noise):
    C=cut_values(6,EDGES)
    def value(p):return float(np.diag(density(6,EDGES,gamma,beta,p)).real@C)
    ideal=value(0);v=[value(k*noise) for k in (1,2,3)];z=extrapolate([1,2,3],v)
    return result({"Exact maximum cut":float(max(C)),"Ideal expectation":ideal,"Noisy expectation":v[0],"Extrapolated expectation":z,"Absolute extrapolation error":abs(z-ideal)},"Noise scale","Expected cut weight",[series("Ideal reference",[0,3],[ideal,ideal]),series("Raw moments",[1,2,3],v),series("Extrapolated",[0],[z])],"Synthetic weighted graph, not financial market data or order-routing advice. ZNE estimate may lie outside physical range; it does not reconstruct a state.")
def verify():
    C=cut_values(6,EDGES);assert abs(float(np.mean(C))-sum(w for _,_,w in EDGES)/2)<1e-10
    rho=density(6,EDGES,.35,.4,.03);assert np.allclose(rho,rho.conj().T) and abs(np.trace(rho)-1)<1e-10 and np.linalg.eigvalsh(rho).min()>-1e-10
    assert abs(extrapolate([1,2,3],[4+2*x+x*x for x in (1,2,3)])-4)<1e-10
    r=run(.35,.4,0)["metrics"];assert abs(r["Noisy expectation"]-r["Extrapolated expectation"])<1e-10
