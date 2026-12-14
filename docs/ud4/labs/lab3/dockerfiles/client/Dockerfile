FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-client \
    oathtool \
    libpam-google-authenticator \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash alumno
CMD ["/bin/bash"]
