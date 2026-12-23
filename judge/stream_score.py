"""Separate streaming process. Trust no model metrics."""
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import bit,canonical,fields


class Scorer:
    def __init__(self):
        self.records=bytearray()
        self.matrix=[[0,0],[0,0]]
        self.cells=self.total=0
        self.chain=sha256()
        self.done=False

    def step(self,line):
        if self.done:
            raise ValueError
        if line==b'{"end":1}\n':
            if not self.records or min(map(sum,self.matrix))<1:
                raise ValueError
            out=canonical(dict(matrix=self.matrix,predictions=sha256(self.records).hexdigest()))
            self.matrix=[[0,0],[0,0]]
            self.records.clear()
            self.cells+=1
            return out
        if line==b'{"complete":1}\n':
            if self.records or self.cells!=665:
                raise ValueError
            self.done=True
            return canonical(dict(commit=self.chain.hexdigest(),total=self.total))
        msg=fields(line,("choice","target","score","index"),128)
        if (type(msg["index"])!=int or msg["index"]!=self.total
                or self.cells>=665 or len(self.records)>=4096):
            raise ValueError
        answer=bit(msg["choice"])
        label=bit(msg["target"])
        self.records.append(answer)
        self.chain.update(line)
        self.total+=1
        if bit(msg["score"]):
            self.matrix[label][answer]+=1
        return canonical(dict(committed=self.total))


if __name__=="__main__":
    trial=Scorer()
    try:
        for row in iter(lambda:sys.stdin.buffer.readline(129),b""):
            sys.stdout.buffer.write(trial.step(row))
            sys.stdout.buffer.flush()
        if not trial.done:
            raise ValueError
    except Exception:
        raise SystemExit("invalid transcript")
