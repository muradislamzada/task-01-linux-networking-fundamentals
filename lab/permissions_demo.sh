#!/usr/bin/env bash
set -e
LAB=$HOME/nvpl-lab-permissions
rm -rf "$LAB"; mkdir -p "$LAB"; cd "$LAB"
echo "=== umask ==="
umask
echo
echo "=== fayllar yaradılır ==="
touch secret.txt script.sh
ls -l
echo
echo "=== chmod 600 secret.txt (yalniz sahib oxuyub yaza bilir) ==="
chmod 600 secret.txt
ls -l secret.txt
echo
echo "=== chmod 755 script.sh (sahib hamisi, qalanlar oxu+icra) ==="
chmod 755 script.sh
ls -l script.sh
echo
echo "=== simvolik rejim: u+x,g-w,o-rwx secret.txt ==="
chmod u+x,g-w,o-rwx secret.txt
ls -l secret.txt
echo
echo "=== stat ile ededi + simvolik gorunus ==="
stat -c "%A  %a  %n" secret.txt script.sh
echo
echo "=== id / groups ==="
id
groups
echo
echo "=== SUID numunesi: /usr/bin/passwd ==="
ls -l /usr/bin/passwd
