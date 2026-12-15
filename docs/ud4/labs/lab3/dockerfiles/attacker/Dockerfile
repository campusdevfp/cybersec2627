FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    hydra \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*
COPY palabras.txt /work/palabras.txt
WORKDIR /work
CMD ["/bin/bash"]
