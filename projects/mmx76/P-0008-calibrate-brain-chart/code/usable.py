import pandas as pd,glob,os,sys
r=sys.argv[1]; n={}
a=pd.read_csv(f"{r}/abide1/p.csv"); a=a[a.DX_GROUP==2]; n.update({("A1",s):v for s,v in a.groupby("SITE_ID").SUB_ID.nunique().items()})
for f in glob.glob(f"{r}/abide2/*.tsv"):
    d=pd.read_csv(f,sep="\t",encoding="latin1"); d.columns=[c.strip().lower() for c in d.columns]; n[("A2",os.path.basename(f))]=d[d.dx_group==2].participant_id.nunique()
for f in glob.glob(f"{r}/corr/*.tsv"): n[("Co",os.path.basename(f))]=pd.read_csv(f,sep="\t",encoding="latin1").iloc[:,0].nunique()
base=dict(n); base.update({("IXI","Guys"):311,("IXI","HH"):181,("IXI","IOP"):74,("NPC",""):64,("RBP",""):41})
sh=3984/5330
# low: GSP 3 usable large, MPI 1, NAR 1; high: GSP 5x314, MPI 2x141, NAR 3x96, Localizer 2x38
lo={**base,**{("GSP",i):v for i,v in enumerate((900,500,170))},("MPI",0):260,("NAR",0):180,("NAR",1):60}
hi={**base,**{("GSP",i):314 for i in range(5)},**{("MPI",i):141 for i in range(2)},**{("NAR",i):96 for i in range(3)},**{("Loc",i):38 for i in range(2)}}
for need in (20,70,100,140,219):
    print(need,[sum(v*sh>=need for v in d.values()) for d in (base,lo,hi)])
