"""Independent analytic baseline, including numerical stable mean."""
import math
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
def relative_mean(pe):
    pe=np.asarray(pe,dtype=float)
    return np.divide(np.tanh(pe),pe,out=np.ones_like(pe),where=pe!=0)
def win_probability(pe):
    return expit(2*np.asarray(pe))
def unbiased():
    return dict(CV=math.sqrt(2/3),skew=4*math.sqrt(6)/5,kurtosis=204/35)
if __name__=="__main__":
    print(unbiased())
    p=Path(sys.argv[1]); (p/"theory.json").write_text(json.dumps(unbiased(),indent=2))
