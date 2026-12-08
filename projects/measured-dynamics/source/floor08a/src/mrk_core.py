from __future__ import annotations
import math, hashlib
from dataclasses import dataclass, asdict
from typing import Iterable
import numpy as np
from sklearn.linear_model import Ridge

EPS=1e-12
OPS_ORDER=('PORT','REFINE','EXTEND','BRANCH','CYCLE')


def rmse(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    return float(np.sqrt(np.mean((a-b)**2)))

def nrmse(a,b):
    a=np.asarray(a,float); return rmse(a,b)/(float(np.std(a))+EPS)

def r2(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    return float(1-np.sum((a-b)**2)/(np.sum((a-np.mean(a))**2)+EPS))

@dataclass
class Model:
    ops: tuple[str,...]
    p_short:int
    p_long:int
    delay:int
    ridge_alpha:float
    cycle_alpha:float
    feature_variant:dict[str,str]
    coef:list[float]
    intercept:float
    feature_mean:list[float]
    feature_std:list[float]
    u_mean:float
    u_std:float
    y_mean:float
    y_std:float
    thresholds:dict[str,float]
    random_matrix:list[list[float]]
    seed:int

    @property
    def p(self): return self.p_long if 'EXTEND' in self.ops else self.p_short


def _cycle_states(u,y,alpha,variant='proper'):
    n=len(y)
    states=[np.zeros(n) for _ in range(6)]
    last_sign=0.0
    pars=[(0.20,0.20),(0.50,0.10),(0.10,0.50)]
    for t in range(1,n):
        du=u[t]-u[t-1]; dy=y[t]-y[t-1]; sign=np.sign(dy)
        if variant=='proper':
            for j,(beta,gamma) in enumerate(pars):
                z=states[j][t-1]
                dz=dy-beta*abs(dy)*z-gamma*dy*abs(z)
                states[j][t]=np.clip(z+dz,-6.0,6.0)
            states[3][t]=alpha*states[3][t-1]+(1-alpha)*sign
            states[4][t]=alpha*states[4][t-1]+(1-alpha)*(u[t-1]*dy-y[t-1]*du)
            reversal=1.0 if sign!=0 and last_sign!=0 and sign!=last_sign else 0.0
            states[5][t]=alpha*states[5][t-1]+(1-alpha)*reversal
        else:
            # matched-size, non-oriented / exact-gradient controls
            vals=[abs(dy),dy*dy,abs(du),u[t-1]*dy+y[t-1]*du,abs(sign),abs(du*dy)]
            for j,val in enumerate(vals): states[j][t]=alpha*states[j][t-1]+(1-alpha)*val
        if sign!=0: last_sign=sign
    return tuple(states)


def _local_linear(yl,ul):
    return np.concatenate(([1.0],yl,ul))


def _feature_vector(t,u,y,ops,p,delay,thr,variants,rand_mat,cycle_states=None):
    yl=np.array([y[t-i] for i in range(1,p+1)],float)
    if 'PORT' in ops:
        ul=np.array([u[max(0,t-delay-i)] for i in range(p)],float)
    else:
        ul=np.empty(0)
    feats=[1.0,*yl.tolist(),*ul.tolist()]
    if 'REFINE' in ops:
        k=min(4,p); ku=min(3,len(ul))
        base=np.r_[yl[:k],ul[:ku]]
        if variants.get('REFINE','proper')=='proper':
            feats += (yl[:k]**2).tolist()+ (yl[:k]**3).tolist()
            if ku:
                feats += (ul[:ku]**2).tolist()
                feats += (yl[:min(2,k),None]*ul[None,:min(2,ku)]).ravel().tolist()
        else:
            R=np.asarray(rand_mat,float)
            z=R@base if R.size else np.zeros(12)
            feats += np.sin(z).tolist()+np.cos(z).tolist()
    if 'BRANCH' in ops:
        y1=yl[0]; dy=yl[0]-yl[1] if p>1 else 0.0
        u1=ul[0] if len(ul) else 0.0
        du=ul[0]-ul[1] if len(ul)>1 else 0.0
        if variants.get('BRANCH','proper')=='proper':
            yh=max(0.0,y1-thr['y_hi']); ylw=max(0.0,thr['y_lo']-y1)
            uh=max(0.0,u1-thr['u_hi']); ulw=max(0.0,thr['u_lo']-u1)
        else:
            yh=max(0.0,y1-thr['y_mid_hi']); ylw=max(0.0,thr['y_mid_lo']-y1)
            uh=max(0.0,u1-thr['u_mid_hi']); ulw=max(0.0,thr['u_mid_lo']-u1)
        # orientation-gated hinge; same feature count in proper/control
        feats += [yh,ylw,uh,ulw,yh*np.sign(dy),ylw*np.sign(dy),uh*np.sign(du),ulw*np.sign(du)]
    if 'CYCLE' in ops:
        if cycle_states is None: raise ValueError('cycle states missing')
        cs=cycle_states
        vals=[c[t-1] for c in cs]
        feats += vals + [yl[0]*vals[0],yl[0]*vals[1],yl[0]*vals[4]]
    return np.asarray(feats,float)


def fit_model(u,y,ops,*,p_short=4,p_long=12,delay=0,ridge_alpha=1e-3,cycle_alpha=.98,
              variants=None,seed=20260804,max_rows=60000):
    u=np.asarray(u,float); y=np.asarray(y,float); variants=dict(variants or {})
    um=float(np.mean(u)); us=float(np.std(u)+EPS); ym=float(np.mean(y)); ys=float(np.std(y)+EPS)
    un=(u-um)/us; yn=(y-ym)/ys
    p=p_long if 'EXTEND' in ops else p_short
    thr={
        'y_hi':float(np.quantile(yn,.90)),'y_lo':float(np.quantile(yn,.10)),
        'u_hi':float(np.quantile(un,.90)),'u_lo':float(np.quantile(un,.10)),
        'y_mid_hi':float(np.quantile(yn,.60)),'y_mid_lo':float(np.quantile(yn,.40)),
        'u_mid_hi':float(np.quantile(un,.60)),'u_mid_lo':float(np.quantile(un,.40)),
    }
    rng=np.random.default_rng(seed)
    base_dim=min(4,p)+(min(3,p) if 'PORT' in ops else 0)
    rand_mat=rng.normal(size=(12,max(base_dim,1)))/math.sqrt(max(base_dim,1))
    cycle_variant=variants.get('CYCLE','proper')
    cyc=_cycle_states(un,yn,cycle_alpha,cycle_variant) if 'CYCLE' in ops else None
    start=max(p+delay,2)
    idx=np.arange(start,len(y))
    if max_rows and len(idx)>max_rows:
        idx=np.linspace(start,len(y)-1,max_rows,dtype=int)
    X=np.vstack([_feature_vector(t,un,yn,ops,p,delay,thr,variants,rand_mat,cyc) for t in idx])
    target=yn[idx]
    fm=X.mean(0); fs=X.std(0); fs[fs<1e-10]=1
    reg=Ridge(alpha=ridge_alpha,fit_intercept=True).fit((X-fm)/fs,target)
    return Model(tuple(ops),p_short,p_long,delay,ridge_alpha,cycle_alpha,variants,
                 reg.coef_.tolist(),float(reg.intercept_),fm.tolist(),fs.tolist(),um,us,ym,ys,thr,rand_mat.tolist(),seed)


def simulate(model,u,y_init,n_init=50,guard=20.0):
    u=np.asarray(u,float); y_init=np.asarray(y_init,float)
    un=(u-model.u_mean)/model.u_std
    yn=np.zeros(len(u),float)
    n_init=min(n_init,len(u)); yn[:n_init]=(y_init[:n_init]-model.y_mean)/model.y_std
    p=model.p
    rand_mat=np.asarray(model.random_matrix,float)
    fm=np.asarray(model.feature_mean); fs=np.asarray(model.feature_std); coef=np.asarray(model.coef)
    cyc_variant=model.feature_variant.get('CYCLE','proper')
    cs=[np.zeros(len(u)) for _ in range(6)]; last_sign=0.0
    pars=[(0.20,0.20),(0.50,0.10),(0.10,0.50)]
    if 'CYCLE' in model.ops:
        for t in range(1,n_init):
            du=un[t]-un[t-1]; dy=yn[t]-yn[t-1]; sign=np.sign(dy)
            a=model.cycle_alpha
            if cyc_variant=='proper':
                for j,(beta,gamma) in enumerate(pars):
                    z=cs[j][t-1]; cs[j][t]=np.clip(z+dy-beta*abs(dy)*z-gamma*dy*abs(z),-6.0,6.0)
                cs[3][t]=a*cs[3][t-1]+(1-a)*sign
                cs[4][t]=a*cs[4][t-1]+(1-a)*(un[t-1]*dy-yn[t-1]*du)
                rev=1.0 if sign!=0 and last_sign!=0 and sign!=last_sign else 0.0
                cs[5][t]=a*cs[5][t-1]+(1-a)*rev
            else:
                vals=[abs(dy),dy*dy,abs(du),un[t-1]*dy+yn[t-1]*du,abs(sign),abs(du*dy)]
                for j,val in enumerate(vals): cs[j][t]=a*cs[j][t-1]+(1-a)*val
            if sign!=0: last_sign=sign
    clipped=0
    start=max(n_init,p+model.delay,2)
    # fill between n_init and start with last known value if needed
    for t in range(n_init,start): yn[t]=yn[n_init-1]
    for t in range(start,len(u)):
        cyc=tuple(cs) if 'CYCLE' in model.ops else None
        f=_feature_vector(t,un,yn,model.ops,p,model.delay,model.thresholds,model.feature_variant,rand_mat,cyc)
        val=float(((f-fm)/fs)@coef+model.intercept)
        if not np.isfinite(val): val=yn[t-1]
        if abs(val)>guard:
            clipped+=1; val=float(np.clip(val,-guard,guard))
        yn[t]=val
        if 'CYCLE' in model.ops:
            du=un[t]-un[t-1]; dy=yn[t]-yn[t-1]; sign=np.sign(dy)
            a=model.cycle_alpha
            if cyc_variant=='proper':
                for j,(beta,gamma) in enumerate(pars):
                    z=cs[j][t-1]; cs[j][t]=np.clip(z+dy-beta*abs(dy)*z-gamma*dy*abs(z),-6.0,6.0)
                cs[3][t]=a*cs[3][t-1]+(1-a)*sign
                cs[4][t]=a*cs[4][t-1]+(1-a)*(un[t-1]*dy-yn[t-1]*du)
                rev=1.0 if sign!=0 and last_sign!=0 and sign!=last_sign else 0.0
                cs[5][t]=a*cs[5][t-1]+(1-a)*rev
            else:
                vals=[abs(dy),dy*dy,abs(du),un[t-1]*dy+yn[t-1]*du,abs(sign),abs(du*dy)]
                for j,val in enumerate(vals): cs[j][t]=a*cs[j][t-1]+(1-a)*val
            if sign!=0: last_sign=sign
    return yn*model.y_std+model.y_mean, clipped/max(1,len(u)-start)


def make_windows(n,length,count,n_init=50):
    if n<=length: return [(0,n)]
    starts=np.linspace(0,n-length,count,dtype=int)
    return [(int(s),int(s+length)) for s in starts]


def evaluate_model(model,u,y,windows,n_init=50):
    rows=[]
    for a,b in windows:
        pred,clip=simulate(model,u[a:b],y[a:b],n_init=n_init)
        st=max(n_init,model.p+model.delay,2)
        rows.append({'start':a,'end':b,'nrmse':nrmse(y[a+st:b],pred[st:]),'rmse':rmse(y[a+st:b],pred[st:]),'r2':r2(y[a+st:b],pred[st:]),'clip_rate':clip})
    return rows


def candidate_variants(op):
    if op in ('PORT','REFINE','BRANCH','CYCLE'):
        return ({}, {op:'control'})
    return ({},{})


def shifted_input(u):
    u=np.asarray(u); k=max(1,len(u)//2); return np.roll(u,k)


def tune_candidate(train_u,train_y,val_u,val_y,current_ops,candidate,protocol,windows):
    ops=tuple(list(current_ops)+[candidate])
    proper_best=None; control_best=None
    for delay in protocol['delay_grid'] if 'PORT' in ops else [0]:
      for alpha in protocol['ridge_grid']:
       for ca in protocol['cycle_alpha_grid'] if 'CYCLE' in ops else [protocol['cycle_alpha_grid'][0]]:
        # proper
        m=fit_model(train_u,train_y,ops,p_short=protocol['p_short'],p_long=protocol['p_long'],delay=delay,ridge_alpha=alpha,cycle_alpha=ca,seed=protocol['seed'],max_rows=protocol.get('max_rows',20000))
        rows=evaluate_model(m,val_u,val_y,windows,protocol['n_init'])
        score=float(np.median([r['nrmse'] for r in rows])); clip=max(r['clip_rate'] for r in rows)
        rec={'model':m,'rows':rows,'score':score,'clip':clip,'delay':delay,'alpha':alpha,'cycle_alpha':ca}
        if proper_best is None or score<proper_best['score']: proper_best=rec
        # control
        if candidate in ('PORT','REFINE','BRANCH','CYCLE'):
            variants={candidate:'control'}
            tu=train_u; vu=val_u
            if candidate=='PORT': tu=shifted_input(train_u); vu=shifted_input(val_u)
            mc=fit_model(tu,train_y,ops,p_short=protocol['p_short'],p_long=protocol['p_long'],delay=delay,ridge_alpha=alpha,cycle_alpha=ca,variants=variants,seed=protocol['seed'],max_rows=protocol.get('max_rows',20000))
            rc=evaluate_model(mc,vu,val_y,windows,protocol['n_init'])
            sc=float(np.median([r['nrmse'] for r in rc])); clipc=max(r['clip_rate'] for r in rc)
            crec={'model':mc,'rows':rc,'score':sc,'clip':clipc,'delay':delay,'alpha':alpha,'cycle_alpha':ca}
            if control_best is None or sc<control_best['score']: control_best=crec
    return proper_best,control_best


def tune_current(train_u,train_y,val_u,val_y,ops,protocol,windows):
    best=None
    for delay in protocol['delay_grid'] if 'PORT' in ops else [0]:
      for alpha in protocol['ridge_grid']:
       for ca in protocol['cycle_alpha_grid'] if 'CYCLE' in ops else [protocol['cycle_alpha_grid'][0]]:
        m=fit_model(train_u,train_y,ops,p_short=protocol['p_short'],p_long=protocol['p_long'],delay=delay,ridge_alpha=alpha,cycle_alpha=ca,seed=protocol['seed'],max_rows=protocol.get('max_rows',20000))
        rows=evaluate_model(m,val_u,val_y,windows,protocol['n_init'])
        score=float(np.median([r['nrmse'] for r in rows])); clip=max(r['clip_rate'] for r in rows)
        rec={'model':m,'rows':rows,'score':score,'clip':clip,'delay':delay,'alpha':alpha,'cycle_alpha':ca}
        if best is None or score<best['score']: best=rec
    return best


def allowed_candidate(current,c):
    if c in current: return False
    if c=='BRANCH' and 'PORT' not in current: return False
    if c=='CYCLE' and 'PORT' not in current: return False
    return True


def discover_chain(train_u,train_y,val_u,val_y,protocol,windows):
    current=[]; current_best=tune_current(train_u,train_y,val_u,val_y,tuple(current),protocol,windows)
    trace=[]
    for step in range(protocol['max_operations']):
        cand_rows=[]
        for c in OPS_ORDER:
            if not allowed_candidate(current,c): continue
            proper,control=tune_candidate(train_u,train_y,val_u,val_y,tuple(current),c,protocol,windows)
            rel_gain=(current_best['score']-proper['score'])/(current_best['score']+EPS)
            control_gain=(control['score']-proper['score'])/(control['score']+EPS) if control else float('nan')
            wins=sum(pr['nrmse']<cr['nrmse'] for pr,cr in zip(proper['rows'],current_best['rows']))/len(windows)
            control_wins=sum(pr['nrmse']<cr['nrmse'] for pr,cr in zip(proper['rows'],control['rows']))/len(windows) if control else 1.0
            passes=(rel_gain>=protocol['min_relative_gain'] and wins>=protocol['min_window_win_rate'] and proper['clip']<=protocol['max_clip_rate'])
            if control:
                passes=passes and control_gain>=protocol['min_control_gain'] and control_wins>=protocol['min_control_win_rate']
            cand_rows.append({'operation':c,'proper':proper,'control':control,'relative_gain':rel_gain,'control_gain':control_gain,'window_win_rate':wins,'control_win_rate':control_wins,'passes':bool(passes)})
        passing=[r for r in cand_rows if r['passes']]
        trace.append({'step':step,'current_ops':tuple(current),'current_score':current_best['score'],'candidates':cand_rows})
        if not passing: break
        passing.sort(key=lambda r:(-r['relative_gain'], OPS_ORDER.index(r['operation'])))
        win=passing[0]
        current.append(win['operation']); current_best=win['proper']
    return {'ops':tuple(current),'best':current_best,'trace':trace}
