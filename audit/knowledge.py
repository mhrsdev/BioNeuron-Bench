"""Second KX1 scorer using direct table lookup and regenerated arrays."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np


def verify(valid):
    if not valid:
        raise ValueError("KX1 receipt mismatch")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(row):
    n,i = row["n"],row["world"]
    a,b,c,e,f = [np.random.default_rng([62947,n,i,j]) for j in range(5)]
    y = a.integers(4,size=n,dtype=np.uint8)
    order = b.permutation(n)
    verify(row["labels"]==digest(y))
    verify(row["order"]==digest(order.astype("<u4")))
    verify(row["auxiliary_bytes"]==2*n+128 and row["nominal_label_bits"]==2*n)
    changed = order[:n//10]
    other = f.integers(4,size=n,dtype=np.uint8)
    new = y.copy()
    new[changed] = (y[changed]+f.integers(1,4,len(changed),dtype=np.uint8))%4
    for name,r in row["outcomes"].items():
        target = dict(unchanged=y[order[n//10:]],interference=other,correction=new[changed],
                      contradiction=np.ones(n//10,dtype=int)).get(name,y)
        cm = np.diag(np.bincount(target,minlength=4))
        if name=="cold":
            cm[:,0] = cm.sum(1)
            cm[:,1:] = 0
        verify(r["matrix"]==cm.tolist() and int(cm.trace())==r["correct"])
    def latin():
        u,v,w = [c.permutation(4) for _ in range(3)]
        return np.array([[w[(x+y)%4] for y in v] for x in u],dtype=np.uint8)
    tables = []
    while len(tables)<2:
        p,q = latin(),latin()
        m = q[p]
        if not tables or not np.array_equal(tables[0],m):
            tables.append(m)
    verify(row["payload"]==digest(new.tobytes()+other.tobytes()+np.array(tables).tobytes()))
    used = set()
    for study in row["programs"]:
        mixed = study["task"]=="transfer"
        depth = study["depth"]
        width = 1+2*depth+2*(depth//2)
        verify(study["leaves"]==width and study["interventions"]==96*width)
        matrices = {key:np.zeros((4,4),int) for key in study["outcomes"]}
        design = hashlib.sha256()
        def evaluate(values):
            ops = 0
            def gate(l,r,s):
                nonlocal ops
                op = ops%2 if mixed else 0
                ops += 1
                return tables[op][l,r,s]
            state = values[0]
            source = iter(values[1:])
            for k in range(depth):
                branch = next(source)
                if k%2:
                    branch = gate(branch,next(source),next(source))
                state = gate(state,branch,next(source))
            return state
        for _ in range(32):
            while True:
                keys = e.choice(n,width,replace=False)
                receipt = keys.astype("<u4").tobytes()
                if receipt not in used:
                    used.add(receipt)
                    break
            h = int(e.integers(width))
            design.update(receipt+bytes([h]))
            vals = y[keys]
            label = evaluate(vals)
            hidden = vals.copy()
            hidden[h] = 0
            for name,pred in dict(auxiliary=label,blind=0,untaught=0,missing=evaluate(hidden),
                                  one_leaf=vals[0]).items():
                matrices[name][label,pred] += 1
        verify(design.hexdigest()==study["design"])
        for key,matrix in matrices.items():
            r = study["outcomes"][key]
            verify(matrix.tolist()==r["matrix"] and r["accuracy"]==matrix.trace()/32)


if __name__=="__main__":
    data = json.loads(Path(sys.argv[1]).read_bytes())
    rows = data["rows"]
    verify(len(rows)==25 and {(r["n"],r["world"]) for r in rows}==
           {(10**n,k) for n in range(2,7) for k in range(5)})
    for row in rows:
        check(row)
        verify(data["restored"][str(row["n"])+"-"+str(row["world"])+".bin"]==row["payload"])
    print("25 payload hashes and all program matrices agree")
