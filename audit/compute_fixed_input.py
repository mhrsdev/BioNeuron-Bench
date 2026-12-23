"""Independent vectorized CO2 replay by contraction, no linear solver."""
from pathlib import Path
import json
import numpy as np


def audit(path):
    if not __debug__:
        raise ValueError("assertions required")
    ledger=json.loads(path.read_bytes())
    assert ledger["name"]=="CO2" and len(ledger["worlds"])==5
    modes=["eco","normal","boost","turbo","extreme","adaptive"]
    diff={k:[] for k in ("all","easy","hard")}
    charges={mode:np.zeros(5,dtype=np.int64) for mode in modes+["yoked"]}
    n=512
    for j,w in enumerate(ledger["worlds"]):
        assert w["index"]==j and w["order"]==modes[j:]+modes[:j]+["yoked"]
        rng=np.random.default_rng([24107,j])
        hard=rng.random(n)<.5
        matrix=rng.random((n,8,8))
        matrix=matrix/matrix.sum(axis=-1)[:,:,None]
        reward=rng.uniform(-1,1,size=(n,8))
        gamma=np.choose(hard,[.5,.92])
        v=np.zeros_like(reward)
        trajectory=[]
        for t in range(512):
            v=reward+gamma[:,None]*np.einsum('ijk,ik->ij',matrix,v)
            if t<40:
                trajectory.append(v[:,0])
        assert np.abs(v[:,0]).min()>1e-10
        assert np.abs(v-reward-gamma[:,None]*np.einsum('ijk,ik->ij',matrix,v)).max()<1e-12
        y=v[:,0]>0
        assert int(y.sum())==w["ones"] and w["residual"]<1e-10
        sums=np.stack(trajectory,axis=1)
        bounds=gamma[:,None]**np.arange(1,41)/(1-gamma[:,None])
        cert=np.abs(sums)>bounds+1e-10
        mask=cert.copy()
        mask[:,-1]=True
        stops=mask.argmax(1)+1
        budgets={k:np.full(n,t) for k,t in zip(modes,(1,4,8,20,40))}
        budgets.update(adaptive=stops,yoked=np.r_[stops[-1],stops[:-1]])
        correct={}
        for mode,steps in budgets.items():
            quota=40 if mode=="adaptive" else steps
            p=(sums[np.arange(n),steps-1]>0).astype(int)
            correct[mode]=p==y
            record=np.asarray(w["records"][mode])
            decision=cert[np.arange(n),steps-1]
            assert (p[decision]==y[decision]).all()
            required=np.stack([np.broadcast_to(quota,n),steps,p,p==y,decision,
                               sums[np.arange(n),steps-1]==0],axis=1)
            np.testing.assert_array_equal(required,record[:,:6])
            ns=record[:,6]
            timer=w["timing"][mode]
            assert ns.min()>=0 and ns.max()<=10**9 and ns.sum()<=timer["loop_ns"]
            for group,which in (("easy",~hard),("hard",hard),("all",np.ones(n,bool))):
                stats=w["summary"][mode][group]
                adds=int(steps[which].sum())
                assert adds==stats["iterations"] and stats["products"]==72*adds
                assert stats["additions"]==64*adds
                assert int(correct[mode][which].sum())==stats["hits"]
                assert stats["controller_ops"]==5*adds+2*int(which.sum())
                assert stats["total_ns"]==int(ns[which].sum())
                np.testing.assert_allclose(stats["p50_95_99_ns"],np.quantile(ns[which],[.5,.95,.99]))
            charges[mode]+=[steps.sum(),correct[mode].sum(),ns.sum(),timer["loop_ns"],timer["schedule_ns"]]
        for group,which in (("easy",~hard),("hard",hard),("all",np.ones(n,bool))):
            diff[group].append(correct["adaptive"][which].mean()-correct["yoked"][which].mean())
        assert w["pilot_included_yoked_ns"]==sum(sum(w["timing"][k].values()) for k in ["adaptive","yoked"])
    sample=np.random.default_rng(271828).integers(5,size=(10000,5))
    for key,values in diff.items():
        ci=np.quantile(np.asarray(values)[sample].mean(1),[.025,.975])
        saved=ledger["adaptive_minus_yoked"][key]
        np.testing.assert_allclose([saved["mean"],saved["low"],saved["high"]],[np.mean(values),*ci])
    print("steps, correct, decision ns, loop ns, scheduling ns")
    for mode,totals in charges.items():
        print(mode,totals.tolist())
    print(ledger["adaptive_minus_yoked"]["all"],ledger["elapsed_ns"],ledger["sampled_peak_bytes"])


if __name__=="__main__":
    audit(Path(__file__).resolve().parents[1]/"docs"/"compute-fixed-input.json")
