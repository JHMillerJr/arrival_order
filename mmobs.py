#> name: mmobs.py
#> author: John Miller Jr
#> descrp: lens observables for mismatch quads

""" #> IMPORTS =======================
================================== """

#> standard imports
import os
import numpy as np
import pandas as pd

#> modules
from modules.units import u; u=u()


""" #> LOADING DATA ==================
================================== """

#> loads data
def load_data(dirPath, **kwargs):
    
    #> imports
    import glob
    import order
    import modules.parse as parse
    import modules.error as error
    import modules.geometry as geometry
    
    #> unpacking kwargs
    observables = kwargs.get('observables', ['t12', 't23', 't34', 'd2/d1', 'd3/d1', 'd4/d1', 'dt23'])
    keys        = kwargs.get('keys', [])
    verbose     = kwargs.get('verbose', False)
    
    #> bin folder --> data folder
    if len(glob.glob(os.path.join(dirPath, '*.npy'))) == 0:
        subDirs = sorted(d for d in glob.glob(os.path.join(dirPath, '*')) if os.path.isdir(d))
        if len(subDirs) != 1: error.phrase(f'{dirPath} should hold one data folder, found {len(subDirs)}')
        dirPath = subDirs[0]
    
    #> loading data
    data = parse.load(dirPath, verbose=verbose)
    
    print(data.keys())
    
    #> keeping quads
    quad = (np.asarray(data['nims']) == 5)
    ims  = data['images'][quad][:,:5]
    srcs = data['srcs'][quad]
    
    #> morphological order
    mims = order.morph_order(ims)
    
    #> observables
    obs = geometry.quad_obs(mims, observables)
    df  = pd.DataFrame(obs, columns=observables)
    
    #> sources
    df['xs'] = srcs[:,0]
    df['ys'] = srcs[:,1]
    
    #> additional keys
    for key in keys: 
        df[key] = data[key][quad]
    
    #> checking for nans
    if df.isna().any().any(): error.phrase(f'NAN found while trying to load {dirPath}!')
    
    return df, data

""" #> MAIN FUNCTION =================
================================== """


""" #> MAIN FUNCTION =================
================================== """

#> main function
if __name__ == '__main__':
    
    #> name
    print('> '+os.path.basename(__file__))
    
    #> files
    dataDir = '../arrival_order/data/increment_q0.7/'
    name    = 'both_axisrat/26112916583202_bin08_0.7'
    mockFile = dataDir + name
    
