---
title: "timedatectl·chronyc·hwclock 참조 시트"
tags: [linux, command, time, ntp, chrony, timedatectl, hwclock, rtc, reference]
status: draft
source:
  - https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html
  - https://www.freedesktop.org/software/systemd/man/latest/systemd-timedated.service.html
  - https://chrony-project.org/doc/4.3/chronyc.html
  - https://chrony-project.org/doc/4.3/chronyd.html
  - https://chrony-project.org/doc/4.3/chrony.conf.html
  - https://man7.org/linux/man-pages/man8/hwclock.8.html
related:
  - ./date.md
  - ../../network/06-03.NTP%C2%B7chrony%C2%B7%EC%8B%9C%EA%B3%84%20%EB%8F%99%EA%B8%B0%ED%99%94.md
  - ../service/systemctl.md
  - ../../../book/learning-modern-linux/06-01.%EB%A8%BC%EC%A0%80%20%EC%BC%9C%EC%A7%80%EB%8A%94%20%EA%B2%83%20%ED%95%98%EB%82%98%EA%B0%80%20%EB%82%98%EB%A8%B8%EC%A7%80%20%EC%A0%84%EB%B6%80%EB%A5%BC%20%EC%BC%A0%EB%8B%A4.md
  - ../README.md
updated: "2026-12-30"
---

# 시각·NTP·RTC 참조 시트

---

> 시스템 시간대와 NTP 유닛을 다루는 `timedatectl`, 동기화 상태를 진단하는 `chronyc`, 하드웨어 시계(RTC)를 읽고 쓰는 `hwclock` 의 실행·판독·함정을 모았습니다.

## 개요

> 세 명령은 각각 시간대·서비스 제어, NTP 데몬 제어·진단, RTC 직접 접근을 맡습니다.

`timedatectl` 은 `systemd` 패키지에 속하고, `chronyc` 는 `chrony` 패키지입니다. `hwclock` 은 Debian 12 에서 분리된 `util-linux-extra` 패키지의 외부 바이너리입니다.

실측 환경은 Debian 12 `lml-deb` VM(aarch64)입니다. 버전은 `systemd 252.39-1~deb12u2`, `chrony 4.3-2+deb12u3`, `util-linux-extra 2.38.1-5+deb12u4` 입니다.

RHEL 계열 기본 유닛은 `chronyd.service` 입니다. Debian 12 는 `chrony.service` 가 기본이며 `chronyd.service` 별칭 링크를 둡니다.[^env-diff]



## 핵심 문법

> 대상을 관리하는 층위(OS 시간대, `chronyd` 데몬, `/dev/rtc0`)에 맞춰 명령과 하위 명령을 고릅니다.

```bash
# 호출 형태 (--help 원문)
timedatectl [OPTIONS...] COMMAND ...
chronyc [OPTION]... [COMMAND]...
chronyd [OPTION]... [DIRECTIVE]...
hwclock [function] [option...]

# 시스템 시각·타임존·NTP 상태 확인 (시스템 시각·타임존·NTP 상태 확인)
timedatectl status
timedatectl show
timedatectl list-timezones | grep Seoul
sudo timedatectl set-timezone Asia/Seoul
timedatectl timesync-status

# chrony 소스·추적 상태 판독 (chrony 소스·추적 상태 판독)
chronyc sources -v
chronyc sourcestats
chronyc tracking
chronyc activity
sudo chronyc ntpdata <IP 또는 호스트>

# 수동 동기화와 오프셋 일회성 조회 (수동 동기화와 오프셋 일회성 조회)
chronyc waitsync 1 0.1
sudo chronyc burst 2/4
sudo chronyc makestep
sudo chronyc reload sources
/usr/sbin/chronyd -Q 'pool pool.ntp.org iburst'

# 하드웨어 시계 조회와 동기화 (하드웨어 시계 조회와 동기화)
sudo hwclock --show --verbose
```

### chronyc sources 기호와 열

> `chronyc sources` 출력의 앞 두 글자(`M`·`S`)와 8진수 `Reach` 로 소스 건전성을 가립니다.

뜻은 `chronyc(1)` 4.3 매뉴얼을 따랐습니다.[^chronyc-sources]

```bash
# 첫 열 M(모드): ^ 서버, = 피어, # 로컬 참조 시계
# 둘째 열 S(선택 상태)
# ^*   현재 채택된 최선 소스
# ^+   최선 소스와 결합해 쓰는 추가 소스
# ^-   선택 가능하지만 지금은 쓰지 않는 소스
# ^?   연결 불가, 미동기화, 표본 부족으로 선택 불가
# ^x   다수 소스와 어긋나는 falseticker 의심 소스
# ^~   응답 변동 폭이 너무 큰 소스

# 나머지 열
# Stratum       소스의 계층 번호 (1 이 로컬 참조 시계 직결)
# Poll          폴링 간격의 log2 초 값 (6 이면 64초)
# Reach         최근 8회 응답 이력 8진수 (377 이면 8회 연속 성공, 0 이면 전패)
# LastRx        마지막 유효 표본 수신 뒤 경과 시간
# Last sample   보정 오프셋[실측 오프셋] +/- 추정 오차 한계
```



## 종료 코드

> 세 명령 모두 성공하면 `0`, 실패하면 `0` 이 아닌 값(일반적으로 `1`)을 돌려줍니다.

각 명령의 실패 원인과 권한 경계가 달라 명령별로 나눠 적었습니다.[^exit-codes] Debian 12 비-root 로그인 셸 `PATH` 엔 `/sbin` 이 없어 `hwclock` 이 `127` 을 냅니다.

```bash
# timedatectl
# 0   성공
# 1   실패 (알 수 없는 옵션·동사, NTP 활성 중 set-time 거부 등)
timedatectl --badopt 2>&1; echo $?

# chronyc
# 0   성공
# 1   실패 (알 수 없는 명령, 501 Not authorised, waitsync 시간 초과)
chronyc boguscmd 2>&1; echo $?
chronyc makestep 2>&1; echo $?

# hwclock
# 0   EXIT_SUCCESS
# 1   EXIT_FAILURE (문법 오류, RTC 장치 접근 불가 등)
sudo hwclock --badopt 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
timedatectl: unrecognized option '--badopt'
1
Unrecognized command
1
501 Not authorised
1
hwclock: unrecognized option '--badopt'
Try 'hwclock --help' for more information.
1
```



## 유스케이스

> 「실습 준비」 부터 아래로 따라 치면 조회·진단을 마치고 타임존을 원복할 수 있습니다.

시계 계층과 `slew`(시계 속도를 조절해 서서히 맞추는 방식)·`step`(시계를 한 번에 점프해 맞추는 방식) 원리는 [NTP·chrony·시계 동기화](../../network/06-03.NTP%C2%B7chrony%C2%B7%EC%8B%9C%EA%B3%84%20%EB%8F%99%EA%B8%B0%ED%99%94.md)로 넘깁니다. 날짜 변환·계산은 [date 참조 시트](./date.md)를 봅니다.

### 실습 준비

> 필요한 패키지를 설치하고, `systemd-timedated` 가 `chrony` 를 인식하게 만든 뒤 원래 타임존을 저장합니다.

`apt-get install` 은 이미 설치된 환경에서도 안전하게 지나갑니다. Debian 12 에서 `chrony` 와 `systemd-timesyncd` 는 둘 다 `Conflicts: time-daemon` 이라 `chrony` 를 설치하면 `systemd-timesyncd` 가 제거됩니다. `chrony` 설치 전에 `systemd-timedated` 가 떠 있으면 `ntp-units.d` 목록을 다시 읽도록 한 번 재시작합니다. 「실습 정리」가 되돌리는 범위는 타임존뿐이며 `chrony` 설치와 `set-ntp true` 는 유지됩니다.

```bash
# 임시 작업 폴더를 만들고 chrony·util-linux-extra 패키지를 설치한다
mkdir -p /tmp/cmdlab-time
sudo apt-get update -qq && sudo apt-get install -y -qq chrony util-linux-extra

# chrony 설치 전 떠 있던 systemd-timedated 가 ntp-units.d 를 다시 읽게 한다
sudo systemctl restart systemd-timedated
sudo timedatectl set-ntp true

# chrony 활성 상태와 패키지 버전을 확인한다
systemctl is-active chrony
dpkg-query -W -f='${Package} ${Version}\n' systemd chrony util-linux-extra

# 원래 타임존을 저장한다 (「시스템 시각·타임존·NTP 상태 확인」, 「실습 정리」 에서 사용)
ORIG_TZ=$(timedatectl show -p Timezone --value)
echo "$ORIG_TZ" > /tmp/cmdlab-time/orig-tz
echo "$ORIG_TZ"
```

```bash
# 결과 (실측 · lml-deb)
active
chrony 4.3-2+deb12u3
systemd 252.39-1~deb12u2
util-linux-extra 2.38.1-5+deb12u4
Asia/Seoul
```

### 시스템 시각·타임존·NTP 상태 확인

> `timedatectl` 로 현재 시각·시간대·NTP 활성 여부를 읽고, 타임존을 잠시 바꿨다가 즉시 원복합니다.

시스템 시계 값은 바꾸지 않고 `/etc/localtime` 링크만 바꿨다가 되돌립니다.[^timedatectl-tz]

```bash
# 현재 로컬·UTC 시각, RTC, 시간대, NTP 동기화 상태를 사람용으로 조회한다
timedatectl status

# 같은 정보를 스크립트용 키=값 형식으로 출력한다
#   timedatectl show   기계가 읽기 쉬운 속성 목록 출력
timedatectl show

# 타임존 목록에서 서울 항목을 찾는다
timedatectl list-timezones | grep Seoul
```

```bash
# 결과 (실측 · lml-deb)
               Local time: Wed 2026-12-30 13:53:50 KST
           Universal time: Wed 2026-12-30 04:53:50 UTC
                 RTC time: n/a
                Time zone: Asia/Seoul (KST, +0900)
System clock synchronized: yes
              NTP service: active
          RTC in local TZ: no
Timezone=Asia/Seoul
LocalRTC=no
CanNTP=yes
NTP=yes
NTPSynchronized=yes
TimeUSec=Wed 2026-12-30 13:53:50 KST
Asia/Seoul
```

`lml-deb` 는 가상 환경이라 `RTC time: n/a` 로 나옵니다. 이어서 타임존 변경·원복과 `timesync-status` 동작을 확인합니다.

```bash
# 타임존을 UTC 로 잠시 바꾼 뒤 저장한 ORIG_TZ 로 즉시 원복한다
#   timedatectl set-timezone   /etc/localtime 심볼릭 링크를 바꿔 시간대 지정
#   timedatectl show -p        지정한 속성만 출력
#   timedatectl show --value   속성 이름 없이 값만 출력
sudo timedatectl set-timezone UTC
timedatectl show -p Timezone --value
sudo timedatectl set-timezone "$ORIG_TZ"
timedatectl show -p Timezone --value

# timesync-status 는 systemd-timesyncd 전용이라 chrony 환경에서는 실패한다
timedatectl timesync-status 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
UTC
Asia/Seoul
Failed to query server: The name org.freedesktop.timesync1 was not provided by any .service files
1
```

`timesync-status` 실패는 `chrony` 장애가 아닙니다. `systemd-timesyncd` D-Bus 서비스가 없기 때문입니다.[^timedatectl-timesync]

### chrony 소스·추적 상태 판독

> `chronyc` 의 읽기 전용 조회로 상위 서버 연결 상태, 오프셋 통계, 추적 품질, 패킷 상세를 확인합니다.

`sources`·`sourcestats`·`tracking`·`activity` 는 비-root 로도 로컬 네트워크 소켓에서 조회됩니다.[^chronyc-auth]

```bash
# 연결된 NTP 서버 목록과 상태를 본다 (-v 는 열 설명 헤더를 함께 출력한다)
#   chronyc sources -v   M·S 기호와 열 의미 안내 헤더 표시
chronyc sources
chronyc sources -v
```

```bash
# 결과 (실측 · lml-deb)
MS Name/IP address         Stratum Poll Reach LastRx Last sample               
===============================================================================
^- 121.174.142.82                3   6    17    21  +2157us[+2157us] +/-   49ms
^- mail.zeroweb.kr               3   6   377    28   +965us[+3319us] +/-   50ms
^* 1.233.45.150                  2   6   377    27    +72us[+2426us] +/- 3600us
^- mail.innotab.com              2   6   377    26  +2386us[+2386us] +/- 8681us

  .-- Source mode  '^' = server, '=' = peer, '#' = local clock.
 / .- Source state '*' = current best, '+' = combined, '-' = not combined,
| /             'x' = may be in error, '~' = too variable, '?' = unusable.
||                                                 .- xxxx [ yyyy ] +/- zzzz
||      Reachability register (octal) -.           |  xxxx = adjusted offset,
||      Log2(Polling interval) --.      |          |  yyyy = measured offset,
||                                \     |          |  zzzz = estimated error.
||                                 |    |           \
MS Name/IP address         Stratum Poll Reach LastRx Last sample               
===============================================================================
^- 121.174.142.82                3   6    17    22  +2157us[+2157us] +/-   49ms
^- mail.zeroweb.kr               3   6   377    28   +965us[+3319us] +/-   50ms
^* 1.233.45.150                  2   6   377    27    +72us[+2426us] +/- 3600us
^- mail.innotab.com              2   6   377    26  +2386us[+2386us] +/- 8681us
```

`^*` 소스가 하나 있고 `Reach` 값이 `377` 에 가까우면 정상 수신 중입니다. 이어서 통계·종합 지표·활성 소스 개수를 봅니다.

```bash
# 소스별 오프셋 통계와 드리프트 추정치를 확인한다
chronyc sourcestats

# 커널 시계의 종합 동기화 지표를 본다
chronyc tracking

# online·offline·burst 상태의 소스 개수를 요약한다
chronyc activity
```

```bash
# 결과 (실측 · lml-deb)
Name/IP Address            NP  NR  Span  Frequency  Freq Skew  Offset  Std Dev
==============================================================================
121.174.142.82              4   3     6     -1.679   3120.606  +2162us   464us
mail.zeroweb.kr             7   3   179   +945.117    239.042    +25ms  6879us
1.233.45.150                7   3   179   +945.382    145.087    +25ms  4631us
mail.innotab.com            8   3   181   +929.325    238.264    +19ms  7442us
Reference ID    : 01E92D96 (1.233.45.150)
Stratum         : 3
Ref time (UTC)  : Wed Dec 30 04:53:24 2026
System time     : 0.000002799 seconds fast of NTP time
Last offset     : +0.002353691 seconds
RMS offset      : 0.049272105 seconds
Frequency       : 29.062 ppm slow
Residual freq   : +945.382 ppm
Skew            : 1000000.000 ppm
Root delay      : 0.006890079 seconds
Root dispersion : 26.540269852 seconds
Update interval : 2.0 seconds
Leap status     : Normal
200 OK
4 sources online
0 sources offline
0 sources doing burst (return to online)
0 sources doing burst (return to offline)
0 sources with unknown address
```

`tracking` 은 남은 오차 `System time`, `Last offset`, `Leap status` 를 먼저 봅니다. 이어서 `ntpdata` 로 현재 채택된 소스의 NTP 패킷 지표를 확인합니다.

```bash
# 현재 채택된 상위 소스의 NTP 패킷 상세를 본다 (root 권한 필요)
# Local address 줄은 내부 IP 노출을 피하려고 제외했다
ref=$(chronyc tracking | awk -F'[()]' '/^Reference ID/ {print $2}')
sudo chronyc ntpdata "$ref" | grep -v '^Local address'
```

```bash
# 결과 (실측 · lml-deb)
Remote address  : 1.233.45.150 (01E92D96)
Remote port     : 123
Leap status     : Normal
Version         : 4
Mode            : Server
Stratum         : 2
Poll interval   : 6 (64 seconds)
Precision       : -25 (0.000000030 seconds)
Root delay      : 0.000153 seconds
Root dispersion : 0.000153 seconds
Reference ID    : C0A800DD ()
Reference time  : Wed Dec 30 04:51:20 2026
Offset          : -0.002425664 seconds
Peer delay      : 0.006737491 seconds
Peer dispersion : 0.000001746 seconds
Response time   : 0.000011080 seconds
Jitter asymmetry: +0.00
NTP tests       : 111 111 1111
Interleaved     : No
Authenticated   : No
TX timestamping : Kernel
RX timestamping : Kernel
Total TX        : 10
Total RX        : 10
Total valid RX  : 10
Total good RX   : 10
```

`ntpdata` 는 유닉스 도메인 소켓을 쓰므로 비-root 로 실행하면 `501 Not authorised` 로 거절됩니다.[^chronyc-auth] `NTP tests : 111 111 1111` 과 `Total valid RX`·`Total good RX` 증가로 유효 응답을 확인합니다.

### 수동 동기화와 오프셋 일회성 조회

> 대기 확인·추가 표본 수집·강제 보정·소스 재적재 명령과, 시계를 바꾸지 않는 일회성 오프셋 조회를 실행합니다.

`burst`·`makestep`·`reload sources` 는 유닉스 도메인 소켓이 필요해 `sudo` 로 실행합니다.[^chronyc-auth]

```bash
# 최대 1회, 남은 오차 0.1초 이내로 동기화됐는지 확인한다
#   chronyc waitsync   최대 시도 횟수, 허용 오차(초) 순으로 대기 조건 지정
chronyc waitsync 1 0.1; echo $?

# 즉시 추가 표본을 수집한다 (good/max, root 권한 필요)
sudo chronyc burst 2/4

# 현재 추정 오차를 즉시 step 으로 보정한다 (실행 중인 DB·로그에 영향 주의)
sudo chronyc makestep

# sourcedir 의 *.sources 파일을 다시 읽는다
sudo chronyc reload sources
```

```bash
# 결과 (실측 · lml-deb)
try: 1, refid: 01E92D96, correction: 0.000002799, skew: 1000000.000
0
200 OK
200 OK
200 OK
```

운영 중 `chronyc makestep` 은 시계를 한 번에 점프시켜 경과 시간 계산과 로그 순서를 흔들 수 있습니다.[^chronyc-makestep] 시계를 건드리지 않고 외부 서버와 오차만 재려면 `chronyd -Q` 를 씁니다.[^chronyd-q]

```bash
# 시스템 시계를 건드리지 않고 오프셋만 한 번 조회한다 (-Q 는 비-root 실행 가능)
#   chronyd -Q   시계를 바꾸지 않고 오프셋만 로그 출력 뒤 종료
/usr/sbin/chronyd -Q 'pool pool.ntp.org iburst' 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
2026-12-30T04:53:51Z chronyd version 4.3 starting (+CMDMON +NTP +REFCLOCK +RTC +PRIVDROP +SCFILTER +SIGND +ASYNCDNS +NTS +SECHASH +IPV6 -DEBUG)
2026-12-30T04:53:51Z Disabled control of system clock
2026-12-30T04:53:51Z Received KoD RATE from 121.174.142.82
2026-12-30T04:53:55Z System clock wrong by -0.009749 seconds (ignored)
2026-12-30T04:53:55Z chronyd exiting
0
```

출력의 `Disabled control of system clock` 과 `(ignored)` 가 시계를 바꾸지 않았다는 표시입니다.

### 하드웨어 시계 조회와 동기화

> `hwclock` 으로 RTC 장치 접근을 확인하고, 가상 환경에서 미지원인 항목과 실제 쓰기 구문을 구분합니다.

`lml-deb` VM 은 `/dev/rtc` 심볼릭 링크만 있고 대상 `/dev/rtc0` 가 없어 조회부터 오류를 냅니다.

```bash
# RTC 장치 노드 존재 여부를 확인한다
ls -la /dev/rtc /dev/rtc0 2>&1; echo $?

# 하드웨어 시계 조회를 시도한다 (--show 는 -r 과 같다, 2>&1 시 stderr 가 먼저 출력된다)
#   hwclock --show      RTC 시각 출력 (-r 과 동일)
#   hwclock --verbose   탐색 경로와 내부 단계 출력
sudo hwclock --show --verbose 2>&1; echo $?

# /sbin/hwclock 절대 경로로 비-root 조회도 같은 장치 오류(1)를 낸다
/sbin/hwclock --show 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
ls: cannot access '/dev/rtc0': No such file or directory
lrwxrwxrwx 1 root root 4 Dec 26 00:27 /dev/rtc -> rtc0
2
hwclock: Cannot access the Hardware Clock via any known method.
hwclock from util-linux 2.38.1
System Time: 1798606435.953304
Trying to open: /dev/rtc0
Trying to open: /dev/rtc
Trying to open: /dev/misc/rtc
No usable clock interface found.
1
hwclock: Cannot access the Hardware Clock via any known method.
hwclock: Use the --verbose option to see the details of our search for an access method.
1
```

가상 머신과 컨테이너는 물리 RTC 장치를 노출하지 않는 경우가 많습니다. 아래 구문은 `/dev/rtc0` 가 없는 `lml-deb` 에서 실행하지 않았으며, 실제 RTC 서버에서만 씁니다.[^hwclock-opts]

```bash
# 미실행 구문 예시 (lml-deb 에 /dev/rtc0 가 없어 실행하지 않음)
#   hwclock --utc         RTC 를 UTC 기준으로 해석 (-u)
#   hwclock --localtime   RTC 를 로컬 시간대 기준으로 해석 (-l)
#   hwclock --systohc     시스템 시계 값을 RTC 로 저장 (-w)
#   hwclock --hctosys     RTC 값을 시스템 시계로 적용 (-s, 부팅 초기 전용)
# sudo hwclock --show --utc
# sudo hwclock --show --localtime
# sudo hwclock --systohc --utc
# sudo hwclock --hctosys --utc
```

### 실습 정리

> 「실습 준비」 에서 저장한 타임존으로 원복하고 임시 폴더를 지웁니다(패키지 설치·NTP 설정은 유지).

```bash
# 저장한 원래 타임존을 복구하고 임시 폴더를 지운다
ORIG_TZ=$(cat /tmp/cmdlab-time/orig-tz)
sudo timedatectl set-timezone "$ORIG_TZ"
timedatectl show -p Timezone --value
rm -rf /tmp/cmdlab-time
ls -d /tmp/cmdlab-time 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
Asia/Seoul
ls: cannot access '/tmp/cmdlab-time': No such file or directory
2
```



## 주의사항과 동작 원리

> 각 소절은 「실습 정리」 뒤에도 단독으로 실행할 수 있습니다.

### NTP 활성 중 수동 시각 변경 거부

> `timedatectl set-ntp true` 상태에서는 `timedatectl set-time` 이 거부되므로 시계는 바뀌지 않습니다.

설치 직후 `systemd-timedated` 가 옛 상태를 들고 있으면 `set-time` 이 통과할 수 있습니다. 시계를 실제로 바꾸는 위험 때문에 이 시트에서는 미재현이며, 단독 실행 시 먼저 `systemctl restart systemd-timedated` 로 재시작해 `NTP=yes` 를 확인합니다.

```bash
# systemd-timedated 가 chrony 를 인식하도록 재시작하고 NTP 를 켠다
sudo systemctl restart systemd-timedated
sudo timedatectl set-ntp true
timedatectl show -p CanNTP -p NTP

# NTP=yes 일 때만 수동 시각 변경을 시도한다 (아니면 실행하지 않는다)
if [ "$(timedatectl show -p NTP --value)" = yes ]; then
  sudo timedatectl set-time "2026-12-30 12:00:00" 2>&1; echo $?
else
  echo "skipped: NTP is not enabled"
fi
```

```bash
# 결과 (실측 · lml-deb)
CanNTP=yes
NTP=yes
Failed to set time: Automatic time synchronization is enabled
1
```

`date -s` 는 D-Bus 잠금 없이 커널 시계를 바꿉니다. `chronyd` 가 다시 맞추지만 기본 `makestep 1 3` 에서는 시작 뒤 세 번까지만 `step` 합니다. 그 뒤에는 `slew`(기본 최대 83,333.333 ppm)라 큰 오차는 오래 남습니다.[^chrony-makestep] 수동 고정 전에는 `sudo timedatectl set-ntp false` 를 먼저 실행합니다.[^timedatectl-ntp]

### timesyncd와 chrony 유닛 충돌

> `timedatectl set-ntp` 는 `ntp-units.d` 목록의 첫 번째 존재하는 유닛을 고르므로 두 데몬을 함께 켜면 안 됩니다.

`systemd-timedated` 는 `ntp-units.d/*.list` 를 읽어 우선순위를 정합니다. 탐색 순서는 `/etc`, `/run`, `/usr/local/lib`, `/usr/lib` 입니다.[^timedated-units]

```bash
# timedatectl set-ntp 가 읽는 NTP 유닛 우선순위 목록을 확인한다
ls /usr/lib/systemd/ntp-units.d/
cat /usr/lib/systemd/ntp-units.d/*.list

# 두 동기화 데몬이 동시에 active 가 아닌지 확인한다 (하나라도 active 면 0)
systemctl is-active chrony systemd-timesyncd; echo $?
```

```bash
# 결과 (실측 · lml-deb)
50-chrony.list
chrony.service
active
inactive
0
```

`lml-deb` 에는 `systemd-timesyncd` 가 설치돼 있지 않아 `inactive` 로 나옵니다. Debian 계열은 `Conflicts: time-daemon` 으로 동시 설치가 막혀 있습니다. RHEL 계열처럼 두 패키지가 함께 설치될 수 있는 배포판에서는 커널 시계를 서로 당겨 오차가 흔들리므로 한쪽만 켭니다.

### 커널 11분 모드와 hwclock 점프 위험

> `rtcsync` 가 켜진 리눅스는 커널이 11분마다 RTC 를 자동 갱신하므로 가동 중 `hwclock --hctosys` 를 실행하면 안 됩니다.

운영 중 `--hctosys` 를 호출하면 `slew` 없이 시계를 단번에 점프시켜 DB·로그·TLS 판정을 흔듭니다.[^hwclock-jump]

```bash
# chrony 설정의 rtcsync 활성 여부를 확인한다
grep -E '^(rtcsync|rtcfile)' /etc/chrony/chrony.conf

# RTC 장치와 /etc/adjtime 존재 여부를 확인한다 (가동 중 --hctosys 실행 금지)
ls -la /dev/rtc /dev/rtc0 /etc/adjtime 2>&1; echo $?
```

```bash
# 결과 (실측 · lml-deb)
rtcsync
ls: cannot access '/dev/rtc0': No such file or directory
ls: cannot access '/etc/adjtime': No such file or directory
lrwxrwxrwx 1 root root 4 Dec 26 00:27 /dev/rtc -> rtc0
2
```

리눅스에서 `rtcsync` 는 `rtcfile` 과 함께 쓸 수 없고 커널 11분 모드를 켭니다.[^chrony-rtcsync] 이미 갱신된 RTC 에 `--hctosys` 를 쓰면 `/etc/adjtime` 보정이 중복돼 시각이 틀어집니다.[^hwclock-jump]



## 관련 문서

> 개념 배경과 관련 명령 시트입니다.

- [date 참조 시트](./date.md) — 날짜 형식 변환, 상대 날짜, 에포크 초 계산
- [NTP·chrony·시계 동기화](../../network/06-03.NTP%C2%B7chrony%C2%B7%EC%8B%9C%EA%B3%84%20%EB%8F%99%EA%B8%B0%ED%99%94.md) — 시계 계층 이론, `slew` 와 `step`, `/etc/chrony.conf` 설계
- [systemctl 참조 시트](../service/systemctl.md) — `chrony.service` 같은 systemd 유닛 제어
- [먼저 켜지는 것 하나가 나머지 전부를 켠다](../../../book/learning-modern-linux/06-01.%EB%A8%BC%EC%A0%80%20%EC%BC%9C%EC%A7%80%EB%8A%94%20%EA%B2%83%20%ED%95%98%EB%82%98%EA%B0%80%20%EB%82%98%EB%A8%B8%EC%A7%80%20%EC%A0%84%EB%B6%80%EB%A5%BC%20%EC%BC%A0%EB%8B%A4.md) — 부팅과 systemd PID 1 구조 배경
- [리눅스 명령어 시트](../README.md) — 다른 명령 참조 시트 목록



## 참고 자료

> 검증 환경과 직접 대조한 공식 문서·`man` 원문입니다.

- 검증 환경: Debian 12 (bookworm) `lml-deb` VM (aarch64, `systemd 252.39-1~deb12u2`, `chrony 4.3-2+deb12u3`, `util-linux-extra 2.38.1-5+deb12u4`)
- 미실행 항목: `hwclock --utc`, `--localtime`, `--systohc`, `--hctosys` 쓰기·적용 명령(`lml-deb` 에 `/dev/rtc0` 없음)
- 미재현 항목: `systemd-timedated` 옛 상태에서의 `set-time` 통과 경로(실제 시계 변경 위험)
- [timedatectl(1)](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) — Debian 12 설치 `timedatectl(1)` 대조
- [systemd-timedated.service(8)](https://www.freedesktop.org/software/systemd/man/latest/systemd-timedated.service.html) — Debian 12 설치 `systemd-timedated.service(8)` 대조
- [chronyc(1) 4.3](https://chrony-project.org/doc/4.3/chronyc.html) — Debian 12 설치 `chronyc(1)` 대조
- [chronyd(8) 4.3](https://chrony-project.org/doc/4.3/chronyd.html) — Debian 12 설치 `chronyd(8)` 대조
- [chrony.conf(5) 4.3](https://chrony-project.org/doc/4.3/chrony.conf.html) — Debian 12 설치 `chrony.conf(5)` 대조
- [hwclock(8)](https://man7.org/linux/man-pages/man8/hwclock.8.html) — Debian 12 설치 `hwclock(8)` 대조

[^env-diff]: Debian 12 `dpkg -S /sbin/hwclock` 실측에서 `hwclock` 은 `util-linux-extra` 패키지에 속합니다. Debian 12 는 `/etc/systemd/system/chronyd.service -> /lib/systemd/system/chrony.service` 별칭을 생성하며, `/dev/rtc0` 가 없는 `lml-deb` 가상 환경에서는 `hwclock` 접근이 실패합니다.
[^chronyc-sources]: `chronyc(1)` 4.3 (`sources`) — "A value of 377 indicates that a valid reply was received for all from the last eight transmissions."
[^exit-codes]: `timedatectl(1)` EXIT STATUS — "On success, 0 is returned, a non-zero failure code otherwise." `hwclock(8)` EXIT STATUS — "EXIT_SUCCESS ('0' on POSIX systems)", "EXIT_FAILURE ('1' on POSIX systems)". `chronyc(1)` 4.3 에는 별도 EXIT STATUS 절이 없으며, `waitsync` 의 "returning a non-zero error code" 설명과 이 시트의 실측을 따랐습니다.
[^timedatectl-tz]: `timedatectl(1)` (`set-timezone`) — "This call will alter the /etc/localtime symlink."
[^timedatectl-timesync]: `timedatectl(1)` (`timesync-status`) — "The following commands are specific to systemd-timesyncd.service(8)."
[^chronyc-auth]: `chronyc(1)` 4.3 DESCRIPTION — "Only the following monitoring commands, which do not affect the behaviour of chronyd, are allowed from the network: activity, manual list, rtcdata, smoothing, sourcename, sources, sourcestats, tracking, waitsync. ... All other commands are allowed only through the Unix domain socket."
[^chronyc-makestep]: `chronyc(1)` 4.3 (`makestep`) — "BE WARNED: Certain software will be seriously affected by such jumps in the system time."
[^chronyd-q]: `chronyd(8)` 4.3 (`-Q`) — "This option is similar to the -q option, except it only prints the offset without making any corrections of the clock and it allows chronyd to be started without root privileges."
[^hwclock-opts]: `hwclock(8)` (`-l, --localtime; -u, --utc`, `-w, --systohc`, `-s, --hctosys`) — "If the adjtime file doesn't exist, the default is UTC." 이 시트의 `lml-deb` 환경에는 `/dev/rtc0` 와 `/etc/adjtime` 이 없어 쓰기·적용 명령은 실행하지 않고 구문만 남겼습니다.
[^chrony-makestep]: `chrony.conf(5)` 4.3 (`makestep`, `maxslewrate`) — "This directive forces chronyd to step the system clock if the adjustment is larger than a threshold value, but only if there were no more clock updates since chronyd was started than the specified limit." / "By default, the maximum slew rate is set to 83333.333 ppm (one twelfth)." `lml-deb` `/etc/chrony/chrony.conf` 기본값은 `makestep 1 3` 입니다.
[^timedatectl-ntp]: `timedatectl(1)` (`set-ntp`) — "If the argument is true, this enables and starts the first existing network synchronization service. If the argument is false, then this disables and stops the known network synchronization services." `set-time` 거부는 이 시트의 `lml-deb` 실측 결과입니다.
[^timedated-units]: `systemd-timedated.service(8)` — "systemd-timedated will look for files with a '.list' extension in ntp-units.d/ directories. ... Files in /etc/ override files with the same name in /run/, /usr/local/lib/, and /lib/." 환경 변수 `$SYSTEMD_TIMEDATED_NTP_SERVICES` 가 있으면 파일 목록보다 우선합니다.
[^chrony-rtcsync]: `chrony.conf(5)` 4.3 (`rtcsync`) — "This directive cannot be used with the rtcfile directive. On Linux, the RTC copy is performed by the kernel every 11 minutes."
[^hwclock-jump]: `hwclock(8)` (`-s, --hctosys`) — "This function should never be used on a running system. Jumping system time will cause problems, such as corrupted filesystem timestamps. Also, if something has changed the Hardware Clock, like NTP's '11 minute mode', then --hctosys will set the time incorrectly by including drift compensation."
