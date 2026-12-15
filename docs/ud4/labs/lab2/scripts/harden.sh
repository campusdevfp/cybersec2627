#!/bin/bash
# harden.sh — Script de bastionado automatico para LAB03
# Aplica las 5 correcciones de mayor impacto segun Lynis/OpenSCAP
set -e

echo "[1/5] Deshabilitar root login en SSH..."
sed -i 's/^PermitRootLogin yes/PermitRootLogin no/' /etc/ssh/sshd_config
sed -i 's/^#PermitRootLogin prohibit-password/PermitRootLogin no/' /etc/ssh/sshd_config
pkill -HUP -x sshd 2>/dev/null || true   # recarga la config sin matar el contenedor

echo "[2/5] Corregir permisos de /tmp y /var/tmp..."
chmod 1777 /tmp
chmod 1777 /var/tmp

echo "[3/5] Deshabilitar autenticacion por password en SSH..."
sed -i 's/^PasswordAuthentication yes/PasswordAuthentication no/' /etc/ssh/sshd_config
pkill -HUP -x sshd 2>/dev/null || true   # recarga la config sin matar el contenedor

echo "[4/5] Configurar politica de contrasenas (pam_pwquality)..."
if ! grep -q "pam_pwquality" /etc/pam.d/common-password; then
    sed -i '/pam_unix.so/ i password required pam_pwquality.so retry=3 minlen=12 dcredit=-1 ucredit=-1 lcredit=-1 ocredit=-1' /etc/pam.d/common-password
fi

echo "[5/5] Activar reglas de auditd para ficheros criticos..."
cat >> /etc/audit/rules.d/hardening.rules <<RULES
-w /etc/passwd -p wa -k passwd_changes
-w /etc/shadow -p wa -k shadow_changes
-w /etc/sudoers -p wa -k sudoers_changes
-w /bin/su -p x -k su_exec
RULES
service auditd restart 2>/dev/null || true   # puede no cargar en un contenedor (ver enunciado)

echo "Bastionado completado."
