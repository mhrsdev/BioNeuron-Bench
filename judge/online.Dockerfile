FROM python:3.12-slim-bookworm@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7
RUN python -m pip install --no-cache-dir --only-binary=:all: numpy==2.2.6
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
COPY --chmod=0444 bioneuron_bench/baselines.py judge/centroid.py /app/
USER 65532:65532
ENTRYPOINT ["python","-I","-B","/app/centroid.py"]
