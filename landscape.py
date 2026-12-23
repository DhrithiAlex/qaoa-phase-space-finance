"""Optional grid visualization and exact graph benchmark."""
import numpy as np
from qaoa_engine import cut_values,extrapolate
class LandscapeScanner:
    def __init__(self,G):self.G=G
    def scan(self,engine,gamma_vals,beta_vals):
        return np.array([[engine.cost(g,b) for b in beta_vals] for g in gamma_vals])
    def brute_force_max_cut(self,G):
        n=G.number_of_nodes();E=cut_values(n,[(a,b,d["weight"]) for a,b,d in G.edges(data=True)])
        return {"cut_value":float(E.max()),"bitstring":format(int(E.argmax()),f"0{n}b")}
class ZNECalibrator:
    def __init__(self,degree=2):
        if degree!=2:raise ValueError("use the documented interpolation convention")
    def extrapolate(self,scales,values):return extrapolate(scales,values)
