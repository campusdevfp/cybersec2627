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

# SSH: contraseña + código TOTP se piden juntos por keyboard-interactive (vía PAM)
RUN printf '%s\n' \
      'UsePAM yes' \
      'PermitRootLogin no' \
      'PasswordAuthentication no' \
      'KbdInteractiveAuthentication yes' \
      'AuthenticationMethods keyboard-interactive' \
      > /etc/ssh/sshd_config.d/lab.conf

# fail2ban lee el registro de sshd (sin systemd ni rsyslog en el contenedor)
RUN printf '%s\n' \
      '[sshd]' \
      'enabled = true' \
      'backend = polling' \
      'logpath = /var/log/auth.log' \
      'banaction = iptables-multiport' \
      'maxretry = 3' \
      'findtime = 300' \
      'bantime = 300' \
      > /etc/fail2ban/jail.d/lab.conf

EXPOSE 22
CMD ["/bin/sh", "-c", "touch /var/log/auth.log && fail2ban-client -x start; exec /usr/sbin/sshd -D -E /var/log/auth.log"]
