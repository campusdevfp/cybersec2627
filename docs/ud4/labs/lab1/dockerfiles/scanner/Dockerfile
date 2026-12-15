FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    nmap \
    curl \
    wget \
    python3 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
CMD ["/bin/bash"]
