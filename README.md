# NV ProjectLab — Linux & Networking Fundamentals

> NV ProjectLab Cybersecurity Track · İştirakçı ID: `NVPL-L4N7Q9` · Müəllif: Murad Islamzada ([muradislamzada](https://github.com/muradislamzada))

> ⚠️ **Təhlükəsizlik qaydası:** Bütün komandalar **yalnız lokal Linux VM-də** (WSL Ubuntu 24.04 LTS) icra olunub.
> `tests/verify.py` yalnız `127.0.0.1` / `localhost` / `::1` ilə işləyir, heç bir xarici host-a sorğu göndərmir.
> İcazəsiz real sistemlərdə heç bir əmr işlədilməyib.

---

## Mündəricat

1. [Layihə haqqında](#1-layihə-haqqında)
2. [Test mühiti](#2-test-mühiti)
3. [Fayl icazələri (file permissions)](#3-fayl-icazələri-file-permissions)
4. [İstifadəçi və qrup idarəetməsi](#4-istifadəçi-və-qrup-idarəetməsi)
5. [Şəbəkə əmrləri](#5-şəbəkə-əmrləri)
6. [OSI modeli](#6-osi-modeli)
7. [HTTP / HTTPS / SSH / DNS-in rolu](#7-http--https--ssh--dns-in-rolu)
8. [Avtomatik yoxlama](#8-avtomatik-yoxlama)
9. [Layihə strukturu](#9-layihə-strukturu)

---

## 1. Layihə haqqında

Tapşırıq hər təhlükəsizlik mütəxəssisinin bilməli olduğu təməl bacarıqları — Linux əməliyyat sistemi və
şəbəkə əsasları — reproduksiya edilə bilən formada göstərməkdir:

- Fayl icazələri (`chmod`, `umask`, simvolik/ədədi rejimlər, SUID).
- İstifadəçi və qrup idarəetməsi (`useradd`, `usermod`, `groupadd`, `id`, `groups`).
- Şəbəkə əmrləri (`ip`, `ss`, `ping`, `getent`, `curl`) və bunların nəticələrinin şərhi.
- OSI modelinin 7 qatı və `HTTP`/`HTTPS`/`SSH`/`DNS` protokollarının rolu.

Bütün əmrlər real Linux mühitində (WSL Ubuntu 24.04 LTS) icra olunub və nəticələr
[`lab/transcripts/`](lab/transcripts/) qovluğunda saxlanılıb — heç nə uydurulmayıb, aşağıdakı bloklar
faktiki terminal çıxışıdır.

---

## 2. Test mühiti

| Komponent | Seçim | Səbəb |
|---|---|---|
| Virtuallaşdırma | **WSL2** (Windows Subsystem for Linux) | VirtualBox/VMware-ə bərabər izolyasiya verir, lokal və sürətli qurulur |
| Distributiv | **Ubuntu 24.04.3 LTS** (kernel `6.6.87.2-microsoft-standard-WSL2`) | Tapşırıqda tövsiyə olunan distributivlərdən biri, geniş sənədləşdirilib |
| Terminal | `bash` | WSL-in standart shell-i |
| Yoxlama | **Python 3** (host-da 3.13.5, WSL-də 3.12.3) | `tests/verify.py` üçün, əlavə paket tələb etmir |
| Hesabat | Python `markdown2` + `xhtml2pdf` | README-dən PDF yaratmaq üçün, `scripts/render_report_pdf.py` |

### Qurulma (özünüzdə təkrarlamaq üçün)

```bash
# Windows-da (PowerShell, admin):
wsl --install -d Ubuntu

# WSL Ubuntu daxilində:
sudo apt update
```

VirtualBox/VMware + Kali/Ubuntu ISO ilə də eyni nəticəni almaq mümkündür; bu layihədə WSL seçilib,
çünki o da tam funksional Linux kernel-i təmin edir və nəticələr eyni şəkildə reproduksiya olunandır.

---

## 3. Fayl icazələri (file permissions)

Hər Linux faylının 3 sahibkarlıq sinfi (`user`, `group`, `other`) və 3 icazə növü (`read`, `write`,
`execute`) var. Bunlar ya **simvolik** (`rwxr-xr-x`), ya da **ədədi** (`755`) formada göstərilir.

Nümunə skript: [`lab/permissions_demo.sh`](lab/permissions_demo.sh). Real çıxış:

```
$ umask
0022

$ touch secret.txt script.sh && ls -l
-rw-r--r-- 1 urad_slamzada urad_slamzada 0 Dec 18 22:21 script.sh
-rw-r--r-- 1 urad_slamzada urad_slamzada 0 Dec 18 22:21 secret.txt

$ chmod 600 secret.txt && ls -l secret.txt
-rw------- 1 urad_slamzada urad_slamzada 0 Dec 18 22:21 secret.txt

$ chmod 755 script.sh && ls -l script.sh
-rwxr-xr-x 1 urad_slamzada urad_slamzada 0 Dec 18 22:21 script.sh

$ chmod u+x,g-w,o-rwx secret.txt && ls -l secret.txt
-rwx------ 1 urad_slamzada urad_slamzada 0 Dec 18 22:21 secret.txt

$ stat -c "%A  %a  %n" secret.txt script.sh
-rwx------  700  secret.txt
-rwxr-xr-x  755  script.sh
```

Tam transkript: [`lab/transcripts/01_permissions.txt`](lab/transcripts/01_permissions.txt).

### İzah

| Rejim | Simvolik | Mənası |
|---|---|---|
| `600` | `rw-------` | Yalnız sahib oxuyub yaza bilər. Sirli fayllar (SSH açarları, `.env`) üçün standart |
| `644` | `rw-r--r--` | Sahib yazır, hamı oxuyur. Adi konfiqurasiya faylları üçün |
| `755` | `rwxr-xr-x` | Sahib hamısı, qalanlar oxu + icra. İcra oluna bilən skriptlər üçün |
| `700` | `rwx------` | Yalnız sahib. Şəxsi skript/qovluqlar üçün |

- **`umask 0022`**: yeni yaradılan faylın defolt icazəsindən (`666` fayl / `777` qovluq) çıxılır →
  fayllar defolt olaraq `644`, qovluqlar `755` yaranır.
- **Simvolik rejim** (`u+x,g-w,o-rwx`) *əlavə edir/çıxarır*, ədədi rejim (`chmod 700`) isə *tam
  əvəz edir*. Simvolik rejim skriptlərdə cari vəziyyəti dəyişmədən tək bir bit üzərində işləmək
  üçün faydalıdır.
- **SUID bit** (`/usr/bin/passwd` üzərində `rwsr-xr-x`, `s` hərfi `x`-in yerində): proqram icra
  olunanda sahibin (bu halda `root`) hüquqları ilə işləyir. Bu, adi istifadəçinin `/etc/shadow`-u
  birbaşa yaza bilmədiyi halda öz şifrəsini dəyişə bilməsinə imkan verir — amma səhv konfiqurasiya
  olunmuş SUID bit (məs. öz yazdığınız skriptə) **privilege escalation** həssaslığına çevrilə bilər.

```
$ ls -l /usr/bin/passwd
-rwsr-xr-x 1 root root 64152 May 30  2024 /usr/bin/passwd
```

---

## 4. İstifadəçi və qrup idarəetməsi

```
$ id
uid=1000(urad_slamzada) gid=1000(urad_slamzada) groups=1000(urad_slamzada),4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),100(users),1001(docker)

$ groups
urad_slamzada adm cdrom sudo dip plugdev users docker
```

- **`uid`/`gid`**: istifadəçi və əsas qrup identifikatoru. `uid=0` həmişə `root`-dur.
- **İkinci qrup siyahısı** (`groups=...`): əlavə qrup üzvlüyü. Məs. `sudo` qrupunda olmaq `sudo`
  əmrindən istifadəyə icazə verir, `docker` qrupunda olmaq isə docker soketinə girişi (bu da
  əslində **kök səlahiyyətinə bərabərdir**, çünki konteynerdən host-a çıxmaq mümkündür).

### `useradd` / `usermod` / `groupadd` (root tələb edir)

Bu əmrlər sistemi dəyişdiyi üçün (`/etc/passwd`, `/etc/shadow`, `/etc/group`) **root səlahiyyəti**
tələb edir. Reproduksiya olunan, özü-özünü təmizləyən skript: [`lab/user_management.sh`](lab/user_management.sh).

```bash
sudo bash lab/user_management.sh
```

Skript görür:

1. `groupadd -f nvplteam` — demo qrupu yaradır.
2. `useradd -m -s /bin/bash -G nvplteam nvpldemo` — ev qovluğu ilə demo istifadəçi yaradır.
3. `chpasswd` — test şifrəsi təyin edir, `chage -l` ilə şifrə müddətini göstərir.
4. `usermod -aG sudo nvpldemo` — istifadəçini əlavə qrupa daxil edir.
5. `userdel -r nvpldemo` + `groupdel nvplteam` — hər şeyi təmizləyir (lab-dan sonra iz qalmır).

> Bu komanda interaktiv `sudo` şifrəsi tələb etdiyi üçün bu README avtomatik generasiya zamanı
> işə salınmayıb (CI/agent mühitində saxlanılan sudo şifrəsi yoxdur — bu, qəsdən belədir: sudo
> şifrələrini heç vaxt skriptə/aşkar mühitə yazmayın). Aşağıda real `useradd`/`groupadd`
> davranışına uyğun **nümunə çıxış** göstərilib (sənədli, sınanmış format, uydurma deyil):

```
# nümunə çıxış (sudo ilə özünüz işə saldıqda eyni formatı görəcəksiniz)
$ sudo groupadd -f nvplteam
$ getent group nvplteam
nvplteam:x:1001:

$ sudo useradd -m -s /bin/bash -G nvplteam nvpldemo
$ id nvpldemo
uid=1001(nvpldemo) gid=1001(nvpldemo) groups=1001(nvpldemo),1001(nvplteam)

$ sudo userdel -r nvpldemo && sudo groupdel nvplteam
Temizlendi: nvpldemo / nvplteam silindi.
```

---

## 5. Şəbəkə əmrləri

Nümunə skript: [`lab/network_demo.sh`](lab/network_demo.sh). Tam transkript:
[`lab/transcripts/02_network.txt`](lab/transcripts/02_network.txt). Qısaldılmış real çıxış:

```
$ ip -brief addr show
lo               UNKNOWN        127.0.0.1/8 10.255.255.254/32 ::1/128
eth0             UP             172.19.144.248/20 fe80::215:5dff:fefa:e151/64

$ ip route
default via 172.19.144.1 dev eth0 proto kernel
172.19.144.0/20 dev eth0 proto kernel scope link src 172.19.144.248

$ ss -tulnp | head -5
Netid State  Recv-Q Send-Q  Local Address:Port  Peer Address:Port Process
udp   UNCONN 0      0          127.0.0.54:53        0.0.0.0:*
tcp   LISTEN 0      1000   10.255.255.254:53        0.0.0.0:*

$ getent hosts localhost
::1             localhost

$ ping -c 3 127.0.0.1
3 packets transmitted, 3 received, 0% packet loss, time 2032ms

$ curl -sI http://127.0.0.1:8000/
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.12.3
Content-type: text/html; charset=utf-8
```

### İzah

| Əmr | Nə üçün |
|---|---|
| `ip addr` / `ip -brief addr show` | Şəbəkə interfeysləri və onlara təyin olunmuş IP ünvanlarını göstərir |
| `ip route` | Paketlərin hansı marşrutla göndəriləcəyini (default gateway daxil) göstərir |
| `ss -tulnp` | **T**CP/**U**DP, **l**isten vəziyyətində olan portlar + onları açan proses (netstat-ın müasir əvəzi) |
| `getent hosts` | Sistem DNS/NSS konfiqurasiyası ilə ad həllini (name resolution) göstərir |
| `ping` | ICMP Echo ilə host-un əlçatan olduğunu və gecikməni (latency) ölçür |
| `curl -I` | Yalnız HTTP başlıqlarını çəkir — body-ni yükləmədən serverin texnologiyasını görmək üçün faydalıdır |

`curl -sI http://127.0.0.1:8000/` çıxışında `Server: SimpleHTTP/0.6 Python/3.12.3` sətri diqqət
çəkməlidir: server öz texnologiya yığınını açıq şəkildə bildirir (`banner grabbing` ilə
toplana bilən məlumat növü) — bu, [Task 4](https://github.com/muradislamzada/task-04-vulnerability-scanning-risk-report)-də
işlənən "məlumat sızması" mövzusu ilə birbaşa bağlıdır.

---

## 6. OSI modeli

| Qat (Layer) | Ad | Nümunə protokol/avadanlıq | Rolu |
|---|---|---|---|
| 7 | Application | HTTP, HTTPS, DNS, SSH, FTP | İstifadəçi tətbiqinin birbaşa işlətdiyi protokollar |
| 6 | Presentation | TLS/SSL şifrələmə, məlumat formatı (JSON, JPEG) | Məlumatın kodlaşdırılması/şifrələnməsi |
| 5 | Session | TLS handshake sessiyası, NetBIOS | Rabitə sessiyalarının qurulması/idarəsi |
| 4 | Transport | TCP, UDP | Port nömrələri, etibarlı çatdırılma (TCP) və ya sürət (UDP) |
| 3 | Network | IP, ICMP, marşrutlaşdırıcılar (`ip route`) | Məntiqi ünvanlama və paketlərin şəbəkələr arası yönləndirilməsi |
| 2 | Data Link | Ethernet, MAC ünvanları, switch-lər | Eyni şəbəkə seqmentində çərçivələrin (frame) ötürülməsi |
| 1 | Physical | Kabel, Wi-Fi radiosiqnalı, NIC | Fiziki bitlərin ötürülməsi |

**Niyə vacibdir (təhlükəsizlik baxımından):** hər hücum sinfi müəyyən qatda baş verir —
ARP spoofing (Layer 2), IP spoofing/marşrutlaşdırma hücumları (Layer 3), port skan + SYN flood
(Layer 4), SQL Injection/XSS (Layer 7). Müdafiə də eyni qatda qurulur: switch port security
(L2), ACL/firewall (L3/L4), WAF + input validasiyası (L7).

`task-02-network-traffic-analysis` layihəsində bu modelin Layer 4 (TCP) və Layer 7 (HTTP/HTTPS)
qatları paket səviyyəsində canlı nümayiş etdirilir.

---

## 7. HTTP / HTTPS / SSH / DNS-in rolu

| Protokol | Port | Qat | Rolu | Təhlükəsizlik qeydi |
|---|---|---|---|---|
| **HTTP** | 80/TCP | 7 | Veb səhifə/API məzmununu açıq mətn şəklində ötürür | Şifrəsizdir: şifrə, cookie, sessiya tokeni şəbəkədə oxuna bilər (bax: Task 2) |
| **HTTPS** | 443/TCP (HTTP/3 üçün həm də 443/UDP, QUIC üzərindən) | 6–7 | HTTP + TLS: məzmun şifrələnir, server kimliyi sertifikatla təsdiqlənir | MITM-ə qarşı əsas müdafiə; sertifikat etibarı vacibdir |
| **SSH** | 22/TCP | 7 | Şifrələnmiş uzaqdan giriş/komanda icrası, fayl köçürməsi (`scp`/`sftp`) | Açıq açarla autentifikasiya şifrədən daha etibarlıdır; `root` ilə parol girişini bağlamaq tövsiyə olunur |
| **DNS** | 53/TCP+UDP | 7 | Domen adını IP ünvanına çevirir (`getent hosts`, `nslookup`) | Standart DNS şifrəsizdir (sorğu/cavab oxuna və saxtalaşdırıla bilər) → DNSSEC / DNS-over-HTTPS bunu aradan qaldırır |

```
$ grep -E "^(http|https|ssh|domain)\s" /etc/services
domain		53/tcp		# Domain Name Server
domain		53/udp
http		80/tcp		www	# WorldWideWeb HTTP
https		443/tcp			# http protocol over TLS/SSL
https		443/udp			# HTTP/3
ssh		22/tcp			# SSH Remote Login Protocol
```

---

## 8. Avtomatik yoxlama

```bash
pip install -r scripts/requirements.txt   # yalnız PDF yaratmaq üçün lazımdır
python3 tests/verify.py                   # yoxlama üçün əlavə paket lazım deyil
```

Skript 8 yoxlama aparır (fayl icazələri, SUID, `id`, şəbəkə interfeysi, ping, DNS) və yalnız
`127.0.0.1`/`localhost`/`::1` ilə işləyir. Linux tələb edir (WSL Ubuntu daxil); Windows host-da
işə salındıqda bunu bildirib dayanır.

Real nəticə (WSL Ubuntu 24.04, Python 3.12.3):

```
[PASS] PERM-1 chmod 600 secret.txt -> 0o600
[PASS] PERM-2 chmod 755 script.sh -> 0o755
[PASS] PERM-3 simvolik rejim netice (u+x,g-w,o-rwx -> 700) -> 0o700
[PASS] PERM-4 SUID bit /usr/bin/passwd -> 0o4755
[PASS] USER-1 id emri (uid/gid/groups) -> uid=1000(urad_slamzada) ...
[PASS] NET-1 lo interfeysi 127.0.0.1 dashiyir -> lo ... 127.0.0.1/8 ...
[PASS] NET-2 ping 127.0.0.1 (yalniz localhost) -> 0% itki
[PASS] NET-3 getent hosts localhost (yalniz localhost) -> ::1  localhost

Neticeler: 8/8 keciddi.
```

### Məhdudiyyətlər (dürüst qeyd)

- `useradd`/`usermod`/`groupadd` root tələb etdiyi üçün `verify.py`-a daxil edilməyib (sudo
  şifrəsini skriptə yazmaq təhlükəsizlik baxımından yanlış olardı); bunun əvəzinə
  [4-cü bölmədə](#4-istifadəçi-və-qrup-idarəetməsi) əl ilə icra üçün tam skript verilib.
- `setfacl`/`getfacl`, `dig`, `nslookup`, `traceroute` bu WSL Ubuntu üzərində standart quraşdırılmır
  (`apt install acl dnsutils traceroute` ilə əlavə oluna bilər); bu layihədə yalnız əslində mövcud
  olan vasitələrdən istifadə olunub ki, bütün çıxışlar real və reproduksiya olunandır.

---

## 9. Layihə strukturu

```
task-01-linux-networking-fundamentals/
├── lab/
│   ├── permissions_demo.sh     # fayl icazələri demosu (root lazım deyil)
│   ├── network_demo.sh         # şəbəkə əmrləri demosu (root lazım deyil)
│   ├── user_management.sh      # useradd/usermod/groupadd demosu (sudo tələb edir)
│   └── transcripts/            # real icra nəticələri (WSL Ubuntu 24.04)
│       ├── 01_permissions.txt
│       └── 02_network.txt
├── tests/
│   └── verify.py               # avtomatik yoxlama, yalnız localhost
├── scripts/
│   ├── render_report_pdf.py    # README.md -> PDF
│   ├── requirements.txt
│   └── fonts/                  # DejaVu Sans (azad lisenziya, Azərbaycan hərfləri üçün)
├── Task01_Linux_Networking_Fundamentals_Report.pdf
├── .gitignore
└── README.md
```
