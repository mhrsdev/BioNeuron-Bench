ARG BASE
FROM ${BASE}
WORKDIR /bench
RUN python -m pip install --no-cache-dir --only-binary=:all: numpy==2.2.6 psutil==7.0.0
COPY bioneuron_bench/ bioneuron_bench/
COPY audit/ audit/
COPY tests/ tests/
COPY docker/profile.py docker/profile.py
COPY LICENSE RULES.md SPECIFICATION.md ./
USER 65532:65532
ENTRYPOINT ["python","-B","-m","unittest","discover","-s","tests","-v"]
