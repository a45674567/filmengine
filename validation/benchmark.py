import time,resource,platform
import numpy as np
from prototype.engine import render
p=dict(np.load('prototype/example_profile.npz'))
im=np.broadcast_to(np.geomspace(.125,8,3840)[None,:,None],(2160,3840,3))
print(platform.platform(),platform.python_version(),np.__version__,flush=True)
for i in range(4):
    start=time.perf_counter()
    out=render(im,p,seed=i)
    dt=time.perf_counter()-start
    print('warmup' if i==0 else 'run',i,'seconds',round(dt,4),'max RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'mean',out.mean(),flush=True)
    del out
