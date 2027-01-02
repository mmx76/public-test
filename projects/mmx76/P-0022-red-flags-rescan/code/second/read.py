import tarfile, glob, os, re, sys, numpy as np, pandas as pd, pickle
B=os.environ['SECOND']+'/'
seg=['Thalamus','Caudate','Putamen','Pallidum','Hippocampus','Amygdala','Accumbens-area','Lateral-Ventricle']
rows=[]
for f in sorted(glob.glob(B+'stats/*.tar.gz')):
    sub,ses=re.match(r'(sub-\d+)_ses-(\d)_',os.path.basename(f)).groups(); r=dict(sub=sub,ses=int(ses))
    with tarfile.open(f) as t:
        for mem in t.getmembers():
            b=os.path.basename(mem.name)
            if b in('lh.aparc.stats','rh.aparc.stats','aseg.stats'):
                txt=t.extractfile(mem).read().decode()
                assert f'{sub}_ses-{ses}' in txt, f
                for l in txt.splitlines():
                    p=l.split()
                    if b=='aseg.stats':
                        if l.startswith('# Measure') and p[2] in('lhSurfaceHoles,','rhSurfaceHoles,','EstimatedTotalIntraCranialVol,'):
                            r[p[2][:-1]]=float(l.split(',')[-2])
                        elif p and p[0]!='#' and re.sub('^(Left|Right)-','',p[4]) in seg: r['vol_'+p[4]]=float(p[3])
                    elif p and p[0][0]!='#': r[f'area_{b[:2]}_{p[0]}']=float(p[2]); r[f'thick_{b[:2]}_{p[0]}']=float(p[4])
    rows.append(r)
d=pd.DataFrame(rows); P=pd.read_csv(B+'participants.tsv',sep='\t').rename(columns={'participant_id':'sub'})
d=d.merge(P[['sub','sex','age','scanner_ses-1','scanner_ses-2']],on='sub',how='left')
d['scanner']=np.where(d.ses==1,d['scanner_ses-1'],d['scanner_ses-2'])
d['Q']=((2-2*d.lhSurfaceHoles)+(2-2*d.rhSurfaceHoles))/2
d['poor']=False
for s,g in d.groupby('scanner'):
    med=g.Q.median(); mad=(g.Q-med).abs().median(); cut=med-3*1.4826*mad
    d.loc[g.index,'poor']=g.Q<cut; print(s,len(g),med,round(cut,1),int((g.Q<cut).sum()))
d.to_pickle(B+'work/scans.pkl')
for k in('thick_','area_','vol_'):
    c=[x for x in d if x.startswith(k)]; X=d[c]; print(k,len(c),'nan',int(X.isna().sum().sum()),'zero',int((X==0).sum().sum()))
bad=set(d.loc[d.poor,'sub']); k=d.drop_duplicates('sub'); k=k[~k['sub'].isin(bad)]
print(len(bad),len(k)); print(k.apply(lambda r:''.join(sorted(r['scanner_ses-1']+r['scanner_ses-2'])),axis=1).value_counts())
print(d[['age','EstimatedTotalIntraCranialVol','lhSurfaceHoles','rhSurfaceHoles']].describe(), d.sex.value_counts(dropna=False))
