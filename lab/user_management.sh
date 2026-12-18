#!/usr/bin/env bash
# NV ProjectLab -- Task 1: istifadeci/qrup idareetmesi nümunesi.
# Bu skript root sehiyyetleri teleb edir (useradd/usermod/groupadd/userdel).
# Oz lokal Linux VM-inizde (WSL Ubuntu ve ya her hansi lab Linux-da) ozunuz
# "sudo bash lab/user_management.sh" ile ishe salin. Umumi mohitde ve ya
# production serverde ISHE SALMAYIN -- yalniz lab/tedris meqsedi ucundur.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Bu skript ucun root lazimdir: sudo bash lab/user_management.sh" >&2
  exit 1
fi

DEMO_USER="nvpldemo"
DEMO_GROUP="nvplteam"

echo "=== 1) Qrup yaradilir: groupadd ==="
groupadd -f "$DEMO_GROUP"
getent group "$DEMO_GROUP"

echo
echo "=== 2) Istifadeci yaradilir: useradd -m -G ==="
id "$DEMO_USER" &>/dev/null && userdel -r "$DEMO_USER" 2>/dev/null || true
useradd -m -s /bin/bash -G "$DEMO_GROUP" "$DEMO_USER"
id "$DEMO_USER"

echo
echo "=== 3) Ev qovlugu ve defolt icazeler ==="
ls -ld "/home/$DEMO_USER"

echo
echo "=== 4) Sifre teyin etmek (interaktiv deyil, test ucun) ==="
echo "$DEMO_USER:NvplLab-2026!" | chpasswd
chage -l "$DEMO_USER"

echo
echo "=== 5) usermod ile elave qrupa daxil etmek (sudo qrupu, MEHDUD meqsedle) ==="
usermod -aG sudo "$DEMO_USER"
groups "$DEMO_USER"

echo
echo "=== 6) Temizlik: demo istifadecisi ve qrupu silinir ==="
userdel -r "$DEMO_USER"
groupdel "$DEMO_GROUP"
echo "Temizlendi: $DEMO_USER / $DEMO_GROUP silindi."
