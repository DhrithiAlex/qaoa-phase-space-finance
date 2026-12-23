"""Independent Wigner illustration. No quantitative CV-to-qubit calibration map."""
import numpy as np
from scipy.ndimage import gaussian_filter

def wigner_coherent(alpha,xvec,pvec):
    X,P=np.meshgrid(xvec,pvec,indexing="ij")
    return 2/np.pi*np.exp(-2*((X-alpha.real)**2+(P-alpha.imag)**2))

def wigner_squeezed(alpha,r,xvec,pvec):
    X,P=np.meshgrid(xvec,pvec,indexing="ij")
    return 2/np.pi*np.exp(-2*(np.exp(2*r)*(X-alpha.real)**2+np.exp(-2*r)*(P-alpha.imag)**2))

def apply_decoherence(W,gamma,xvec,pvec):
    """Illustrative Gaussian displacement smoothing; gamma sets quadrature std dev."""
    if gamma<0:raise ValueError("nonnegative smoothing width required")
    dx=xvec[1]-xvec[0];dp=pvec[1]-pvec[0]
    return gaussian_filter(W,[gamma/dx,gamma/dp],mode="constant",cval=0.)

def wigner_negativity(W,xvec,pvec):
    dx=xvec[1]-xvec[0];dp=pvec[1]-pvec[0]
    return float(max(0,(np.abs(W).sum()-W.sum())*dx*dp/2))

class WignerNoiseProfiler:
    def __init__(self,n_qubits=6,grid_points=200):
        self.xvec=self.pvec=np.linspace(-5,5,grid_points)
        self.W_ideal=wigner_squeezed(0j,.5,self.xvec,self.pvec)
        self.W_noisy=apply_decoherence(self.W_ideal,.25,self.xvec,self.pvec)
    def run(self):
        return {"ideal_negativity":wigner_negativity(self.W_ideal,self.xvec,self.pvec),
                "noisy_negativity":wigner_negativity(self.W_noisy,self.xvec,self.pvec),
                "peak_loss_fraction":float(1-self.W_noisy.max()/self.W_ideal.max()),
                "smoothing_std":.25}
