"""Small, exact weighted Max-Cut QAOA model (NumPy).
H_C=-C; dropping its constant in the phase unitary has no physical effect.
Noise is a stipulated local stochastic Pauli channel, not hardware data.
"""
import numpy as np

def cut_values(n,edges):
    X=((np.arange(2**n)[:,None]>>np.arange(n))&1)
    return sum(w*(X[:,i]!=X[:,j]) for i,j,w in edges)

def depolarize(rho,q,p):
    if not 0<=p<=1:raise ValueError("p must be a Pauli-error probability in [0,1]")
    if p==0:return rho
    i=np.arange(len(rho));flip=i^(1<<q);z=1-2*((i>>q)&1)
    zz=z[:,None]*z[None,:]
    xr=rho[np.ix_(flip,flip)]
    return (1-p)*rho+p/3*(xr+zz*rho+zz*xr)
    # Y conjugation has zz times X-conjugated rho: Y=i X Z; global phase cancels.

def density(n,edges,gamma,beta,noise=0.):
    if not 0<=noise<=1:raise ValueError("invalid noise")
    idx=np.arange(2**n);z=1-2*((idx[:,None]>>np.arange(n))&1)
    rho=np.ones((len(idx),len(idx)),complex)/len(idx)
    for q in range(n):rho=depolarize(rho,q,noise)
    for i,j,w in edges:
        phase=np.exp(-1j*gamma*w*z[:,i]*z[:,j]/2)
        rho=phase[:,None]*rho*phase.conj()[None,:]
        rho=depolarize(depolarize(rho,i,noise),j,noise)
    c=np.cos(beta);s=-1j*np.sin(beta)
    for q in range(n):
        flip=idx^(1<<q)
        rho=c*rho+s*rho[flip,:]
        rho=c*rho+s.conjugate()*rho[:,flip]
        rho=depolarize(rho,q,noise)
    return rho

def cost(n,edges,gamma,beta,noise=0.):
    p=np.real(np.diag(density(n,edges,gamma,beta,noise)))
    return -float(p@cut_values(n,edges))

def extrapolate(scales,values):
    x=np.asarray(scales,float);y=np.asarray(values,float)
    if len(x)!=len(y) or len(x)<2 or len(set(x))!=len(x) or np.any(x<=0):
        raise ValueError("distinct positive noise scales required")
    # At most quadratic; with exactly 3 points this is Richardson interpolation.
    return float(np.polyval(np.polyfit(x,y,min(2,len(x)-1)),0))

class QAOAEngine:
    """Compatibility wrapper for graph objects; one layer is the validated case."""
    def __init__(self,G,noise_level=0.,zne_scales=None,p_layers=1,n_shots=None):
        if p_layers!=1 or n_shots is not None:raise ValueError("validated engine uses p=1 exact density")
        self.G=G;self.n=G.number_of_nodes()
        self.edges=[(i,j,d["weight"]) for i,j,d in G.edges(data=True)]
        self.noise_level=noise_level;self.zne_scales=zne_scales
    def cost(self,gamma,beta):
        if self.zne_scales is None:return cost(self.n,self.edges,gamma,beta,self.noise_level)
        return extrapolate(self.zne_scales,[cost(self.n,self.edges,gamma,beta,s*self.noise_level) for s in self.zne_scales])
    def get_best_bitstring(self,gamma,beta):
        # Most-probable *raw noisy* bit string, not a reconstruction from ZNE.
        p=np.diag(density(self.n,self.edges,gamma,beta,self.noise_level)).real
        return format(int(np.argmax(p)),f"0{self.n}b")
    def evaluate_cut(self,bitstring):
        return float(cut_values(self.n,self.edges)[int(bitstring,2)])
