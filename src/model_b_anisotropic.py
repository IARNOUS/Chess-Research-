"""Targeted refinement of the affine residual graph: preserve local temporal
structure, allow rating interpolation. Same two development months and folds."""
import json,sys
from pathlib import Path
import model_b_smooth as m
from part_b_final import sha

SETTINGS={
    "local_reference":(2,100.,0.,0.),
    "weak_reference":(2,100.,500.,500.),
    "rating_only_100":(2,100.,0.,100.),
    "rating_only_500":(2,100.,0.,500.),
    "rating_only_2000":(2,100.,0.,2000.),
    "anisotropic_20_500":(2,100.,20.,500.),
    "anisotropic_100_500":(2,100.,100.,500.),
    "anisotropic_20_2000":(2,100.,20.,2000.)
}
def main():
    m.SETTINGS=SETTINGS
    m.main()
    out=Path(sys.argv[3])
    (out/"anisotropic_provenance.json").write_text(json.dumps({"settings":SETTINGS,"wrapper_sha":sha(__file__),"implementation_sha":sha(m.__file__)},indent=2))
if __name__=="__main__":main()
