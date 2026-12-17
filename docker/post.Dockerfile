FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends python3 ffmpeg \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
ENTRYPOINT ["python3", "-B", "-u", "docker/postprocess.py"]
