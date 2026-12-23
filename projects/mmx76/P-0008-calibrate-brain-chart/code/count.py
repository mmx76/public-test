import pandas as pd,glob,os,sys
r=sys.argv[1]; o=[]
a=pd.read_csv(f"{r}/abide1/p.csv"); a=a[a.DX_GROUP==2]
for s,n in a.groupby("SITE_ID").SUB_ID.nunique().items(): o.append(("ABIDE1",s,n))
for f in sorted(glob.glob(f"{r}/abide2/*.tsv")):
    d=pd.read_csv(f,sep="\t",encoding="latin1"); d.columns=[c.strip().lower() for c in d.columns]
    d=d[d.dx_group==2]; o.append(("ABIDE2",os.path.basename(f)[8:-4],d.participant_id.nunique()))
for f in sorted(glob.glob(f"{r}/corr/*.tsv")):
    d=pd.read_csv(f,sep="\t",encoding="latin1"); o.append(("CoRR",os.path.basename(f)[:-4],d.iloc[:,0].nunique()))
t=pd.DataFrame(o,columns=["study","site","n"]); print(t.groupby("study").n.agg(["sum","size"]))
print(t.sort_values("n",ascending=False).head(40).to_string(index=False))
for m in (50,60,80,120): print(m,(t.n>=m).groupby(t.study).sum().to_dict())
