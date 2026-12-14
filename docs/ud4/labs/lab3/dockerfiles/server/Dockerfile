FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server \
    libpam-google-authenticator \
    libpam-pwquality \
    fail2ban \
    sudo \
    passwd \
    procps \
    iproute2 \
    iptables \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir /var/run/sshd \
    && useradd -m -s /bin/bash alumno \
    && echo 'alumno:alumno123' | chpasswd

# SSH config base: permite password (se bastionará en el lab)
RUN sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config \
    && sed -i 's/#ChallengeResponseAuthentication no/ChallengeResponseAuthentication yes/' /etc/ssh/sshd_config \
    && echo 'UsePAM yes' >> /etc/ssh/sshd_config

EXPOSE 22
CMD service fail2ban start && /usr/sbin/sshd -D
