"""Opt-in local PCM prefixes. Explicit reviewed train and development manifests."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
import numpy as np
from .inputs import command_wav
from .engine import outcome

PREFIX_MS = (50,100,200,300,500,1000)


@dataclass(frozen=True)
class Clip:
    name: str
    sha256: str


def verified(root,clip,classes):
    if not isinstance(clip,Clip) or not re.fullmatch("[a-f0-9]{64}",clip.sha256):
        raise ValueError("expected a pinned clip")
    match = re.fullmatch(r"([a-z]+)/([a-zA-Z0-9]+)_nohash_([0-9]+)\.wav",clip.name)
    if not match or match[1] not in classes:
        raise ValueError("expected a selected word and a speaker key")
    root = Path(root).resolve(strict=True)
    file = root/clip.name
    if (file.is_symlink() or file.parent.is_symlink() or not file.resolve(strict=True).is_relative_to(root)
            or not file.is_file() or file.stat().st_size>1048576):
        raise ValueError("invalid clip location or size")
    if sha256(file.read_bytes()).hexdigest()!=clip.sha256:
        raise ValueError("clip hash mismatch")
    return command_wav(file,classes.index(match[1]))


def validate(root,classes,train,dev):
    if type(classes)!=tuple or len(set(classes))!=len(classes) or not 2<=len(classes)<=1024:
        raise ValueError("require an ordered tuple of unique words")
    hashes,groups = set(),{}
    for split,rows in enumerate((train,dev)):
        if not isinstance(rows,(tuple,list)) or not rows:
            raise ValueError("two nonempty finite manifests required")
        labels = set()
        for row in rows:
            clip = verified(root,row,classes)
            key = clip.group.casefold()
            if groups.setdefault(key,split)!=split:
                raise ValueError("speaker overlaps partitions")
            labels.add(clip.label)
            h = sha256(clip.signal.astype("<f8").tobytes()).digest()
            if h in hashes:
                raise ValueError("duplicate PCM")
            hashes.add(h)
        if len(labels)!=len(classes):
            raise ValueError("missing word")
    return dict(train_speakers=sum(v==0 for v in groups.values()),
                development_speakers=sum(v==1 for v in groups.values()))


def evaluate(factory,root,classes,train,dev,*,model_seed,order_seed):
    """Trusted local evaluation for one paired order. No held-out scoring grants."""
    if (type(order_seed)!=int or type(model_seed)!=int or order_seed==model_seed or
            min(model_seed,order_seed)<0):
        raise ValueError("separate model and order material required")
    counts = validate(root,classes,train,dev)
    rng = np.random.default_rng(order_seed)
    order = [[rows[i] for i in rng.permutation(len(rows))] for rows in (train,dev)]
    scores = []
    for ms in PREFIX_MS:
        width = 16*ms
        model = factory()
        model.reset(model_seed,width,len(classes))
        for split,rows in enumerate(order):
            preds,truth = [],[]
            for tick,row in enumerate(rows):
                clip = verified(root,row,classes)
                x = clip.signal[:width].copy()
                x.flags.writeable = False
                p = model.predict(x)
                if type(p) is bool or not isinstance(p,(int,np.integer)) or not 0<=p<len(classes):
                    raise ValueError("invalid class")
                preds.append(int(p))
                truth.append(clip.label)
                if split==0:
                    model.learn(tick,clip.signal[:width].copy(),clip.label)
            metrics = outcome(truth,preds,len(classes))
            scores.append(dict(ms=ms,partition=("train","development")[split],count=len(rows),
                               raw=metrics["accuracy"],balanced=metrics["balanced_accuracy"],
                               matrix=metrics["matrix"]))
    return dict(**counts,prefixes=scores,official=False,bns=None)
