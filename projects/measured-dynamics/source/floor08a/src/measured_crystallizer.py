
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List, Mapping, Sequence, Tuple
import numpy as np

from .measured_data import WindowEnvironment, SequenceData
from .ring_foliation import (
    apply_projection_residual, build_floors, fit_linear_projection, relational_lift
)

def ridge_fit(x: np.ndarray, y: np.ndarray, ridge: float) -> np.ndarray:
    xb=np.column_stack([np.ones(len(x)),x])
    reg=np.eye(xb.shape[1]); reg[0,0]=0.0
    return np.linalg.solve(xb.T@xb+float(ridge)*reg,xb.T@y)

def ridge_predict(x: np.ndarray, coef: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(x)),x])@coef

def nrmse(y: np.ndarray, yhat: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y-yhat)**2))/(np.std(y)+1e-12))

def rmse(y: np.ndarray, yhat: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y-yhat)**2)))

def relative_gain(base: float, aug: float) -> float:
    return float((base-aug)/(base+1e-15))

def abs_cosine(a: np.ndarray,b: np.ndarray) -> float:
    return float(abs(np.dot(a,b))/((np.linalg.norm(a)*np.linalg.norm(b))+1e-15))

def _orthogonal_random(rng: np.random.Generator,n: int,against: np.ndarray) -> np.ndarray:
    q=rng.normal(size=n)
    if against.size:
        q=q-against@(against.T@q)
    q/=np.linalg.norm(q)+1e-15
    return q

def topology_destroyed_depth(seed: np.ndarray,depth: int,perm: Sequence[int]) -> np.ndarray:
    p=np.asarray(perm,int); inv=np.argsort(p)
    z=np.asarray(seed,float)
    for _ in range(int(depth)):
        z=relational_lift(z[:,p])[:,inv]
    return z

@dataclass
class RankFit:
    projection: np.ndarray
    directions: np.ndarray
    singular_values: np.ndarray
    coefficients: List[np.ndarray]

def fit_rank_path(
    x: np.ndarray,y: np.ndarray,z: np.ndarray,w: np.ndarray,
    max_rank: int,ridge: float,residual_ridge: float
) -> RankFit:
    base_coef=ridge_fit(x,y,ridge)
    residual=y-ridge_predict(x,base_coef)
    projection=fit_linear_projection(w,z,residual_ridge)
    zp=apply_projection_residual(w,z,projection)
    cross=zp.T@residual/float(len(x))
    u,s,_=np.linalg.svd(cross,full_matrices=False)
    rmax=min(int(max_rank),u.shape[1])
    dirs=u[:,:rmax]
    coefs=[base_coef]
    for r in range(1,rmax+1):
        coefs.append(ridge_fit(np.column_stack([x,zp@dirs[:,:r]]),y,ridge))
    return RankFit(projection,dirs,s,coefs)

def evaluate_rank_path(
    fit: RankFit,x: np.ndarray,y: np.ndarray,z: np.ndarray,w: np.ndarray
) -> Tuple[List[float],List[float]]:
    zp=apply_projection_residual(w,z,fit.projection)
    losses=[]
    for r,coef in enumerate(fit.coefficients):
        feat=x if r==0 else np.column_stack([x,zp@fit.directions[:,:r]])
        losses.append(nrmse(y,ridge_predict(feat,coef)))
    marginal=[relative_gain(losses[i-1],losses[i]) for i in range(1,len(losses))]
    return losses,marginal

@dataclass
class AxisCertificate:
    axis_index: int
    median_gain: float
    min_environment_gain: float
    environment_gains: List[float]
    selection_frequency: float
    direction_stability: float
    orbit_readback: float
    random_q95_gain: float
    mdl_threshold: float
    status: str

@dataclass
class DepthStage:
    depth: int
    rank: int
    status: str
    base_feature_count: int
    projection: np.ndarray
    directions: np.ndarray
    singular_values: np.ndarray
    base_coef: np.ndarray
    full_coef: np.ndarray
    leave_one_axis_coefs: List[np.ndarray]
    random_replacement_directions: List[List[np.ndarray]]
    random_replacement_coefs: List[List[np.ndarray]]
    topology_projection: np.ndarray
    topology_directions: np.ndarray
    topology_coef: np.ndarray
    axis_certificates: List[AxisCertificate]
    development_floor_gain: float
    development_topology_gain: float
    contextual: bool
    emitted: bool

@dataclass
class HoldoutAxisWitness:
    axis_index: int
    full_loss: float
    ablated_loss: float
    marginal_gain: float
    random_q95_gain: float
    status: str

@dataclass
class HoldoutDepthResult:
    dataset: str
    depth: int
    rank: int
    stage_status: str
    base_loss: float
    full_loss: float
    floor_gain: float
    topology_loss: float
    topology_gain: float
    axis_witnesses: List[HoldoutAxisWitness]

@dataclass
class DiscoveryResult:
    system: str
    global_ranks: List[int]
    contextual_depths: List[int]
    scanned_depths: int
    stages: List[DepthStage]
    stop_reason: str

    def to_jsonable(self) -> dict:
        def cv(v):
            if isinstance(v,np.ndarray): return v.tolist()
            if isinstance(v,np.generic): return v.item()
            if isinstance(v,list): return [cv(x) for x in v]
            if isinstance(v,dict): return {str(k):cv(x) for k,x in v.items()}
            if hasattr(v,"__dataclass_fields__"): return {k:cv(x) for k,x in asdict(v).items()}
            return v
        return cv(self)

class MeasuredCrystallizer:
    def __init__(self,config: Mapping[str,object],seed: int=20260808):
        self.cfg=config
        self.p=config["constructor"]
        self.seed=int(seed)

    @staticmethod
    def _stack(m: Mapping[int,np.ndarray],keys: Sequence[int]) -> np.ndarray:
        return np.vstack([m[int(e)] for e in keys])

    def _maps(
        self,envs: Mapping[int,WindowEnvironment],depth: int,
        extra_base: Mapping[int,np.ndarray] | None=None,
        topology: bool=False,
    ) -> Tuple[Dict[int,np.ndarray],Dict[int,np.ndarray],Dict[int,np.ndarray],Dict[int,np.ndarray]]:
        x={};y={};z={};w={}
        perm=self.p["fixed_topology_permutation"]
        for e,env in envs.items():
            xb=env.base if extra_base is None or extra_base.get(e) is None else np.column_stack([env.base,extra_base[e]])
            x[e]=xb; y[e]=env.target
            z[e]=topology_destroyed_depth(env.floors[0],depth,perm) if topology else env.floors[depth]
            w[e]=np.column_stack([xb]+env.floors[:depth])
        return x,y,z,w

    def _canonical(
        self,x: Mapping[int,np.ndarray],y: Mapping[int,np.ndarray],
        z: Mapping[int,np.ndarray],w: Mapping[int,np.ndarray],
    ) -> RankFit:
        keys=sorted(x)
        return fit_rank_path(
            self._stack(x,keys),self._stack(y,keys),self._stack(z,keys),self._stack(w,keys),
            int(self.p["max_axes_per_depth"]),float(self.p["ridge"]),float(self.p["residual_ridge"])
        )

    def _sample_groups(self,env: WindowEnvironment,rng: np.random.Generator) -> np.ndarray:
        groups=np.unique(env.group_ids)
        take=max(1,int(np.ceil(float(self.p["subsample_fraction"])*len(groups))))
        chosen=rng.choice(groups,size=take,replace=False if take<=len(groups) else True)
        return np.flatnonzero(np.isin(env.group_ids,chosen))

    def _crossfit(
        self,envs: Mapping[int,WindowEnvironment],depth: int,canonical: RankFit,
        extra_base: Mapping[int,np.ndarray] | None=None,
    ) -> Tuple[np.ndarray,np.ndarray]:
        keys=sorted(envs)
        bcount=int(self.p["stability_resamples"])
        maxr=canonical.directions.shape[1]
        gains=np.full((len(keys),bcount,maxr),np.nan)
        cos=np.full_like(gains,np.nan)
        x,y,z,w=self._maps(envs,depth,extra_base)
        for io,outer in enumerate(keys):
            train=[e for e in keys if e!=outer]
            for b in range(bcount):
                rng=np.random.default_rng(self.seed+depth*100003+outer*1009+b*97)
                xs=[];ys=[];zs=[];ws=[]
                for e in train:
                    idx=self._sample_groups(envs[e],rng)
                    xs.append(x[e][idx]);ys.append(y[e][idx]);zs.append(z[e][idx]);ws.append(w[e][idx])
                fit=fit_rank_path(
                    np.vstack(xs),np.vstack(ys),np.vstack(zs),np.vstack(ws),maxr,
                    float(self.p["ridge"]),float(self.p["residual_ridge"])
                )
                _,mg=evaluate_rank_path(fit,x[outer],y[outer],z[outer],w[outer])
                for j in range(min(maxr,len(mg))):
                    gains[io,b,j]=mg[j]
                    cos[io,b,j]=abs_cosine(fit.directions[:,j],canonical.directions[:,j])
        return gains,cos

    def _orbit_readback(
        self,envs: Mapping[int,WindowEnvironment],depth: int,canonical: RankFit,
        extra_base: Mapping[int,np.ndarray] | None=None,
    ) -> List[float]:
        keys=sorted(envs)
        x,y,z,w=self._maps(envs,depth,extra_base)
        values=[[] for _ in range(canonical.directions.shape[1])]
        for phase in self.p["orbit_phases"]:
            xs=[];ys=[];zs=[];ws=[]
            for e in keys:
                idx=np.flatnonzero((envs[e].phase_ids % len(self.p["orbit_phases"]))==int(phase))
                if len(idx)<20:
                    continue
                xs.append(x[e][idx]);ys.append(y[e][idx]);zs.append(z[e][idx]);ws.append(w[e][idx])
            if not xs: continue
            fit=fit_rank_path(
                np.vstack(xs),np.vstack(ys),np.vstack(zs),np.vstack(ws),
                canonical.directions.shape[1],float(self.p["ridge"]),float(self.p["residual_ridge"])
            )
            for j in range(canonical.directions.shape[1]):
                values[j].append(abs_cosine(fit.directions[:,j],canonical.directions[:,j]))
        return [float(min(v)) if v else 0.0 for v in values]

    def _random_q95_dev(
        self,envs: Mapping[int,WindowEnvironment],depth: int,axis: int,canonical: RankFit,
        extra_base: Mapping[int,np.ndarray] | None=None,
    ) -> float:
        keys=sorted(envs);x,y,z,w=self._maps(envs,depth,extra_base)
        prev=canonical.directions[:,:axis]
        rng=np.random.default_rng(self.seed+depth*700001+axis*809)
        vals=[]
        for _ in range(int(self.p["random_controls"])):
            q=_orthogonal_random(rng,z[keys[0]].shape[1],prev)
            dirs=np.column_stack([prev,q]) if prev.size else q[:,None]
            envg=[]
            for outer in keys:
                train=[e for e in keys if e!=outer]
                xt=self._stack(x,train);yt=self._stack(y,train);zt=self._stack(z,train);wt=self._stack(w,train)
                proj=fit_linear_projection(wt,zt,float(self.p["residual_ridge"]))
                zpt=apply_projection_residual(wt,zt,proj)
                before=dirs[:,:axis]
                xb=xt if axis==0 else np.column_stack([xt,zpt@before])
                xa=np.column_stack([xt,zpt@dirs])
                cb=ridge_fit(xb,yt,float(self.p["ridge"]));ca=ridge_fit(xa,yt,float(self.p["ridge"]))
                zpo=apply_projection_residual(w[outer],z[outer],proj)
                xbo=x[outer] if axis==0 else np.column_stack([x[outer],zpo@before])
                xao=np.column_stack([x[outer],zpo@dirs])
                lb=nrmse(y[outer],ridge_predict(xbo,cb));la=nrmse(y[outer],ridge_predict(xao,ca))
                envg.append(relative_gain(lb,la))
            vals.append(float(np.median(envg)))
        return float(np.quantile(vals,float(self.p["random_quantile"])))

    def _certificates(
        self,envs: Mapping[int,WindowEnvironment],depth: int,canonical: RankFit,
        extra_base: Mapping[int,np.ndarray] | None=None,
    ) -> List[AxisCertificate]:
        gains,cos=self._crossfit(envs,depth,canonical,extra_base)
        read=self._orbit_readback(envs,depth,canonical,extra_base)
        out=[];prefix=True
        mdl=float(self.p["mdl_threshold"])
        for j in range(canonical.directions.shape[1]):
            envg=[float(np.median(gains[e,:,j])) for e in range(gains.shape[0])]
            med=float(np.median(gains[:,:,j])); mn=float(min(envg))
            stab=float(np.median(cos[:,:,j]))
            selected=(gains[:,:,j]>=mdl)&(cos[:,:,j]>=float(self.p["direction_cosine_min"]))
            freq=float(np.mean(selected))
            rq=self._random_q95_dev(envs,depth,j,canonical,extra_base)
            support=sum(g>=mdl for g in envg)
            status="GLOBAL_AXIS_CANDIDATE"
            if not prefix:
                status="AFTER_REJECTED_PREFIX"
            elif (
                support>=int(self.p["contextual_environment_count_min"])
                and mn<mdl and max(envg)>=float(self.p["contextual_gain_multiplier"])*mdl
                and stab>=float(self.p["contextual_stability_min"])
                and med>=rq+float(self.p["random_margin"])
            ):
                status="CONTEXTUAL_AXIS_CANDIDATE"
            elif mn<mdl:
                status="NO_AXIS"
            elif freq<float(self.p["selection_frequency_min"]):
                status="UNSTABLE_AXIS"
            elif stab<float(self.p["direction_cosine_min"]):
                status="UNSTABLE_DIRECTION"
            elif read[j]<float(self.p["orbit_readback_min"]):
                status="FAILED_ORBIT_READBACK"
            elif med<rq+float(self.p["random_margin"]):
                status="MATCHED_RANDOM_NOT_BEATEN"
            if status!="GLOBAL_AXIS_CANDIDATE":
                prefix=False
            out.append(AxisCertificate(j+1,med,mn,envg,freq,stab,read[j],rq,mdl,status))
        return out

    def _cross_environment_floor_gain(
        self,envs: Mapping[int,WindowEnvironment],depth: int,rank: int,
        extra_base: Mapping[int,np.ndarray] | None=None,topology: bool=False,
    ) -> float:
        keys=sorted(envs);x,y,z,w=self._maps(envs,depth,extra_base,topology)
        gains=[]
        for outer in keys:
            train=[e for e in keys if e!=outer]
            fit=fit_rank_path(
                self._stack(x,train),self._stack(y,train),self._stack(z,train),self._stack(w,train),
                rank,float(self.p["ridge"]),float(self.p["residual_ridge"])
            )
            losses,_=evaluate_rank_path(fit,x[outer],y[outer],z[outer],w[outer])
            gains.append(relative_gain(losses[0],losses[rank]))
        return float(np.median(gains))

    def _freeze_stage(
        self,envs: Mapping[int,WindowEnvironment],depth: int,rank: int,status: str,
        canonical: RankFit,certs: List[AxisCertificate],
        extra_base: Mapping[int,np.ndarray] | None=None,
    ) -> DepthStage:
        keys=sorted(envs);x,y,z,w=self._maps(envs,depth,extra_base)
        xa=self._stack(x,keys);ya=self._stack(y,keys);za=self._stack(z,keys);wa=self._stack(w,keys)
        proj=canonical.projection;dirs=canonical.directions[:,:rank]
        zp=apply_projection_residual(wa,za,proj)
        base_coef=ridge_fit(xa,ya,float(self.p["ridge"]))
        full_coef=ridge_fit(np.column_stack([xa,zp@dirs]),ya,float(self.p["ridge"]))
        loo=[];rdirs=[];rcoefs=[]
        rng=np.random.default_rng(self.seed+depth*900001)
        for j in range(rank):
            keep=[k for k in range(rank) if k!=j]
            xabl=xa if not keep else np.column_stack([xa,zp@dirs[:,keep]])
            loo.append(ridge_fit(xabl,ya,float(self.p["ridge"])))
            jd=[];jc=[];against=dirs[:,keep] if keep else np.empty((dirs.shape[0],0))
            for _ in range(int(self.p["random_controls"])):
                q=_orthogonal_random(rng,dirs.shape[0],against)
                rep=dirs.copy();rep[:,j]=q
                jd.append(rep)
                jc.append(ridge_fit(np.column_stack([xa,zp@rep]),ya,float(self.p["ridge"])))
            rdirs.append(jd);rcoefs.append(jc)
        xt,yt,zt,wt=self._maps(envs,depth,extra_base,True)
        tfit=fit_rank_path(
            self._stack(xt,keys),self._stack(yt,keys),self._stack(zt,keys),self._stack(wt,keys),
            rank,float(self.p["ridge"]),float(self.p["residual_ridge"])
        )
        fg=self._cross_environment_floor_gain(envs,depth,rank,extra_base,False)
        tg=self._cross_environment_floor_gain(envs,depth,rank,extra_base,True)
        return DepthStage(
            depth,rank,status,xa.shape[1],proj,dirs,canonical.singular_values,
            base_coef,full_coef,loo,rdirs,rcoefs,tfit.projection,tfit.directions[:,:rank],
            tfit.coefficients[rank],certs,fg,tg,
            status.startswith("CONTEXTUAL"),status.startswith("GLOBAL")
        )

    def discover(self,system: str,envs: Mapping[int,WindowEnvironment]) -> DiscoveryResult:
        extra={e:None for e in envs}
        stages=[];global_ranks=[];contextual=[];global_features={e:np.empty((len(envs[e].base),0)) for e in envs}
        for depth in range(1,int(self.p["max_candidate_depth"])+1):
            extra_map={e:(global_features[e] if global_features[e].shape[1] else None) for e in envs}
            x,y,z,w=self._maps(envs,depth,extra_map)
            canonical=self._canonical(x,y,z,w)
            certs=self._certificates(envs,depth,canonical,extra_map)
            global_rank=0
            for c in certs:
                if c.status=="GLOBAL_AXIS_CANDIDATE": global_rank+=1
                else: break
            contextual_rank=1 if certs and certs[0].status=="CONTEXTUAL_AXIS_CANDIDATE" else 0
            if global_rank:
                fg=self._cross_environment_floor_gain(envs,depth,global_rank,extra_map,False)
                tg=self._cross_environment_floor_gain(envs,depth,global_rank,extra_map,True)
                if fg<tg+float(self.p["topology_margin"]):
                    stage=self._freeze_stage(envs,depth,global_rank,"TOPOLOGY_NOT_SPECIFIC",canonical,certs,extra_map)
                else:
                    stage=self._freeze_stage(envs,depth,global_rank,"GLOBAL_CRYSTALLIZED_FLOOR",canonical,certs,extra_map)
                    for e in envs:
                        xb=envs[e].base if global_features[e].shape[1]==0 else np.column_stack([envs[e].base,global_features[e]])
                        ww=np.column_stack([xb]+envs[e].floors[:depth])
                        zp=apply_projection_residual(ww,envs[e].floors[depth],stage.projection)
                        global_features[e]=np.column_stack([global_features[e],zp@stage.directions])
                    global_ranks.append(global_rank)
                stages.append(stage)
            elif contextual_rank:
                stage=self._freeze_stage(envs,depth,1,"CONTEXTUAL_CRYSTALLIZED_AXIS",canonical,certs,extra_map)
                stages.append(stage);contextual.append(depth)
            else:
                # Store a zero-rank diagnostic stage.
                stage=DepthStage(
                    depth,0,"NO_EMITTED_AXIS",self._stack(x,sorted(x)).shape[1],
                    canonical.projection,np.empty((canonical.directions.shape[0],0)),canonical.singular_values,
                    canonical.coefficients[0],canonical.coefficients[0],[],[],[],
                    np.empty((0,0)),np.empty((canonical.directions.shape[0],0)),np.empty((0,0)),
                    certs,0.0,0.0,False,False
                )
                stages.append(stage)
        accepted_depths={s.depth for s in stages if s.rank>0}
        for s in stages:
            if s.rank==0 and any(d>s.depth for d in accepted_depths):
                s.status="DARK_TRANSPORT_FLOOR"
        return DiscoveryResult(system,global_ranks,contextual,len(stages),stages,
                               "GLOBAL_FLOOR" if global_ranks else ("CONTEXTUAL_ONLY" if contextual else "NO_BIRTH"))

    def evaluate_holdout(
        self,stage: DepthStage,holdout: WindowEnvironment,dataset: str
    ) -> HoldoutDepthResult:
        depth=stage.depth
        x=holdout.base;y=holdout.target;z=holdout.floors[depth]
        w=np.column_stack([x]+holdout.floors[:depth])
        zp=apply_projection_residual(w,z,stage.projection)
        base_loss=nrmse(y,ridge_predict(x,stage.base_coef))
        full_x=np.column_stack([x,zp@stage.directions])
        full_loss=nrmse(y,ridge_predict(full_x,stage.full_coef))
        fg=relative_gain(base_loss,full_loss)
        witnesses=[]
        for j in range(stage.rank):
            keep=[k for k in range(stage.rank) if k!=j]
            xabl=x if not keep else np.column_stack([x,(zp@stage.directions)[:,keep]])
            abl=nrmse(y,ridge_predict(xabl,stage.leave_one_axis_coefs[j]))
            mg=relative_gain(abl,full_loss)
            rgs=[]
            for rep,coef in zip(stage.random_replacement_directions[j],stage.random_replacement_coefs[j]):
                lr=nrmse(y,ridge_predict(np.column_stack([x,zp@rep]),coef))
                rgs.append(relative_gain(abl,lr))
            rq=float(np.quantile(rgs,float(self.p["random_quantile"])))
            status="NECESSARY_AXIS"
            if mg<float(self.p["holdout_axis_gain_min"]): status="FAILED_HOLDOUT_GAIN"
            elif mg<rq+float(self.p["holdout_random_margin"]): status="FAILED_RANDOM_MARGIN"
            witnesses.append(HoldoutAxisWitness(j+1,full_loss,abl,mg,rq,status))
        zt=topology_destroyed_depth(holdout.floors[0],depth,self.p["fixed_topology_permutation"])
        ztp=apply_projection_residual(w,zt,stage.topology_projection)
        tl=nrmse(y,ridge_predict(np.column_stack([x,ztp@stage.topology_directions]),stage.topology_coef))
        tg=relative_gain(base_loss,tl)
        status="NECESSARY_FLOOR"
        if any(q.status!="NECESSARY_AXIS" for q in witnesses): status="AXIS_NECESSITY_FAILED"
        elif fg<tg+float(self.p["topology_margin"]): status="TOPOLOGY_SPECIFICITY_FAILED"
        return HoldoutDepthResult(dataset,depth,stage.rank,status,base_loss,full_loss,fg,tl,tg,witnesses)

    def simulate_free_run(
        self,stage: DepthStage,seq: SequenceData,initial_samples: int=12
    ) -> Dict[str,float|np.ndarray]:
        p=self.p;lag=int(p["ring_size"]);h=int(p["horizon"])
        u=np.asarray(seq.u,float);y=np.asarray(seq.y,float)
        guard=float(p["free_run_guard_normalized"])
        def run(use_axis: bool) -> np.ndarray:
            yh=np.zeros_like(y); yh[:initial_samples]=y[:initial_samples]
            coef=stage.full_coef if use_axis else stage.base_coef
            for t in range(lag-1,len(y)-h):
                hist=yh[t-lag+1:t+1]
                uh=u[t-lag+1:t+1];uf=u[t+1:t+1+h]
                xb=np.concatenate([hist,uh,uf])[None,:]
                if use_axis:
                    floors=build_floors(hist[None,:],stage.depth)
                    w=np.column_stack([xb]+floors[:stage.depth])
                    zp=apply_projection_residual(w,floors[stage.depth],stage.projection)
                    feat=np.column_stack([xb,zp@stage.directions])
                else:
                    feat=xb
                value=float(ridge_predict(feat,coef)[0,0])
                yh[t+1]=np.clip(value,-guard,guard)
            return yh
        base=run(False);full=run(True)
        sl=slice(initial_samples,len(y)-h)
        br=rmse(y[sl],base[sl]);fr=rmse(y[sl],full[sl])
        return {
            "base_prediction":base,"full_prediction":full,
            "base_rmse":br,"full_rmse":fr,"relative_gain":relative_gain(br,fr),
            "clip_rate_base":float(np.mean(np.abs(base)>=guard)),
            "clip_rate_full":float(np.mean(np.abs(full)>=guard)),
        }
