FROM python:3.12-slim-bookworm@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7
COPY --chmod=0444 reference.py /reference.py
USER 65532:65532
ENTRYPOINT ["python","-I","-B","-S","/reference.py"]
