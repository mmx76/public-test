from re_lib import *
import sys
def show(nm,lim,T,o,sgn):
    print(nm,'| borrowed limit',round(sgn*lim,4),'|',{k:round(v,4) for k,v in o.items()})
    for r in RULES: print('   %-10s sick %.4f (mcse %.4f) healthy %.4f tests/100 %.3f meanlimit %.3f'%(r,T[r][0],T[r][4],T[r][1],T[r][2],sgn*T[r][3]))
for nm,fn,main,late,sgn in [('diabetes',diabetes,'EF','GHI',1),('iron',iron,'EF','I',-1)]:
    log=[]; ref=pool(fn,'D',log=log); new=pool(fn,main,log=log); lat=pool(fn,late,log=log); print(pd.DataFrame(log))
    for a,d in (('2005-06',ref),('main',new),('later',lat)):
        h=d[~d.sick]; print(nm,a,'n',len(d),'sick',d.sick.sum(),'followup+',d.fu.sum(),'wtd prev %.4f'%np.average(d.sick,weights=d.w),'wtd fu|sick %.4f'%np.average(d.fu[d.sick],weights=d.w[d.sick]),
          'raw wtd 97.5 healthy',sgn*wq(h.x.values,h.w.values), 'by cycle',d.groupby('c').sick.agg(['size','sum']).to_dict('index'))
    jr,jn,jl=jitter(ref,101),jitter(new,102),jitter(lat,103)
    show('MAIN '+nm,*study(jr,jn,jr.w.values,jn.w.values,2000,np.random.default_rng(1)),sgn)
    show('LATER '+nm,*study(jr,jl,jr.w.values,jl.w.values,2000,np.random.default_rng(2)),sgn)
