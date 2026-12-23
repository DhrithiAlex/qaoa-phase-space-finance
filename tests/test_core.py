import unittest
import numpy as np
from scipy.linalg import expm
from qaoa_engine import cut_values,depolarize,density,cost,extrapolate
from wigner_calibrate import wigner_coherent,wigner_squeezed,apply_decoherence,wigner_negativity
class TestCore(unittest.TestCase):
    def test_sign_and_unitary(self):
        E=cut_values(2,[(0,1,1.)]);np.testing.assert_equal(E,[0,1,1,0])
        g=.4;b=.23
        X=np.array([[0,1],[1,0]]);I=np.eye(2)
        v=expm(-1j*b*(np.kron(X,I)+np.kron(I,X)))@(np.exp(1j*g*E)/2)
        rho=density(2,[(0,1,1.)],g,b)
        np.testing.assert_allclose(rho,np.outer(v,v.conj()),atol=1e-12)
        self.assertAlmostEqual(cost(2,[(0,1,1.)],g,b),-float(abs(v)**2@E))
    def test_depolarize(self):
        rho=np.array([[.7,.1+.2j],[.1-.2j,.3]])
        X=np.array([[0,1],[1,0]]);Y=np.array([[0,-1j],[1j,0]]);Z=np.diag([1,-1]);p=.2
        expected=(1-p)*rho+p/3*sum(a@rho@a for a in (X,Y,Z))
        np.testing.assert_allclose(depolarize(rho,0,p),expected)
        r=density(3,[(0,1,1.),(1,2,.8)],.5,.4,.1)
        self.assertAlmostEqual(np.trace(r).real,1);self.assertGreaterEqual(np.linalg.eigvalsh(r).min(),-1e-12)
    def test_zne(self):
        self.assertAlmostEqual(extrapolate([1,2,3],[2+3*x+.5*x*x for x in [1,2,3]]),2)
    def test_wigner(self):
        x=np.linspace(-6,6,401);dx=x[1]-x[0]
        W=wigner_coherent(1+0j,x,x);Wn=apply_decoherence(W,.2,x,x)
        self.assertAlmostEqual(W.sum()*dx**2,1,places=7)
        self.assertAlmostEqual((Wn*x[:,None]).sum()*dx**2,1,places=6)
        self.assertLess(wigner_negativity(wigner_squeezed(0j,.5,x,x),x,x),1e-6)
