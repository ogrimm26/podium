"""Where things are. Raw recordings and the MusicXML set are not in this repository: put them in samples/, or point these variables at them."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def _at(var,d): return os.path.join(os.environ.get(var) or ROOT+'samples/'+d,'')
VSCO=_at('PODIUM_VSCO','vsco-2-ce')                                             # github.com/sgossner/VSCO-2-CE
SALAMANDER=_at('PODIUM_SALAMANDER','salamander')                               # the folder that holds A0v1.flac and the rest
MCTL=_at('PODIUM_MCTL','mctl-symphony-dataset/mctl_symphony_dataset')           # github.com/kyuchia/mctl-symphony-dataset
