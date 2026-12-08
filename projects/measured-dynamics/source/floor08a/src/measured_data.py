
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib, io, json, zipfile
from typing import Dict, Iterable, List, Sequence, Tuple

import numpy as np
from scipy.io import loadmat

from .ring_foliation import build_floors
from .protocol import ROOT, file_sha256

RAW = ROOT / "data" / "raw"
SPLITS = ROOT / "data" / "splits"
MANIFESTS = ROOT / "manifests"

@dataclass
class WindowEnvironment:
    name: str
    base: np.ndarray
    floors: List[np.ndarray]
    target: np.ndarray
    group_ids: np.ndarray
    phase_ids: np.ndarray
    time_ids: np.ndarray

@dataclass
class SequenceData:
    name: str
    u: np.ndarray
    y: np.ndarray
    source_group_size: int
    sampling_time: float

def _load_member(archive: Path, member: str, variables: list[str] | None=None) -> dict:
    with zipfile.ZipFile(archive) as zf:
        payload=zf.read(member)
    return loadmat(io.BytesIO(payload), variable_names=variables)

def _silver_raw(member: str) -> Tuple[np.ndarray,np.ndarray]:
    d=_load_member(RAW/"SilverboxFiles.zip",member,["V1","V2"])
    return d["V1"].ravel().astype(float), d["V2"].ravel().astype(float)

def _tanks_raw() -> dict:
    return _load_member(RAW/"CascadedTanksFiles.zip","CascadedTanksFiles/dataBenchmark.mat")

def make_windows_from_blocks(
    u_blocks: np.ndarray,
    y_blocks: np.ndarray,
    block_ids: Sequence[int],
    name: str,
    stride: int,
    ring_size: int,
    horizon: int,
    max_depth: int,
) -> WindowEnvironment:
    bases=[]; seeds=[]; targets=[]; groups=[]; phases=[]; tids=[]
    for bid in block_ids:
        u=np.asarray(u_blocks[int(bid)],float)
        y=np.asarray(y_blocks[int(bid)],float)
        for t in range(ring_size-1, len(y)-horizon, int(stride)):
            yh=y[t-ring_size+1:t+1]
            uh=u[t-ring_size+1:t+1]
            uf=u[t+1:t+1+horizon]
            bases.append(np.concatenate([yh,uh,uf]))
            seeds.append(yh)
            targets.append(y[t+1:t+1+horizon])
            groups.append(int(bid))
            phases.append(int(t % ring_size))
            tids.append(int(bid)*len(y)+t)
    seed=np.asarray(seeds,float)
    return WindowEnvironment(
        name=name,
        base=np.asarray(bases,float),
        floors=build_floors(seed,int(max_depth)),
        target=np.asarray(targets,float),
        group_ids=np.asarray(groups,int),
        phase_ids=np.asarray(phases,int),
        time_ids=np.asarray(tids,int),
    )

def make_windows_from_segment(
    u: np.ndarray,
    y: np.ndarray,
    name: str,
    stride: int,
    ring_size: int,
    horizon: int,
    max_depth: int,
    group_size: int,
) -> WindowEnvironment:
    u=np.asarray(u,float); y=np.asarray(y,float)
    bases=[]; seeds=[]; targets=[]; groups=[]; phases=[]; tids=[]
    for t in range(ring_size-1,len(y)-horizon,int(stride)):
        # Do not cross a declared group boundary.  This keeps resampling and
        # period-level validation honest.
        g0=(t-ring_size+1)//group_size
        g1=(t+horizon)//group_size
        if g0 != g1:
            continue
        yh=y[t-ring_size+1:t+1]
        uh=u[t-ring_size+1:t+1]
        uf=u[t+1:t+1+horizon]
        bases.append(np.concatenate([yh,uh,uf]))
        seeds.append(yh)
        targets.append(y[t+1:t+1+horizon])
        groups.append(int(g0))
        phases.append(int(t % ring_size))
        tids.append(int(t))
    seed=np.asarray(seeds,float)
    return WindowEnvironment(
        name=name,
        base=np.asarray(bases,float),
        floors=build_floors(seed,int(max_depth)),
        target=np.asarray(targets,float),
        group_ids=np.asarray(groups,int),
        phase_ids=np.asarray(phases,int),
        time_ids=np.asarray(tids,int),
    )

def prepare_all(config: dict) -> dict:
    SPLITS.mkdir(parents=True,exist_ok=True)
    MANIFESTS.mkdir(parents=True,exist_ok=True)
    c=config["data_protocol"]
    ring=int(config["constructor"]["ring_size"])
    horizon=int(config["constructor"]["horizon"])
    depth=int(config["constructor"]["max_candidate_depth"])

    # Silverbox development arrow.
    sc=c["silverbox"]
    u_raw,y_raw=_silver_raw(sc["development_member"])
    start,stop=map(int,sc["development_segment_python_half_open"])
    period=int(sc["period_length"])
    n=(stop-start)//period
    ub=u_raw[start:start+n*period].reshape(n,period)
    yb=y_raw[start:start+n*period].reshape(n,period)
    off_ids=np.arange(4,14)
    u_offset=float(np.mean(ub[off_ids]))
    y_offset=float(np.mean(yb[off_ids]))
    dev_lo,dev_hi=map(int,sc["development_blocks"])
    dev_ids=np.arange(dev_lo,dev_hi+1)
    u_scale=float(np.std(ub[dev_ids]-u_offset)+1e-12)
    y_scale=float(np.std(yb[dev_ids]-y_offset)+1e-12)
    ubn=(ub-u_offset)/u_scale
    ybn=(yb-y_offset)/y_scale
    np.savez_compressed(
        SPLITS/"silverbox_arrow_blocks.npz",
        u=ubn,y=ybn,u_offset=[u_offset],y_offset=[y_offset],
        u_scale=[u_scale],y_scale=[y_scale],source_start=[start],period=[period],
    )
    silver_envs={}
    for key,bounds in sc["development_environments"].items():
        a,b=map(int,bounds)
        silver_envs[int(key)]=make_windows_from_blocks(
            ubn,ybn,range(a,b+1),f"SILVERBOX_DEV_{key}",
            int(sc["development_stride"]),ring,horizon,depth,
        )
    _save_env_bundle(SPLITS/"silverbox_development_windows.npz",silver_envs)

    # Silverbox unseen SNLS segment.
    hs0,hs1=map(int,sc["holdout_snls_segment_python_half_open"])
    us=(u_raw[hs0:hs1]-u_offset)/u_scale
    ys=(y_raw[hs0:hs1]-y_offset)/y_scale
    snls_seq=SequenceData("SILVERBOX_SNLS_UNSEEN",us,ys,period,0.0016384041943155567)
    snls_env=make_windows_from_segment(
        us,ys,snls_seq.name,int(sc["holdout_snls_stride"]),ring,horizon,depth,period
    )
    _save_sequence(SPLITS/"silverbox_snls_sequence.npz",snls_seq)
    _save_env(SPLITS/"silverbox_snls_windows.npz",snls_env)

    # Silverbox independent Schroeder file.
    u2,y2=_silver_raw(sc["holdout_schroeder_member"])
    q0=int(sc["holdout_schroeder_start_python"])
    qn=int(sc["holdout_schroeder_periods"])
    nn=qn*period
    uq=u2[q0:q0+nn]
    yq=y2[q0:q0+nn]
    uq_offset=float(np.mean(uq))
    yq_gauge=float(np.mean(yq[:50]))
    uq=(uq-uq_offset)/u_scale
    yq=(yq-yq_gauge)/y_scale
    sch_seq=SequenceData("SILVERBOX_SCHROEDER",uq,yq,period,0.0016384041943155567)
    sch_env=make_windows_from_segment(
        uq,yq,sch_seq.name,int(sc["holdout_schroeder_stride"]),ring,horizon,depth,period
    )
    _save_sequence(SPLITS/"silverbox_schroeder_sequence.npz",sch_seq)
    _save_env(SPLITS/"silverbox_schroeder_windows.npz",sch_env)

    # Cascaded Tanks.
    td=_tanks_raw()
    ue=td["uEst"].ravel().astype(float); ye=td["yEst"].ravel().astype(float)
    uv=td["uVal"].ravel().astype(float); yv=td["yVal"].ravel().astype(float)
    u_mean=float(np.mean(ue)); y_mean=float(np.mean(ye))
    u_std=float(np.std(ue)+1e-12); y_std=float(np.std(ye)+1e-12)
    uen=(ue-u_mean)/u_std; yen=(ye-y_mean)/y_std
    uvn=(uv-u_mean)/u_std; yvn=(yv-y_mean)/y_std
    np.savez_compressed(
        SPLITS/"cascaded_tanks_series.npz",
        u_est=uen,y_est=yen,u_val=uvn,y_val=yvn,
        u_mean=[u_mean],y_mean=[y_mean],u_std=[u_std],y_std=[y_std],sampling_time=[4.0],
    )
    tanks_envs={}
    for key,bounds in c["cascaded_tanks"]["development_environments"].items():
        a,b=map(int,bounds)
        tanks_envs[int(key)]=make_windows_from_segment(
            uen[a:b],yen[a:b],f"TANKS_DEV_{key}",int(c["cascaded_tanks"]["stride"]),
            ring,horizon,depth,64,
        )
        # Restore globally unique time/group ids.
        tanks_envs[int(key)].time_ids += a
        tanks_envs[int(key)].group_ids += int(key)*100
    _save_env_bundle(SPLITS/"cascaded_tanks_development_windows.npz",tanks_envs)
    tanks_hold=make_windows_from_segment(
        uvn,yvn,"TANKS_HOLDOUT",int(c["cascaded_tanks"]["stride"]),
        ring,horizon,depth,len(uvn),
    )
    _save_env(SPLITS/"cascaded_tanks_holdout_windows.npz",tanks_hold)
    _save_sequence(SPLITS/"cascaded_tanks_holdout_sequence.npz",SequenceData(
        "TANKS_HOLDOUT",uvn,yvn,len(uvn),4.0
    ))

    manifest={
        "silverbox_archive_sha256":file_sha256(RAW/"SilverboxFiles.zip"),
        "cascaded_tanks_archive_sha256":file_sha256(RAW/"CascadedTanksFiles.zip"),
        "silverbox_offsets":{"u":u_offset,"y":y_offset,"u_scale":u_scale,"y_scale":y_scale},
        "silverbox_development_rows":{str(k):int(len(v.base)) for k,v in silver_envs.items()},
        "silverbox_holdout_rows":{"snls":int(len(snls_env.base)),"schroeder":int(len(sch_env.base))},
        "cascaded_tanks_development_rows":{str(k):int(len(v.base)) for k,v in tanks_envs.items()},
        "cascaded_tanks_holdout_rows":int(len(tanks_hold.base)),
        "statement":"All offsets and scales are fixed from development data. Holdout outputs are not used in preprocessing except the allowed Schroeder initial-output gauge inherited from v0.6C."
    }
    (MANIFESTS/"data_split_manifest.json").write_text(
        json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8"
    )
    return manifest

def _save_env(path: Path, env: WindowEnvironment) -> None:
    np.savez_compressed(
        path,name=[env.name],base=env.base,target=env.target,
        group_ids=env.group_ids,phase_ids=env.phase_ids,time_ids=env.time_ids,
        **{f"floor_{i}":v for i,v in enumerate(env.floors)}
    )

def _load_env(path: Path) -> WindowEnvironment:
    d=np.load(path,allow_pickle=False)
    floors=[]
    i=0
    while f"floor_{i}" in d:
        floors.append(np.asarray(d[f"floor_{i}"],float)); i+=1
    return WindowEnvironment(
        str(d["name"][0]),np.asarray(d["base"],float),floors,
        np.asarray(d["target"],float),np.asarray(d["group_ids"],int),
        np.asarray(d["phase_ids"],int),np.asarray(d["time_ids"],int),
    )

def _save_env_bundle(path: Path, envs: Dict[int,WindowEnvironment]) -> None:
    payload={}
    for e,env in sorted(envs.items()):
        payload[f"e{e}_name"]=[env.name]
        payload[f"e{e}_base"]=env.base
        payload[f"e{e}_target"]=env.target
        payload[f"e{e}_group_ids"]=env.group_ids
        payload[f"e{e}_phase_ids"]=env.phase_ids
        payload[f"e{e}_time_ids"]=env.time_ids
        for i,f in enumerate(env.floors):
            payload[f"e{e}_floor_{i}"]=f
    np.savez_compressed(path,**payload)

def _load_env_bundle(path: Path) -> Dict[int,WindowEnvironment]:
    d=np.load(path,allow_pickle=False)
    env_ids=sorted({int(k.split("_")[0][1:]) for k in d.files if k.startswith("e")})
    out={}
    for e in env_ids:
        floors=[]; i=0
        while f"e{e}_floor_{i}" in d:
            floors.append(np.asarray(d[f"e{e}_floor_{i}"],float)); i+=1
        out[e]=WindowEnvironment(
            str(d[f"e{e}_name"][0]),np.asarray(d[f"e{e}_base"],float),floors,
            np.asarray(d[f"e{e}_target"],float),np.asarray(d[f"e{e}_group_ids"],int),
            np.asarray(d[f"e{e}_phase_ids"],int),np.asarray(d[f"e{e}_time_ids"],int),
        )
    return out

def _save_sequence(path: Path, seq: SequenceData) -> None:
    np.savez_compressed(path,name=[seq.name],u=seq.u,y=seq.y,
                        source_group_size=[seq.source_group_size],sampling_time=[seq.sampling_time])

def load_sequence(path: str) -> SequenceData:
    d=np.load(SPLITS/path,allow_pickle=False)
    return SequenceData(str(d["name"][0]),np.asarray(d["u"],float),np.asarray(d["y"],float),
                        int(d["source_group_size"][0]),float(d["sampling_time"][0]))

def load_silverbox_development() -> Dict[int,WindowEnvironment]:
    return _load_env_bundle(SPLITS/"silverbox_development_windows.npz")

def load_silverbox_holdouts() -> Dict[str,WindowEnvironment]:
    return {
        "SNLS_UNSEEN":_load_env(SPLITS/"silverbox_snls_windows.npz"),
        "SCHROEDER":_load_env(SPLITS/"silverbox_schroeder_windows.npz"),
    }

def load_tanks_development() -> Dict[int,WindowEnvironment]:
    return _load_env_bundle(SPLITS/"cascaded_tanks_development_windows.npz")

def load_tanks_holdout() -> WindowEnvironment:
    return _load_env(SPLITS/"cascaded_tanks_holdout_windows.npz")
