FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    lynis \
    openscap-scanner \
    wget \
    curl \
    sshpass \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
CMD ["/bin/bash"]
