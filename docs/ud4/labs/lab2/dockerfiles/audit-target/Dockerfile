FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server \
    sudo \
    auditd \
    libpam-pwquality \
    aide \
    passwd \
    procps \
    net-tools \
    iproute2 \
    cron \
    && rm -rf /var/lib/apt/lists/*

# Configuración insegura deliberada
RUN echo 'root:root' | chpasswd \
    && useradd -m alumno && echo 'alumno:1234' | chpasswd \
    && chmod 777 /tmp /var/tmp \
    && sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config \
    && sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config \
    && mkdir /var/run/sshd

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]
