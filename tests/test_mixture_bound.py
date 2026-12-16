import math
import numpy as np
def lower(a):return ((61/15)*a*a-5*a+2)/((5/3)*a-1)**1.5
a=357/305
v=113*math.sqrt(3538)/3625
assert abs(lower(a)-v)<1e-12
assert np.min(lower(np.linspace(1,100,10000)))>=v-1e-12
# Approach bound with positive two-point tau distributions.
for eps in (.01,.001,.0001):
    # tau=a with probability 1/a in the limit, then normalize.
    t=np.array([eps,a]);w=np.array([1-1/a,1/a]);t/=np.dot(w,t)
    A=np.dot(w,t*t);C=np.dot(w,t**3)
    sk=((61/15)*C-5*A+2)/((5/3)*A-1)**1.5
    assert sk>=v-1e-12
assert sk-v<.001
# Verify exact covariance identity in a two-regime example.
w=np.array([.4,.6]);mu=np.array([20.,40.]);q=np.array([.7,.6])
p=w@q
D=(w*(1-q))@mu/(1-p)-(w*q)@mu/p
assert abs(D+(w@(mu*q)-(w@mu)*p)/(p*(1-p)))<1e-12
print("Scale-mixture skew bound, limiting sharpness and latent-regime covariance identity passed")
