"""Linux control for the static reference fixture only."""
import hashlib
import os
from pathlib import Path
import random
import re
import select
import stat
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from score import bit, canonical, digest, fields

LIMIT=1<<20


def seed(stream):
    raw=stream.read(66)
    if not re.fullmatch(rb"[0-9a-f]{64}\n",raw):
        raise ValueError("invalid secret")
    return int(raw,16)


def source(directory,expected):
    if not sys.platform.startswith("linux"):
        raise RuntimeError("Linux judge required")
    info=os.fstat(directory)
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid()
            or stat.S_IMODE(info.st_mode)!=0o500):
        raise ValueError("unsafe directory")
    flags=os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK
    fd=os.open("panel.jsonl",flags,dir_fd=directory)
    try:
        st=os.fstat(fd)
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink!=1 or st.st_uid!=os.getuid()
                or stat.S_IMODE(st.st_mode)!=0o400 or not 0<st.st_size<=LIMIT):
            raise ValueError("unsafe panel")
        data=os.pread(fd,LIMIT+1,0)
        if len(data)!=st.st_size or hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError("stale panel")
    finally:
        os.close(fd)
    return decode(data)


def decode(data):
    records=data.splitlines(keepends=True)
    if not 16<=len(records)<=4096:
        raise ValueError("size")
    items=[]
    for line in records:
        o=fields(line,("x","y"),128)
        x=o["x"]
        if type(x)!=list or len(x)!=8 or not all(type(n)==int and abs(n)<=100 for n in x):
            raise ValueError("shape")
        items.append((tuple(x),bit(o["y"])))
    if len(set(x for x,_ in items))!=len(items) or len(set(y for _,y in items))!=2:
        raise ValueError("duplicates or missing class")
    return tuple(items)


def message(x):
    return canonical({"x":x})


def choice(line):
    return bit(fields(line,("prediction",),32)["prediction"])


def command(image,name):
    if not re.fullmatch("sha256:[0-9a-f]{64}",image) or not re.fullmatch("j1-[0-9a-f]{24}",name):
        raise ValueError("local image ID and job name required")
    return ["docker","run","--name="+name,"--rm","-i","--network=none","--read-only",
            "--pull=never","--cap-drop=ALL","--user=65532:65532",
            "--security-opt=no-new-privileges","--pids-limit=8","--memory=128m",
            "--memory-swap=128m","--cpus=1","--ulimit=nofile=64:64",image]


def read_answer(pipe,deadline):
    line=b""
    while len(line)<32:
        left=deadline-time.monotonic()
        if left<=0 or not select.select([pipe],[],[],left)[0]:
            raise TimeoutError("model response")
        chunk=os.read(pipe.fileno(),33-len(line))
        if not chunk:
            raise ValueError("early EOF")
        line+=chunk
        if b"\n" in line:
            return choice(line)
    raise ValueError("oversized response")


def execute(image,items):
    name="j1-"+os.urandom(12).hex()
    proc=subprocess.Popen(command(image,name),stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,bufsize=0,close_fds=True)
    answers=[]
    deadline=time.monotonic()+30
    try:
        for x,_ in items:
            if select.select([proc.stdout],[],[],0)[0]:
                raise ValueError("unsolicited data")
            line=message(x)
            if proc.stdin.write(line)!=len(line):
                raise ValueError("incomplete write")
            answers.append(read_answer(proc.stdout,deadline))
        proc.stdin.close()
        if proc.wait(timeout=max(0,deadline-time.monotonic())) or proc.stdout.read(1):
            raise ValueError("invalid final status")
        return answers
    except BaseException:
        proc.kill()
        proc.wait(timeout=5)
        subprocess.run(["docker","rm","-f",name],timeout=10,stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL,check=False)
        raise
    finally:
        proc.stdout.close()
        proc.stdin.close()


def measure(truth,frozen,answers,receipt):
    data=canonical(dict(truth=truth,frozen=frozen,predictions=answers,receipt=receipt))
    env={"SYSTEMROOT":os.environ["SYSTEMROOT"]} if sys.platform=="win32" else {}
    child=subprocess.run([sys.executable,"-I","-S","-B",str(HERE/"score.py")],
                         input=data,capture_output=True,timeout=5,env=env,close_fds=True)
    if child.returncode or child.stderr:
        raise ValueError("score rejected")
    return fields(child.stdout,{"n","matrix","prediction_digest","official","balanced_accuracy"},1024)


def fixture():
    return b"".join(canonical({"x":[i,1,0,2,0,0,1,0],
                               "y":int(i>0)^int(abs(i) in (4,12))})
                    for i in range(-16,17) if i)


def demo(image):
    # Attach only the documented public fixture, no user data or command string.
    blob=fixture()
    pin=hashlib.sha256(blob).hexdigest()
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        panel=path/"panel.jsonl"
        panel.write_bytes(blob)
        panel.chmod(0o400)
        path.chmod(0o500)
        fd=os.open(path,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
        try:
            items=list(source(fd,pin))
        finally:
            os.close(fd)
            path.chmod(0o700)
    random.Random(seed(sys.stdin.buffer)).shuffle(items)
    truth=[y for _,y in items]
    frozen=[len(items),digest(truth)]
    answers=execute(image,items)
    receipt=[len(answers),digest(answers)]
    print(canonical(dict(attempt="committed",image=image,fixture=pin,receipt=receipt)).decode().strip(),flush=True)
    result=measure(truth,frozen,answers,receipt)
    if (result["official"] is not False or result["n"]!=32 or result["prediction_digest"]!=receipt[1]
            or result["matrix"]!=[[14,2],[2,14]] or result["balanced_accuracy"]!=.875):
        raise ValueError("incorrect fixture result")
    print(canonical(result).decode().strip())


if __name__=="__main__":
    try:
        if len(sys.argv)!=2:
            raise ValueError("usage")
        demo(sys.argv[1])
    except Exception:
        raise SystemExit('{"attempt":"failed","official":false}')
