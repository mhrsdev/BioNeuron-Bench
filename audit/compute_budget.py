"""Independent vectorized CO1 replay, stationary observations and clocks."""
from pathlib import Path
import json
import numpy as np


def audit(path):
    if not __debug__:
        raise ValueError("assertions required")
    ledger=json.loads(path.read_bytes())
    assert ledger["name"]=="CO1" and len(ledger["worlds"])==5
    modes=["eco","normal","boost","turbo","extreme","adaptive"]
    diff={k:[] for k in ("all","easy","hard")}
    charges={mode:np.zeros(5,dtype=np.int64) for mode in modes+["yoked"]}
    n=2048
    for j,w in enumerate(ledger["worlds"]):
        assert w["index"]==j and w["order"]==modes[j:]+modes[:j]+["yoked"]
        rng=np.random.default_rng([24106,j])
        y=rng.integers(0,2,n)
        hard=rng.uniform(size=n)<.5
        assert int(hard.sum())==w["hard"] and int(y.sum())==w["ones"]
        errors=rng.uniform(size=(n,40))>=np.choose(hard,[.9,.58])[:,None]
        sums=(2*(errors^y[:,None])-1).cumsum(1)
        mask=abs(sums)>=4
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
            required=np.stack([np.broadcast_to(quota,n),steps,p,p==y],axis=1)
            np.testing.assert_array_equal(required,record[:,:4])
            ns=record[:,4]
            timer=w["timing"][mode]
            assert ns.min()>=0 and ns.max()<=10**9 and ns.sum()<=timer["loop_ns"]
            for group,which in (("easy",~hard),("hard",hard),("all",np.ones(n,bool))):
                stats=w["summary"][mode][group]
                adds=int(steps[which].sum())
                assert adds==stats["reads"]==stats["additions"]
                assert int(correct[mode][which].sum())==stats["hits"]
                assert stats["controller_comparisons"]==stats["controller_abs"]==(adds if mode=="adaptive" else 0)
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
    audit(Path(__file__).resolve().parents[1]/"docs"/"compute-budget.json")
