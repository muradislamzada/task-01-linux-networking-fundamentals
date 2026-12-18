#!/usr/bin/env python3
"""NV ProjectLab -- Task 1: Linux & Networking Fundamentals.

Avtomatik yoxlama skripti. Yalniz lokal mühitde ishleyir: heç bir xarici
host-a qoshulmur, yalniz 127.0.0.1 / localhost / ::1 ile ishleyir.
Linux-da (WSL Ubuntu daxil olmaqla) ishe salinmalidir, cunki fayl icazeleri
ve shebeke alletleri Linux-a mexsusdur.

Ishe salinma: python3 tests/verify.py
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile

ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}

RESULTS: list[tuple[str, str, bool, str]] = []


def record(check_id: str, name: str, passed: bool, detail: str) -> None:
    RESULTS.append((check_id, name, passed, detail))
    tag = "PASS" if passed else "FAIL"
    print(f"[{tag}] {check_id} {name} -> {detail}")


def run(cmd: list[str], timeout: int = 5) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def guard_localhost_only() -> None:
    """Bu skript hec bir host arqumenti qebul etmir ve hec bir xarici
    unvana qoshulmur - yalniz ALLOWED_HOSTS daxilindeki emrleri ishe salir.
    Bu funksiya sadece niyyeti sened kimi tesdiqleyir."""
    for host in ("127.0.0.1", "localhost", "::1"):
        assert host in ALLOWED_HOSTS


def check_permissions() -> None:
    tmp = tempfile.mkdtemp(prefix="nvpl_task1_")
    try:
        secret = os.path.join(tmp, "secret.txt")
        script = os.path.join(tmp, "script.sh")
        open(secret, "w").close()
        open(script, "w").close()

        os.chmod(secret, 0o600)
        mode = stat.S_IMODE(os.stat(secret).st_mode)
        record("PERM-1", "chmod 600 secret.txt", mode == 0o600, oct(mode))

        os.chmod(script, 0o755)
        mode = stat.S_IMODE(os.stat(script).st_mode)
        record("PERM-2", "chmod 755 script.sh", mode == 0o755, oct(mode))

        os.chmod(secret, 0o700)
        mode = stat.S_IMODE(os.stat(secret).st_mode)
        record(
            "PERM-3",
            "simvolik rejim netice (u+x,g-w,o-rwx -> 700)",
            mode == 0o700,
            oct(mode),
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_suid_passwd() -> None:
    path = "/usr/bin/passwd"
    if not os.path.exists(path):
        record("PERM-4", "SUID bit /usr/bin/passwd", False, "fayl tapilmadi")
        return
    mode = os.stat(path).st_mode
    has_suid = bool(mode & stat.S_ISUID)
    record("PERM-4", "SUID bit /usr/bin/passwd", has_suid, oct(stat.S_IMODE(mode)))


def check_id_groups() -> None:
    try:
        out = run(["id"]).stdout.strip()
        ok = out.startswith("uid=")
        record("USER-1", "id emri (uid/gid/groups)", ok, out.splitlines()[0] if out else "bos")
    except FileNotFoundError:
        record("USER-1", "id emri (uid/gid/groups)", False, "'id' alleti tapilmadi")


def check_network_lo() -> None:
    try:
        out = run(["ip", "-brief", "addr", "show", "lo"]).stdout
        ok = "127.0.0.1" in out
        record("NET-1", "lo interfeysi 127.0.0.1 dashiyir", ok, out.strip() or "bos cixish")
    except FileNotFoundError:
        record("NET-1", "lo interfeysi 127.0.0.1 dashiyir", False, "'ip' alleti tapilmadi")


def check_ping_localhost() -> None:
    try:
        cp = run(["ping", "-c", "2", "-W", "2", "127.0.0.1"], timeout=10)
        ok = cp.returncode == 0 and "0% packet loss" in cp.stdout
        record("NET-2", "ping 127.0.0.1 (yalniz localhost)", ok, "0% itki" if ok else cp.stdout[-120:])
    except FileNotFoundError:
        record("NET-2", "ping 127.0.0.1 (yalniz localhost)", False, "'ping' alleti tapilmadi")


def check_dns_localhost() -> None:
    try:
        out = run(["getent", "hosts", "localhost"]).stdout
        ok = ("127.0.0.1" in out) or ("::1" in out)
        record("NET-3", "getent hosts localhost (yalniz localhost)", ok, out.strip() or "bos cixish")
    except FileNotFoundError:
        record("NET-3", "getent hosts localhost (yalniz localhost)", False, "'getent' alleti tapilmadi")


def main() -> int:
    guard_localhost_only()

    if not sys.platform.startswith("linux"):
        print(
            "[ABORT] Bu skript Linux ucundur (fayl icazeleri/SUID/shebeke "
            "alletleri Linux-a mexsusdur). WSL Ubuntu daxilinde ishe salin:\n"
            "  wsl -d Ubuntu -- python3 tests/verify.py",
            file=sys.stderr,
        )
        return 1

    check_permissions()
    check_suid_passwd()
    check_id_groups()
    check_network_lo()
    check_ping_localhost()
    check_dns_localhost()

    print("\n=== XULASE ===")
    passed = sum(1 for *_, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    for check_id, name, ok, detail in RESULTS:
        print(f"{check_id:8s} {name:45s} {'OK' if ok else 'FAIL'}")
    print(f"\nNeticeler: {passed}/{total} keciddi.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
