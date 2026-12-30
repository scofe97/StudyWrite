---
title: "rsync 데몬·필터링"
tags: [linux, cheatsheet, file, rsync, rsyncd, daemon, filter, cli, reference]
status: draft
source:
  - "rsync(1) 3.5.0 (Debian 12 컨테이너의 `man rsync` 원문, https://download.samba.org/pub/rsync/rsync.1)"
  - "rsyncd.conf(5) 3.5.0 (Debian 12 컨테이너의 `man rsyncd.conf` 원문, https://download.samba.org/pub/rsync/rsyncd.conf.5)"
  - "rsync 3.5.0 `--help`·`--daemon --help` 원문 (Debian 12, rsync 3.5.0+ds1-0+deb12u1)"
related:
  - ./rsync.md
  - ../ssh/scp%C2%B7sftp.md
  - ../README.md
updated: "2026-12-30"
---

# rsync 데몬·필터링

---

> `rsync` 필터 규칙과 심볼릭 링크 처리, 원본 삭제, `rsyncd` 데몬 접속을 따라 치면 그대로 나오는 예제로 모았습니다.

## 개요

> 이 시트는 `rsync` 로 조건에 맞는 파일만 골라 옮기거나 `rsyncd` 데몬과 주고받는 방법을 다룹니다.

[rsync 참조 시트](./rsync.md)에서 제외한 필터링·심볼릭 링크·원본 정리 옵션과 `rsyncd` 데몬(`::모듈`·`rsync://`) 접속을 떼어 낸 보조 시트입니다. 원래 시트의 「실습 준비」 없이 돌아가고 `/tmp/trackc-rsync` 아래 독립 실습 환경에서 바로 실행할 수 있습니다.

실측은 Debian 12 컨테이너의 `rsync` 3.5.0+ds1-0+deb12u1(protocol 32)에서 일반 계정(`demo`)으로 했습니다. Debian 은 `rsync` 패키지에 `rsync.service` 유닛이 들어 있습니다(`/lib/systemd/system/rsync.service`). RHEL 계열 배포판은 데몬 유닛을 별도 `rsync-daemon` 패키지(`rsyncd.service`)로 나누어 배포합니다.



## 핵심 문법

> 이중 콜론(`::`)이나 `rsync://` 로 데몬 모듈을 가리키고, 필터·링크 옵션으로 보낼 항목을 거릅니다.

```bash
# 호출 형태. rsync --help 와 rsync --daemon --help 의 Usage 줄이다
rsync [OPTION]... SRC [SRC]... [USER@]HOST::DEST
  or   rsync [OPTION]... SRC [SRC]... rsync://[USER@]HOST[:PORT]/DEST
  or   rsync [OPTION]... [USER@]HOST::SRC [DEST]
  or   rsync [OPTION]... rsync://[USER@]HOST[:PORT]/SRC [DEST]
rsync --daemon [OPTION]...

# 패턴이나 목록 파일로 전송 대상을 거른다 (포함·제외 필터로 선택 복사)
rsync -a --exclude='*.tmp' src/ dst/
rsync -a --exclude-from=exclude.list src/ dst/
rsync -am --include='*/' --include='*.conf' --exclude='*' src/ dst/

# 심볼릭 링크가 가리키는 실제 파일을 복사하거나 전송한 원본을 지운다 (심볼릭 링크 역참조와 원본 삭제)
rsync -aL src/ dst/
rsync -a --remove-source-files src/ dst/

# 임시 데몬을 띄우고 모듈 목록 조회와 Push·Pull 을 실행한다 (rsyncd.conf 설정과 데몬 접속)
rsync --daemon --no-detach --config=rsyncd.conf --port=1873
rsync --list-only rsync://127.0.0.1:1873/
rsync -ai --port=1873 --password-file=client.pass src/ user@127.0.0.1::backup/
RSYNC_PASSWORD=PASS rsync -ai rsync://user@127.0.0.1:1873/backup/ dst/
```

단일 콜론(`HOST:경로`)은 원격 셸(기본 SSH)로 접속합니다. 이중 콜론(`HOST::모듈`)과 `rsync://` 는 원격 셸 없이 `rsync` 데몬에 직접 접속합니다. 이때 경로 첫 항목은 반드시 모듈 이름이어야 합니다.[^daemon-conn]



## 종료 코드

> 전체 종료 코드 표는 [rsync 참조 시트](./rsync.md)의 「종료 코드」 를 따릅니다. 여기서는 데몬 접속에서 자주 겪는 5 와 10 만 실측합니다.[^exit-ref]

아래 예 중 포트 1873 호출은 「실습 준비」 와 「rsyncd.conf 설정과 데몬 접속」 에서 임시 데몬을 띄운 상태에서 돌린 결과입니다.

```bash
# 5   클라이언트-서버 프로토콜 시작 오류 (없는 모듈, 인증 실패)
# 10  소켓 입출력 오류 (포트 미개방, 연결 거절)

# 데몬이 열리지 않은 포트 1874 로 접속하면 소켓 오류 10 이 난다
#   --list-only   파일이나 모듈을 복사하지 않고 목록만 출력한다
rsync --list-only rsync://127.0.0.1:1874/ 2>&1; echo "rc=$?"
```

```bash
# 결과
rsync: [Receiver] failed to connect to 127.0.0.1 (127.0.0.1): Connection refused (111)
rsync error: error in socket IO (code 10) at clientserver.c(165) [Receiver=3.5.0]
rc=10
```

```bash
# 존재하지 않는 모듈 이름을 주면 프로토콜 시작 오류 5 가 난다
rsync --list-only rsync://127.0.0.1:1873/nosuch 2>&1; echo "rc=$?"
```

```bash
# 결과
@ERROR: Unknown module 'nosuch'
rsync error: error starting client-server protocol (code 5) at main.c(1954) [Receiver=3.5.0]
rc=5
```

```bash
# 비밀번호가 틀려 인증에 실패해도 같은 5 가 난다
#   RSYNC_PASSWORD   데몬 접속 비밀번호를 대화형 입력 없이 환경 변수로 넘긴다
RSYNC_PASSWORD=wrong rsync --list-only rsync://syncuser@127.0.0.1:1873/backup/ 2>&1; echo "rc=$?"
```

```bash
# 결과
@ERROR: auth failed on module backup
rsync error: error starting client-server protocol (code 5) at main.c(1954) [Receiver=3.5.0]
rc=5
```

권한이 막힌 `read only` 모듈에 업로드를 시도하면 종료 코드 1 이 나옵니다. 그 재현은 「rsyncd.conf 인라인 주석 금지」 에서 확인합니다.



## 유스케이스

> 예는 앞 절이 만든 `/tmp/trackc-rsync` 상태를 이어 쓰므로 위에서 아래로 차례로 돌립니다.

### 실습 준비

> 아래 블록을 한 번 실행하면 이 시트의 모든 예제가 쓰는 시험 파일, 심볼릭 링크, 데몬 설정과 비밀 파일이 `/tmp/trackc-rsync` 에 생깁니다.

비루트 일반 계정 셸에서 실행합니다. `rsync` 3.5.0 이 설치된 리눅스 환경이 필요합니다.

```bash
# src 는 「포함·제외 필터로 선택 복사」·「심볼릭 링크 역참조와 원본 삭제」부터 여러 곳에서 쓴다
# exclude.list 는 「포함·제외 필터로 선택 복사」 에서, rsyncd.conf·rsyncd.secrets·client.pass 는 「rsyncd.conf 설정과 데몬 접속」 에서 쓴다
umask 022
rm -rf /tmp/trackc-rsync
mkdir -p /tmp/trackc-rsync/src/conf /tmp/trackc-rsync/src/cache /tmp/trackc-rsync/src/logs /tmp/trackc-rsync/backup-root
cd /tmp/trackc-rsync

echo 'port=8080' > src/app.conf
echo 'db=main' > src/conf/db.conf
echo 'temp data' > src/temp.tmp
echo 'cached' > src/cache/item.dat
echo 'access log' > src/logs/app.log
echo 'real content' > src/target.txt
ln -s target.txt src/link.txt

cat > exclude.list << 'EOF'
# 제외 패턴 목록
*.tmp
cache/
EOF

# 데몬 인증 파일은 other 읽기·쓰기 비트가 켜져 있으면 거부되므로 600 으로 잠근다
cat > rsyncd.secrets << 'EOF'
syncuser:labpass
EOF
chmod 600 rsyncd.secrets

echo 'labpass' > client.pass
chmod 600 client.pass

cat > rsyncd.conf << 'EOF'
# 전역 설정
pid file = /tmp/trackc-rsync/rsyncd.pid
log file = /tmp/trackc-rsync/rsyncd.log
use chroot = no
hosts allow = 127.0.0.1

# 모듈 설정
[backup]
    path = /tmp/trackc-rsync/backup-root
    comment = Lab backup module
    read only = no
    auth users = syncuser
    secrets file = /tmp/trackc-rsync/rsyncd.secrets
EOF

find src | sort
stat -c '%a %n' rsyncd.secrets client.pass
```

```bash
# 결과
src
src/app.conf
src/cache
src/cache/item.dat
src/conf
src/conf/db.conf
src/link.txt
src/logs
src/logs/app.log
src/target.txt
src/temp.tmp
600 rsyncd.secrets
600 client.pass
```

### 포함·제외 필터로 선택 복사

> 필터 규칙은 위에서 아래로 처음 일치하는 규칙(first-match) 하나만 적용합니다. `--include` 는 반드시 `--exclude` 보다 앞에 둡니다.

규칙에 걸리지 않은 파일과 디렉터리는 기본으로 포함됩니다.[^filter] 먼저 특정 확장자와 디렉터리만 빼는 `--exclude` 와 `--exclude-from` 입니다.

```bash
# 임시 파일(*.tmp)과 cache/ 디렉터리를 빼고 복사한다
#   -a               아카이브 모드(-rlptgoD). 재귀 복사하며 링크·권한·시각을 유지한다
#   -i               항목마다 바뀐 속성을 11글자 기호로 출력한다
#   --exclude=패턴   일치하는 파일·디렉터리를 전송 목록에서 뺀다
rm -rf f1
rsync -ai \
  --exclude='*.tmp' \
  --exclude='cache/' \
  src/ f1/
```

```bash
# 결과
created directory f1
cd+++++++++ ./
>f+++++++++ app.conf
cL+++++++++ link.txt -> target.txt
>f+++++++++ target.txt
cd+++++++++ conf/
>f+++++++++ conf/db.conf
cd+++++++++ logs/
>f+++++++++ logs/app.log
```

제외 패턴이 많으면 파일에 한 줄씩 적어 `--exclude-from` 으로 넘깁니다. 빈 줄과 `#`·`;` 로 시작하는 전체 주석 줄은 무시됩니다.[^exclude-from]

```bash
# 「실습 준비」 에서 만든 exclude.list 로 같은 제외를 적용한다
#   --exclude-from=파일   제외 패턴을 파일에서 한 줄씩 읽는다
rm -rf f2
rsync -a --exclude-from=exclude.list src/ f2/
diff -rq f1 f2 && echo same    # same
```

특정 확장자만 골라 복사하려면 `--include` 로 살릴 대상을 먼저 적고 뒤에 `--exclude='*'` 를 둡니다. 순서가 뒤집히면 먼저 나온 `--exclude='*'` 가 모든 항목을 걸러 버립니다.[^filter]

```bash
# 잘못된 순서: --exclude='*' 가 앞이라 --include='*.conf' 에 닿기 전에 전부 제외된다
#   --include=패턴   뒤에 오는 제외 규칙에서 일치 항목을 제외하지 않도록 살린다
rm -rf f3
rsync -a \
  --exclude='*' \
  --include='*.conf' \
  src/ f3/
find f3 | sort    # f3
```

`--include='*.conf'` 를 앞으로 옮겨도 하위 디렉터리 안의 파일은 빠집니다. `rsync` 가 디렉터리를 재귀 탐색할 때 디렉터리 이름 자체도 필터에 걸리기 때문입니다.[^filter]

```bash
# 함정: conf/ 디렉터리가 --exclude='*' 에 걸려 안으로 들어가지 못한다
rm -rf f4
rsync -a \
  --include='*.conf' \
  --exclude='*' \
  src/ f4/
find f4 | sort
```

```bash
# 결과
f4
f4/app.conf
```

하위 디렉터리까지 탐색하게 하려면 `--include='*/'` 를 앞에 추가합니다. 이때 파일이 하나도 복사되지 않은 빈 디렉터리(`cache/`, `logs/`)까지 따라오지 않도록 `-m` 을 함께 줍니다.[^prune]

```bash
# 바른 순서: 디렉터리 진입('*/')과 대상('*.conf')을 먼저 포함하고 나머지를 뺀다
#   -m   전송할 파일이 없는 빈 디렉터리 사슬을 대상에 만들지 않는다 (--prune-empty-dirs)
rm -rf f5
rsync -am \
  --include='*/' \
  --include='*.conf' \
  --exclude='*' \
  src/ f5/
find f5 | sort
```

```bash
# 결과
f5
f5/app.conf
f5/conf
f5/conf/db.conf
```

### 심볼릭 링크 역참조와 원본 삭제

> `-l` 은 심볼릭 링크를 그대로 옮기지만 `-L` 은 대상 실제 파일을 복사합니다. `--remove-source-files` 는 전송에 성공한 원본 파일만 지웁니다.

`-a` 의 `-l`(`--links`)과 달리 `-L`(`--copy-links`)은 심볼릭 링크가 가리키는 파일·디렉터리를 복사합니다. 끊긴 링크를 만나면 오류를 내고 그 항목은 건너뜁니다.[^copy-links]

```bash
# -a 는 link.txt 를 심볼릭 링크 그대로 유지하고, -aL 은 target.txt 내용의 일반 파일로 복사한다
#   -L   심볼릭 링크를 역참조해 가리키는 실제 파일·디렉터리를 복사한다 (--copy-links)
rm -rf s1 s2
rsync -a src/ s1/
rsync -aL src/ s2/
ls -l s1/link.txt s2/link.txt
cat s2/link.txt
```

```bash
# 결과
lrwxrwxrwx 1 demo demo 10 Dec 29 17:31 s1/link.txt -> target.txt
-rw-r--r-- 1 demo demo 13 Dec 29 17:31 s2/link.txt
real content
```

`s1/link.txt` 는 앞 글자가 `l` 인 심볼릭 링크입니다. `s2/link.txt` 는 13바이트 일반 파일입니다.

원본 파일을 옮긴 뒤 바로 비워야 할 때는 `--remove-source-files` 를 씁니다. 전송이 성공한 비디렉터리 항목만 송신 쪽에서 지웁니다. 디렉터리 구조는 그대로 남깁니다.[^remove-src]

```bash
# 원본 src 를 보존하려고 복제본 move-src 에서 시험한다
#   --remove-source-files   수신 쪽에 복제가 끝난 원본 파일(디렉터리 제외)을 지운다
rm -rf move-src move-dst
cp -a src move-src
rsync -a --remove-source-files move-src/ move-dst/
find move-src | sort
```

```bash
# 결과
move-src
move-src/cache
move-src/conf
move-src/logs
```

`move-src` 안의 파일과 심볼릭 링크는 모두 지워졌고 빈 디렉터리 셋만 남았습니다. `move-dst` 쪽에는 원본 파일이 전부 들어 있습니다.

```bash
# 대상 move-dst 에 파일이 모두 옮겨졌는지 확인한다
find move-dst | sort
```

```bash
# 결과
move-dst
move-dst/app.conf
move-dst/cache
move-dst/cache/item.dat
move-dst/conf
move-dst/conf/db.conf
move-dst/link.txt
move-dst/logs
move-dst/logs/app.log
move-dst/target.txt
move-dst/temp.tmp
```

### rsyncd.conf 설정과 데몬 접속

> `rsyncd.conf` 는 상단 전역 설정과 `[모듈]` 절로 나뉩니다. 데몬을 띄운 뒤 `::모듈` 이나 `rsync://` 로 Push·Pull 전송을 합니다.

상시 운영하는 데몬은 `/etc/rsyncd.conf` 를 두고 기본 TCP 873 포트를 엽니다. Debian 은 `systemctl start rsync`, RHEL 계열은 `systemctl start rsyncd` 로 기동합니다. 포트 1024 미만(873) 바인딩이나 `use chroot = yes`(경로 격리)는 root 권한이 필요합니다.[^daemon-launch]

비루트 임시 시험이나 단발 배포에는 `rsync --daemon` 에 `--config` 와 1024 이상 `--port` 를 넘겨 띄울 수 있습니다. 「실습 준비」 에서 만든 `rsyncd.conf` 의 핵심 지시어는 다음과 같습니다.[^conf-params]

```bash
# rsyncd.conf 의 주요 지시어 역할 (「실습 준비」 설정과 root 기동용 uid·gid)
#   pid file       데몬 프로세스 ID(PID)를 기록하고 잠금을 유지하는 파일 경로다
#   log file       syslog 대신 데몬 접속·인증·오류 로그를 남길 파일 경로다
#   uid            root 기동 시 모듈 작업에 쓸 사용자다 (기본 nobody, 비루트는 무시)
#   gid            root 기동 시 모듈 작업에 쓸 그룹이다 (기본 nobody/nogroup, 비루트는 무시)
#   use chroot     yes 명시 시 chroot 성공 필수(비루트 실패), 미설정이면 실패해도 계속한다
#   hosts allow    접속을 허용할 클라이언트 IP·CIDR 목록이다
#   path           [모듈] 이 외부에 공개할 실제 디렉터리 경로다
#   read only      yes(기본값)면 다운로드는 되지만 업로드를 막는다
#   auth users     접속 인증을 요구할 가상 사용자 이름 목록이다
#   secrets file   "사용자:비밀번호" 쌍을 저장하는 파일 경로다 (600 권한 권장)
```

이제 비루트 임시 데몬을 포트 1873 에 띄우고 모듈 목록을 조회합니다.

```bash
# 임시 비루트 데몬을 백그라운드로 띄운다
#   --daemon       rsync 를 서버 데몬 모드로 기동한다
#   --no-detach    부모 프로세스에서 분리되지 않고 포그라운드(여기서는 &)로 유지한다
#   --config=파일  /etc/rsyncd.conf 대신 읽을 설정 파일 경로를 지정한다
#   --port=포트    기본 TCP 873 대신 사용할 포트를 지정한다
rsync --daemon --no-detach \
  --config=/tmp/trackc-rsync/rsyncd.conf \
  --port=1873 &
sleep 1
test -s /tmp/trackc-rsync/rsyncd.pid && echo "daemon up"    # daemon up

# 호스트만 지정하면 데몬이 공개한 모듈 목록과 comment 를 출력한다
rsync --list-only rsync://127.0.0.1:1873/    # backup         	Lab backup module
```

로컬에서 데몬 모듈로 보내는 전송이 Push, 데몬 모듈에서 로컬로 받는 전송이 Pull 입니다. `--password-file` 은 첫 줄을 비밀번호로 읽습니다. 파일이 other 에게 열려 있으면 클라이언트가 거부합니다.[^passfile]

```bash
# Push: ::모듈 구문과 --password-file 로 로컬 src/ 를 데몬 backup 모듈로 보낸다
# 보낸 파일이라 -i 첫 글자가 < 다
#   --password-file=파일  데몬 인증 비밀번호를 파일 첫 줄에서 읽는다 (other 권한 없어야 함, 600 권장)
rsync -ai \
  --port=1873 \
  --password-file=/tmp/trackc-rsync/client.pass \
  src/ syncuser@127.0.0.1::backup/
```

```bash
# 결과
<f+++++++++ app.conf
cL+++++++++ link.txt -> target.txt
<f+++++++++ target.txt
<f+++++++++ temp.tmp
cd+++++++++ cache/
<f+++++++++ cache/item.dat
cd+++++++++ conf/
<f+++++++++ conf/db.conf
cd+++++++++ logs/
<f+++++++++ logs/app.log
```

```bash
# Pull: rsync:// URL 과 RSYNC_PASSWORD 로 데몬 backup 모듈을 pulled/ 로 받는다
# 받은 파일이라 -i 첫 글자가 > 다
rm -rf pulled
RSYNC_PASSWORD=labpass rsync -ai \
  rsync://syncuser@127.0.0.1:1873/backup/ pulled/
```

```bash
# 결과
created directory pulled
cd+++++++++ ./
>f+++++++++ app.conf
cL+++++++++ link.txt -> target.txt
>f+++++++++ target.txt
>f+++++++++ temp.tmp
cd+++++++++ cache/
>f+++++++++ cache/item.dat
cd+++++++++ conf/
>f+++++++++ conf/db.conf
cd+++++++++ logs/
>f+++++++++ logs/app.log
```

`::모듈` 꼴에서 기본 포트 873 이 아닌 포트를 쓰려면 `--port=1873` 옵션을 함께 줍니다. `rsync://` 꼴은 주소 안에 `:1873` 을 바로 적습니다.

### 실습 정리

> 실습이 끝나면 아래 블록으로 포트 1873 임시 데몬을 멈추고 `/tmp/trackc-rsync` 를 지웁니다.

```bash
# PID 파일로 임시 데몬을 종료하고 실습 폴더를 삭제한다
kill "$(cat /tmp/trackc-rsync/rsyncd.pid)"
wait 2>/dev/null || true
cd /tmp
rm -rf /tmp/trackc-rsync
test ! -d /tmp/trackc-rsync && echo "cleaned"    # cleaned
```



## 주의사항과 동작 원리

> 설정 파일의 주석 위치나 보안 경계를 놓치면 데몬이 의도와 반대로 동작하거나 평문 데이터가 노출됩니다.

### rsyncd.conf 인라인 주석 금지

> `rsyncd.conf` 는 줄 맨 앞 `#` 만 주석으로 인식합니다. 설정 값 뒤에 `#` 을 붙이면 주석까지 값으로 읽어 불리언 설정이 깨집니다.

`rsyncd.conf(5)` 는 선행 공백 외의 문자 뒤에 나온 `#` 을 줄 내용의 일부로 취급합니다.[^conf-comment] 흔히 적는 `use chroot = yes   # ...` 나 `read only = no     # ...` 는 잘못된 불리언으로 거부됩니다.

그 결과 `read only` 는 기본값(`yes`)으로 되돌아가 업로드가 거부됩니다. 포트 1875 임시 데몬으로 재현합니다.

```bash
# 전용 임시 폴더를 만들어 인라인 # 주석이 들어간 bad.conf 로 업로드를 시도한다
WARN_DIR=/tmp/trackc-rsync-warn-comment
rm -rf "$WARN_DIR"
mkdir -p "$WARN_DIR/backup-root"
cd "$WARN_DIR"
echo 'inline check' > inline-test.txt
cat > bad.conf << EOF
pid file = $WARN_DIR/bad.pid
log file = $WARN_DIR/bad.log
use chroot = yes   # chroot on
read only = no     # writable
hosts allow = 127.0.0.1

[backup]
    path = $WARN_DIR/backup-root
EOF

rsync --daemon --no-detach \
  --config="$WARN_DIR/bad.conf" \
  --port=1875 &
BAD_PID=$!
sleep 1
rsync -ai --port=1875 inline-test.txt 127.0.0.1::backup/ 2>&1; echo "rc=$?"
grep 'Badly formed' "$WARN_DIR/bad.log" | head -n 2
kill "$BAD_PID" 2>/dev/null; wait "$BAD_PID" 2>/dev/null || true
cd /tmp
rm -rf "$WARN_DIR"
```

```bash
# 결과
ERROR: module is read only
rsync error: syntax or usage error (code 1) at main.c(1185) [Receiver=3.5.0]
rsync: [sender] read error: Connection reset by peer (104)
rc=1
2026/12/29 17:31:06 [756] Badly formed boolean in configuration file: "yes   # chroot on".
2026/12/29 17:31:06 [756] Badly formed boolean in configuration file: "no     # writable".
```

로그에 `"yes   # chroot on"` 과 `"no     # writable"` 전체가 불리언 값으로 읽힌 흔적이 남았습니다. 주석을 윗줄로 올리면 경고가 사라지고 업로드가 성공합니다.

```bash
# 바른 형태: 주석은 반드시 독립된 줄 맨 앞 # 으로 적는다
WARN_DIR=/tmp/trackc-rsync-warn-comment
rm -rf "$WARN_DIR"
mkdir -p "$WARN_DIR/backup-root"
cd "$WARN_DIR"
echo 'inline check' > inline-test.txt
cat > good.conf << EOF
pid file = $WARN_DIR/good.pid
log file = $WARN_DIR/good.log
# 비루트 임시 데몬이라 chroot 를 끈다
use chroot = no
# 업로드를 허용한다
read only = no
hosts allow = 127.0.0.1

[backup]
    path = $WARN_DIR/backup-root
EOF

rsync --daemon --no-detach \
  --config="$WARN_DIR/good.conf" \
  --port=1875 &
GOOD_PID=$!
sleep 1
rsync -ai --port=1875 inline-test.txt 127.0.0.1::backup/ 2>&1; echo "rc=$?"
grep -c 'Badly formed' "$WARN_DIR/good.log"
kill "$GOOD_PID" 2>/dev/null; wait "$GOOD_PID" 2>/dev/null || true
cd /tmp
rm -rf "$WARN_DIR"
```

```bash
# 결과
<f+++++++++ inline-test.txt
rc=0
0
```

### 데몬 보안 경계와 SSH 대안

> `rsync` 데몬 프로토콜은 인증만 제공하고 데이터는 암호화하지 않습니다. 신뢰할 수 없는 망에 TCP 873 을 그대로 열지 않습니다.

`rsyncd.conf(5)` 의 `SECURITY` 절 점검 항목 일곱 가지 가운데 이 시트 예와 직접 닿는 네 가지를 봅니다.[^conf-security]

- `uid = root` 와 `read only = no` 조합: 데몬 워커가 root 권한으로 파일을 쓰게 됩니다. 모듈마다 최소 권한 `uid`·`gid` 를 두고 업로드가 불필요하면 `read only = yes` 기본값을 유지합니다.
- 무인증(`auth users`·`secrets file` 누락) 노출: `auth users` 를 빼면 포트에 닿는 누구나 익명으로 접속합니다. `hosts allow` 로 대역을 좁히고 인증을 겁니다.
- 평문 TCP 873 전송: 데몬 프로토콜은 데이터 스트림을 암호화하지 않습니다. 기밀 데이터는 SSH(`-e ssh`, `호스트:경로`)나 앞단 TLS(전송 계층 보안) 프록시를 씁니다.
- 느슨한 비밀 파일 권한: 기본 `strict modes` 설정은 `secrets file` 권한을 검사합니다. other 읽기·쓰기 비트가 켜져 있으면 인증을 거부합니다.[^strict-modes]

전용 임시 폴더에 데몬을 띄운 뒤 `rsyncd.secrets` 권한을 644 와 640 으로 바꿔 `strict modes` 동작을 확인합니다.

```bash
# secrets file 을 644 로 풀면 거부되고(rc=5), group 읽기만 있는 640 은 허용된다(rc=0)
SEC_DIR=/tmp/trackc-rsync-warn-sec
rm -rf "$SEC_DIR"
mkdir -p "$SEC_DIR/backup-root"
cd "$SEC_DIR"
echo 'syncuser:labpass' > rsyncd.secrets
chmod 600 rsyncd.secrets
cat > rsyncd.conf << EOF
pid file = $SEC_DIR/rsyncd.pid
log file = $SEC_DIR/rsyncd.log
use chroot = no
hosts allow = 127.0.0.1

[backup]
    path = $SEC_DIR/backup-root
    auth users = syncuser
    secrets file = $SEC_DIR/rsyncd.secrets
EOF

rsync --daemon --no-detach \
  --config="$SEC_DIR/rsyncd.conf" \
  --port=1876 &
SEC_PID=$!
sleep 1
chmod 644 rsyncd.secrets
RSYNC_PASSWORD=labpass rsync --list-only \
  rsync://syncuser@127.0.0.1:1876/backup/ 2>&1; echo "rc644=$?"
grep 'secrets file' "$SEC_DIR/rsyncd.log" | tail -n 2
chmod 640 rsyncd.secrets
RSYNC_PASSWORD=labpass rsync --list-only \
  rsync://syncuser@127.0.0.1:1876/backup/ 2>&1; echo "rc640=$?"
kill "$SEC_PID" 2>/dev/null; wait "$SEC_PID" 2>/dev/null || true
cd /tmp
rm -rf "$SEC_DIR"
```

```bash
# 결과
@ERROR: auth failed on module backup
rsync error: error starting client-server protocol (code 5) at main.c(1954) [Receiver=3.5.0]
rc644=5
2026/12/29 18:09:25 [309] secrets file must not be other-accessible (see strict modes option)
2026/12/29 18:09:25 [309] auth failed on module backup from localhost (127.0.0.1) for syncuser: ignoring secrets file
drwxr-xr-x              0 2026/12/29 18:09:24 .
rc640=0
```

### 로컬 델타 비활성과 빈 디렉터리 잔존

> 로컬 경로끼리 복사할 때는 델타 전송이 기본으로 꺼져 있습니다. `--remove-source-files` 는 파일만 지워 빈 디렉터리를 남깁니다.

원본과 대상이 모두 로컬 경로이면 `rsync` 는 `--whole-file` 을 기본으로 켭니다. 변경된 블록만 고르지 않고 파일 전체를 다시 씁니다.[^wholefile-ref]

```bash
# 전용 임시 폴더에서 로컬 파일 끝에 한 줄만 덧붙여도 Matched data 가 0 임을 확인한다
DELTA_DIR=/tmp/trackc-rsync-warn-delta
rm -rf "$DELTA_DIR"
mkdir -p "$DELTA_DIR"
cd "$DELTA_DIR"
seq 1 50000 > big.txt
cp big.txt big-copy.txt
echo tail >> big.txt
rsync -ai --stats big.txt big-copy.txt | grep -E 'big.txt|Literal|Matched'
cd /tmp
rm -rf "$DELTA_DIR"
```

```bash
# 결과
>f.s....... big.txt
Literal data: 288,899 bytes
Matched data: 0 bytes
```

로컬에서 델타 전송을 강제로 켜는 `--no-whole-file` 비교는 [rsync 참조 시트](./rsync.md)의 「로컬 복사와 델타 전송」 에 있습니다.

`--remove-source-files` 역시 `mv` 와 다르게 동작합니다. 송신 쪽의 비디렉터리 파일만 지웁니다. 전송 중 원본 크기나 수정 시각이 바뀌면 오류를 내고 삭제를 건너뜁니다.[^remove-src]

전용 임시 폴더에 `move-src/sub/a.txt` 를 만들고 `--remove-source-files` 로 옮깁니다. 남은 빈 하위 디렉터리는 `find` 로 따로 정리합니다.

```bash
# move-src 자신은 남기고 비어 있는 하위 디렉터리만 지운다
EMPTY_DIR=/tmp/trackc-rsync-warn-empty
rm -rf "$EMPTY_DIR"
mkdir -p "$EMPTY_DIR/move-src/sub" "$EMPTY_DIR/move-dst"
cd "$EMPTY_DIR"
echo 'move me' > move-src/sub/a.txt
rsync -a --remove-source-files move-src/ move-dst/
find move-src | sort
find move-src -mindepth 1 -type d -empty -delete
find move-src | sort
cd /tmp
rm -rf "$EMPTY_DIR"
```

```bash
# 결과
move-src
move-src/sub
move-src
```



## 관련 문서

> 기본 옵션과 SSH 전송, 원격 대안 도구를 이어서 볼 수 있습니다.

- [rsync 참조 시트](./rsync.md) — 끝 슬래시 규칙, `-i` 출력 읽기, `--delete`, `-H`·`-A`·`-X`, SSH 원격 전송, 종료 코드 전체 목록
- [scp·sftp 참조 시트](../ssh/scp%C2%B7sftp.md) — 원격에 `rsync` 가 없거나 SSH 기반 단순 복사가 필요할 때
- [리눅스 명령어 시트](../README.md) — 다른 명령 시트 목록



## 참고 자료

> 검증 환경과 각주가 인용한 공식 매뉴얼입니다.

- 검증 환경: Debian GNU/Linux 12 (bookworm) 컨테이너, rsync 3.5.0+ds1-0+deb12u1(protocol 32), 비루트 일반 계정(`demo`). 2026-12-30 실행
- [rsync(1) 매뉴얼](https://download.samba.org/pub/rsync/rsync.1) — 인용은 Debian 12 컨테이너의 `man rsync` 원문. 2026-12-30 조회
- [rsyncd.conf(5) 매뉴얼](https://download.samba.org/pub/rsync/rsyncd.conf.5) — 인용은 Debian 12 컨테이너의 `man rsyncd.conf` 원문. 2026-12-30 조회

[^daemon-conn]: rsync(1) 3.5.0, CONNECTING TO AN RSYNC DAEMON — "Use either double-colon syntax or rsync:// URL syntax instead of the single-colon (remote shell) syntax.", "The first element of the \"path\" is actually a module name.", "Connections to an rsync daemon typically use TCP port 873." https://download.samba.org/pub/rsync/rsync.1
[^exit-ref]: rsync(1) 3.5.0, EXIT VALUES — "5 - Error starting client-server protocol", "10 - Error in socket I/O". 없는 모듈과 인증 실패에서 5, 닫힌 포트에서 10 이 나온 것은 Debian 12 컨테이너 실측입니다. https://download.samba.org/pub/rsync/rsync.1
[^filter]: rsync(1) 3.5.0, FILTER RULES (SIMPLE INCLUDE/EXCLUDE RULES) — "The default for any unmatched file/directory is for it to be included in the transfer", "The order of the rules is important because the first rule that matches is the one that takes effect. Thus, if an early rule excludes a file, no include rule that comes after it can have any effect.", "When a directory is excluded, all its contents and sub-contents are also excluded." https://download.samba.org/pub/rsync/rsync.1
[^exclude-from]: rsync(1) 3.5.0, `--exclude-from=FILE` — "Blank lines in the file are ignored, as are whole-line comments that start with ';' or '#' (filename rules that contain those characters are unaffected)." https://download.samba.org/pub/rsync/rsync.1
[^prune]: rsync(1) 3.5.0, `--prune-empty-dirs, -m` — "This option tells the receiving rsync to get rid of empty directories from the file-list, including nested directories that have no non-directory children." https://download.samba.org/pub/rsync/rsync.1
[^copy-links]: rsync(1) 3.5.0, `--links, -l` — "copy symlinks as symlinks". `--copy-links, -L` — "The sender transforms each symlink encountered in the transfer into the referent item, following the symlink chain to the file or directory that it references. If a symlink chain is broken, an error is output and the file is dropped from the transfer." https://download.samba.org/pub/rsync/rsync.1
[^remove-src]: rsync(1) 3.5.0, `--remove-source-files` — "This tells rsync to remove from the sending side the files (meaning non-directories) that are a part of the transfer and have been successfully duplicated on the receiving side.", "Rsync will skip the sender-side removal, and output an error, if the file's size or modify time has not stayed unchanged." https://download.samba.org/pub/rsync/rsync.1
[^daemon-launch]: rsyncd.conf(5) 3.5.0, LAUNCHING THE RSYNC DAEMON — "The daemon must run with root privileges if you wish to use chroot, to bind to a port numbered under 1024 (as is the default 873), or to set file ownership. Otherwise, it must just have permission to read and write the appropriate data, log, and lock files." https://download.samba.org/pub/rsync/rsyncd.conf.5
[^conf-params]: rsyncd.conf(5) 3.5.0, GLOBAL PARAMETERS·MODULE PARAMETERS — `pid file`, `log file`, `uid`, `gid`, `use chroot`, `hosts allow`, `path`, `read only` ("The default is for all modules to be read only."), `auth users` ("The default is for all users to be able to connect without a password"), `secrets file`. https://download.samba.org/pub/rsync/rsyncd.conf.5
[^passfile]: rsync(1) 3.5.0, `--password-file=FILE` — "The file should contain just the password on the first line (all other lines are ignored). Rsync will exit with an error if FILE is world readable or if a root-run rsync command finds a non-root-owned file." `RSYNC_PASSWORD` — "This environment variable allows you to set the password for an rsync daemon connection, which avoids the password prompt." https://download.samba.org/pub/rsync/rsync.1
[^conf-comment]: rsyncd.conf(5) 3.5.0, FILE FORMAT — "Any line beginning with a hash (#) is ignored, as are lines containing only whitespace. (If a hash occurs after anything other than leading whitespace, it is considered a part of the line's content.)" https://download.samba.org/pub/rsync/rsyncd.conf.5
[^conf-security]: rsyncd.conf(5) 3.5.0, SECURITY — 전체 일곱 항목은 `use chroot` 격리, 권한 낮추기(`uid`·`gid`·`read only`), 접속 제한, 강한 비밀·digest(`auth digest`), 암호화, 심볼릭 링크 보호(`munge symlinks`), `refuse options` 입니다. "Give each module a low-privilege \"uid\" and \"gid\" so a worker never serves files as root", "Keep modules \"read only\" unless they must accept uploads", "A module without \"auth users\" is reachable by anyone who can reach the port.", "The daemon protocol authenticates but does not encrypt the data stream. Do not expose a cleartext daemon to an untrusted network: front it with a TLS proxy (see the SSL/TLS Daemon Setup section below) or run it over ssh." https://download.samba.org/pub/rsync/rsyncd.conf.5
[^strict-modes]: rsyncd.conf(5) 3.5.0, `strict modes` — "If \"strict modes\" is true (the default), the secrets file is rejected if it is readable or writable by \"other\" (i.e. if any of the other-read or other-write permission bits is set), and, when the daemon is running as root, if the file is not owned by root." https://download.samba.org/pub/rsync/rsyncd.conf.5
[^wholefile-ref]: rsync(1) 3.5.0, `--whole-file, -W` — "This option disables rsync's delta-transfer algorithm, causing the whole of all transferred files to be sent.", "This is the default when both the source and destination are specified as local paths, but only if no batch-writing option is in effect." https://download.samba.org/pub/rsync/rsync.1
