#> name: mmobs.py
#> author: John Miller Jr
#> descrp: lens observables for mismatch quads

""" #> IMPORTS =======================
================================== """

#> standard imports
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

#> modules
import plot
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


""" #> LENS OBS MASKS ================
================================== """

#> applying criteria
def getCriteria(df):
    
    #> cross / cusp
    df['dt1'] = (df['t12'] - df['t34'])
    
    #> fold / cusp
    df['dt2_t12'] = (df['t12'] - 2 * df['t23'])
    df['dt2_t34'] = (df['t34'] - 2 * df['t23'])
    
    return df

#> applys masks 
def applyMasks(df):
    
    #> gets criteria
    df = getCriteria(df)
    
    # cross_mask = ( (df['dt1'].abs() <= 20.0) & (df['dt2_t12'].abs() <= 20.0) )
    # fold_mask  = ( (df['dt1'].abs() <= 1000.0) & (df['dt2_t12'].abs() >= 30.0) )
    # major_cusp_mask = ( (df['t12'] < 120.0))
    # minor_cusp_mask = ( (df['t34'] < 120.0))

    #> gets masks
    lim_dt1 = 40.0
    lim_dt2_t1 = 30.0
    lim_dt2_t2 = 50.0
    masks = {'F':  (df['t23'] < 50.0) & (df['dt2_t12'].abs() > lim_dt2_t1) & (df['dt2_t34'].abs() > lim_dt2_t1),
             'EC': (df['t23'] > 65.0),
             #'A' : (df['t23'] > 65.0) & (df['t23'] < 70.0),
             'CM': (df['dt1'].abs() >= lim_dt1) & (df['dt2_t12'].abs() <= lim_dt2_t1) & (df['dt2_t34'].abs() >= lim_dt2_t2),
             'Cm': (df['dt1'].abs() >= lim_dt1) & (df['dt2_t34'].abs() <= lim_dt2_t1) & (df['dt2_t12'].abs() >= lim_dt2_t2),}
    
    #> initializes list of configs
    df['algo_list'] = [[] for _ in range(len(df))]

    #> applys masks
    for label, mask in masks.items():
        df.loc[mask, 'algo_list'] = df.loc[mask, 'algo_list'].apply(lambda x: x + [label])

    #> combine list to single type string
    df['algo'] = df['algo_list'].apply(lambda x: '/'.join(x) if len(x) > 0 else 'A')

    return df

""" #> ANALYZING MOCKS ===============
================================== """

#> returns the lensing observables of mock mismatches
def mock_mmObs(mockFile):
    
    #> loading data
    df, data = load_data(mockFile, keys=['order_match'])
    
    #> getting & applying critera
    df = applyMasks(df)
    
    #> declarations
    key1 = 'dt2_t12'
    key2 = 'dt2_t34'
    
    #> initializing plot
    fig, ax = plt.subplots(1,1, figsize=(6,6))
    plot.styleAx(ax, xlabel=key1, ylabel=key2)
    
    
    
    return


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
    
    #> measuring lens obs of mock mm
    mock_mmObs(mockFile)
    
    # end
# thank