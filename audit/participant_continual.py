"""Data-only verification for the admitted-128 CX8 starter on the frozen streams."""
from pathlib import Path
from hashlib import sha256
import base64,csv,json,struct,sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from continual import schedule
from induction import design, oracle

CL1=('train','pre_edit','pre_other','revision','near_direct','near_edit','near_other',
     'far_direct','far_edit','far_other')
CL2=('axes','demo','first','prior',*CL1[4:])


def complete(protocol,n,w,cond):
    changed=cond.endswith('change')
    if protocol=='CL1':
        for stage,x,old,delta,_ in schedule(n,w):
            new=(old+delta*changed)%8
            before=stage in CL1[:4]
            y=old if before else new
            label=old if stage=='train' else new if stage=='revision' else 255
            yield stage,x,y,label,(0 if stage=='train' else y)
    else:
        info=cond.startswith('info')
        for i,k,r,c,old,new,h,_ in oracle(design(n,w),info,changed):
            y=old[h] if i==3 else new[h]
            uncertain=i==0 or (i==1 and info) or (i in (2,5,6,8,9) and not info)
            yield CL2[i],(k,r,c),y,new[h] if i in (0,1,3) else 255,255 if uncertain else y


def audit(root):
    folder=root/'bundle/cx8'
    source=(root/'bundle/cx8.py').read_bytes()
    saved=json.loads((folder/'results.json').read_bytes())
    assert sha256(source).hexdigest()==saved['source_sha256']
    assert saved['score'] is None and saved['eligible'] is saved['official'] is False
    assert len(saved['ledger'])==360 and len(saved['rows'])==180
    totals=defaultdict(lambda:[0,0,0])
    seen=set()
    pred=updates=0
    for obs in saved['ledger']:
        p,n,c,w=[obs[k] for k in ('protocol','tasks','condition','world')]
        assert (p,n,c,w) not in seen and 0<=w<20 and n in (10,100,1000)
        seen.add((p,n,c,w))
        assert obs['status']=='tested' and p in ('CL1','CL2')
        assert c in (('change','sham') if p=='CL1' else ('info_change','info_sham','decoy_change','decoy_sham'))
        tape=bytearray()
        wire=bytearray()
        keys=set()
        teaching=0
        for phase,x,y,label,default in complete(p,n,w,c):
            wire.extend(struct.pack('<IBBB',*x,label))
            reply=default if x[0] in keys else 255
            tape.append(reply)
            if label!=255:
                teaching+=1
                if len(keys)<128:
                    keys.add(x[0])
            counts=totals[p,n,c,phase]
            counts[0]+=reply==y
            counts[1]+=reply!=255
            counts[2]+=1
        assert obs['tape']==base64.b64encode(tape).decode()
        assert obs['visible']==sha256(wire).hexdigest()
        assert obs['calls']==len(tape)==24*n and obs['updates']==teaching
        assert obs['peak_payload']==(23 if p=='CL1' else 24)*min(n,128)
        pred+=len(tape)
        updates+=teaching
    for r in saved['rows']:
        h,a,t=totals.pop((r['protocol'],r['tasks'],r['condition'],r['phase']))
        assert r['correct']==h and r['scheduled']==t and r['answered']==a and r['abstained']==t-a
        assert r['coverage']==a/t and r['success']==h/t
        assert r['conditional']==(h/a if a else None)
        assert r['tested']==r['expected']==20 and r['status']=='tested' and r['eligible'] is False
    assert not totals
    print(pred,updates,'verified')
    plan=json.loads((root/'plan.json').read_bytes())
    for name,pin in plan['tracks']['cx8']['files'].items():
        assert sha256((folder/name).read_bytes()).hexdigest()==pin
    assert plan['tracks']['cx8']['source']==saved['source_sha256']
    index=json.loads((root/'out/results.json').read_bytes())
    assert index['plan']==plan and index['eligible'] is index['official'] is False
    assert index['score'] is None and len(index['rows'])==184
    assert all(x['status']=='absent' and x['decisions'] is None for x in index['rows'][:4])
    for grouped,r in zip(index['rows'][4:],saved['rows'],strict=True):
        assert grouped['track']=='cx8' and grouped['panel']==r['protocol']
        assert grouped['condition']==r['condition']+'.'+r['phase'] and grouped['setting']==r['tasks']
        assert grouped['decisions']==r['scheduled']
        assert all(grouped[k]==r[k] for k in (
            'tested','expected','correct','status','answered','abstained','success','coverage','conditional'))
    for d,obj in ((folder,saved),(root/'out',index)):
        with (d/'cells.csv').open(encoding='utf8',newline='') as fp:
            rows=list(csv.DictReader(fp))
        for item,r in zip(rows,obj['rows'],strict=True):
            assert all(item[k]==('' if v is None else str(v)) for k,v in r.items())
        for name in ('index.html','report.md'):
            assert 'conditional' in (d/name).read_text(encoding='utf8').lower()
    print('360 lifetimes and 180 rows, 4 absent tracks')


if __name__=='__main__':
    assert __debug__
    audit(Path(sys.argv[1]))
