---
title: tcpdump 참조 시트
tags: [linux, cheatsheet, tcpdump, packet, pcap, network, cli, reference]
status: final
source:
  - tcpdump(1) official man page (https://www.tcpdump.org/manpages/tcpdump.1.html)
  - pcap-filter(7) official man page (https://www.tcpdump.org/manpages/pcap-filter.7.html)
  - the-tcpdump-group/tcpdump status-exit-codes.h (tcpdump-4.99.4, https://github.com/the-tcpdump-group/tcpdump/blob/tcpdump-4.99.4/status-exit-codes.h)
  - Linux kernel v6.8 net/core/dev.c · net/ipv4/ip_input.c · net/ipv4/ip_output.c (https://github.com/torvalds/linux/blob/v6.8/net/core/dev.c)
  - macOS 26.6.2 /usr/sbin/tcpdump (4.99.1 -- Apple version 158, libpcap 1.10.1, man tcpdump·pcap-filter·pcap 파일 실측)
  - Ubuntu 24.04 LTS /usr/bin/tcpdump (4.99.4, libpcap 1.10.4 with TPACKET_V3, man tcpdump·pcap-filter·packet(7) 읽기 전용 조회)
  - Debian 12.15 container /usr/bin/tcpdump (4.99.3, libpcap 1.10.3 with TPACKET_V3, OpenSSL 3.0.22, man tcpdump·pcap-filter 및 lo pcap 실측)
allow:
  - 192.0.2.10 · 198.51.100.10 · 203.0.113.2 · 203.0.113.3  # RFC 5737 문서용 대역 예시 주소 (pcap 출력 주소 치환 포함)
related:
  - ../README.md
  - ./nc.md
  - ./ss.md
  - ./traceroute.md
  - ../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md
  - ../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md
  - ../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md
updated: 2026-12-30
---

# tcpdump 참조 시트

---

> CLI 환경에서 네트워크 인터페이스를 오가는 패킷을 실시간 캡처하거나 pcap 파일로 저장·필터링하는 `tcpdump` 의 핵심 옵션, Linux·macOS 차이, 판독법을 모았습니다.

## 개요

> `tcpdump` 는 커널에서 패킷을 읽어 오는 표준 캡처 라이브러리 `libpcap` 과 BPF(Berkeley Packet Filter)로 조건에 맞는 패킷만 골라 출력·저장하는 도구입니다.

GUI 도구인 Wireshark 를 띄울 수 없는 폐쇄망 리눅스 서버에서 패킷 송수신 여부를 확정할 때 씁니다. 라이브 인터페이스 캡처에는 `root` 또는 Linux `CAP_NET_RAW` 권한이 필요합니다. 이미 저장된 `.pcap` 파일을 `-r` 로 읽을 때는 일반 권한으로 실행됩니다.[^priv]

인터페이스 조회, 파일 읽기, BPF 필터, 종료 코드는 macOS 26.6.2에서 실측했습니다. 바이너리는 `/usr/sbin/tcpdump` `4.99.1`(`libpcap 1.10.1`)입니다. Linux 옵션과 커널 훅 동작은 Ubuntu 24.04 LTS 매뉴얼(`4.99.4`)과 커널 `v6.8` 소스로 대조했습니다.[^env]

출력 상세 옵션과 ICMP·복합 BPF 필터 예제는 Debian 12.15 컨테이너에서 실측했습니다. 바이너리는 `/usr/bin/tcpdump` `4.99.3`(`libpcap 1.10.3`)입니다.[^env-deb12]



## 핵심 문법

> 인터페이스(`-i`), 숫자 출력(`-nn`), 버퍼·순환 저장(`-B`·`-C`·`-W`·`-w`) 옵션을 앞에 두고 BPF 캡처 필터 식을 작은따옴표로 감싸 맨 뒤에 적습니다.

```bash
# 호출 형태 (tcpdump 4.99.x -h Usage 요약)
tcpdump [-AbdDefhHIJKlLnNOpqStuUvxX#] [-B size] [-c count] [-C file_size] [-i interface] [-r file] [-s snaplen] [-w file] [-W filecount] [expression]

# 캡처 가능한 네트워크 장치 나열 (인터페이스 목록 확인)
tcpdump -D

# 수신 서버와 포트 기준 실시간 캡처 — Linux (특정 호스트·포트 실시간 캡처)
sudo tcpdump -nn -i any 'host 198.51.100.10 and port 443'

# 100MB 단위 5개 파일 순환 저장 뒤 읽기 (pcap 저장과 오프라인 분석)
sudo tcpdump -nn \
  -i any \
  -C 100 \
  -W 5 \
  -w capture.pcap \
  'host 198.51.100.10 and port 443'
tcpdump -nn -r capture.pcap0

# TCP SYN·RST 플래그 패킷만 추려 보기 (SYN·RST 플래그만 골라 보기)
tcpdump -nn \
  -c 3 \
  -r capture.pcap0 \
  'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
```

원격 SSH 세션에서는 자기 출력 폭주를 막기 위해 `not port 22` 를 넣습니다. 장시간 저장할 때는 디스크가 차지 않도록 `-C`·`-W` 순환 상한을 겁니다.

`-s snaplen` 은 패킷당 저장할 최대 바이트 수입니다. 기본값은 Linux 4.99.x 에서 `262144`바이트, macOS Apple 빌드에서 `524288`바이트입니다. macOS 는 개별 장치에 `tcpdump -D` 이름을 씁니다. 전체 캡처에는 `-i pktap,all`·`-i all`·`-i any` 를 씁니다.

### 자주 쓰는 TCP 플래그 표기

> 출력의 `Flags [...]` 칸에 찍히는 짧은 기호가 연결 성공, 거절, 종료를 바로 갈라 줍니다.

```bash
# [S]   SYN — 연결 시작 요청 (발신만 반복되고 응답 없으면 중간 방화벽 DROP 의심)
# [S.]  SYN-ACK — 상대 서버가 포트를 열고 연결 수락 (점 . 은 ACK 비트를 뜻함)
# [.]   ACK — 수신 확인 (3-way handshake 완료 또는 데이터 확인)
# [R]   RST — 상대 커널 또는 중간 장비가 연결을 즉시 거절·초기화
# [R.]  RST-ACK — 닫힌 포트 커널 응답 또는 방화벽 tcp-reset REJECT 응답
# [F.]  FIN-ACK — 정상 연결 종료 요청
# [P.]  PSH-ACK — 애플리케이션 페이로드 즉시 전달
```

닫힌 포트의 서버 커널뿐 아니라 중간 방화벽의 `tcp-reset` `REJECT` 도 `[R]`·`[R.]` 을 돌려줄 수 있습니다. 실제 발신 주체는 [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) 의 TTL 대조로 가릅니다.

### BPF 필터 조합

> 대역, 포트 범위, 방향, 프로토콜, 길이, 논리 연산자를 조합해 캡처할 패킷을 좁힙니다.

```bash
# 주소·대역·포트 (pcap-filter(7) 기준)
# host <IP|호스트>          출발지 또는 목적지가 일치하는 패킷
# net <CIDR>                 지정 네트워크 대역 패킷 (예: net 198.51.100.0/24)
# port <번호|이름>           출발지 또는 목적지 포트 일치
# portrange <시작-끝>        양 끝 포트를 포함한 범위 일치

# 방향·프로토콜·패킷 길이
# src <대상> / dst <대상>    host·net·port·portrange 앞에 붙이는 방향 한정자
# tcp / udp                  proto \tcp, proto \udp 축약 (IPv4·IPv6 모두 일치)
# icmp / icmp6               각각 ip proto 1(IPv4), ip6 proto 58(IPv6) 축약
# less <바이트>              패킷 길이가 지정 값 이하 (len <= length)
# greater <바이트>           패킷 길이가 지정 값 이상 (len >= length)

# 논리 연산자 (우선순위: not > and·or, 같은 순위는 왼쪽부터 결합)
# and  (&&)                  두 조건 모두 만족 (명시 필수, 나란히 적는 축약 불가)
# or   (||)                  둘 중 하나 이상 만족
# not  (!)                   조건 부정
```

기호 연산자(`&&`·`||`·`!`)와 괄호는 셸이 먼저 해석하므로 반드시 작은따옴표 `'...'` 로 감쌉니다. `less`·`greater` 는 경계값을 포함하고 `portrange` 도 양 끝을 포함합니다.[^bpf-ops]



## 종료 코드

> 정상 종료 시 `0` 을 돌려주고, 인터페이스 오류·권한 부족·BPF 문법 오류면 `1` 을 냅니다.[^exit-code]

```bash
# 0      정상 종료 (-c 개수 도달, EOF, 또는 SIGINT 중단)
# 1      없는 인터페이스, 캡처 권한 부족, 잘못된 BPF 필터 문법
# 11~15  libnetdissect 내부 오류 (11 미지원 프린터 · 12 메모리 · 13 열기 · 14 쓰기 · 15 ESP 키)

# 없는 인터페이스를 지정하면 1 을 돌려준다 (macOS 실측)
tcpdump -i nonexistent0 2>&1; echo $?
```

```bash
# 결과
tcpdump: nonexistent0: No such device exists
(No such device exists)
1
```



## 유스케이스

> 인터페이스 조회, 양단 실시간 캡처, 순환 pcap 저장, TCP 플래그·출력 상세·ICMP·복합 필터 실측 순으로 현장 패턴을 모았습니다.

### 인터페이스 목록 확인

> 서버에 NIC(네트워크 인터페이스 카드)가 여럿이거나 CNI(컨테이너 네트워크 인터페이스)가 많을 때 먼저 캡처 대상 이름을 확인합니다.

```bash
# 사용 가능한 네트워크 인터페이스 나열 (macOS 실측)
#   -D   시스템이 캡처할 수 있는 인터페이스 번호와 이름 출력
tcpdump -D | head -n 5
```

```bash
# 결과
1.ap1 [Up, Running, Wireless, Not associated]
2.en0 [Up, Running, Wireless, Associated]
3.utun0 [Up, Running]
4.utun1 [Up, Running]
5.awdl0 [Up, Running, Wireless, Associated]
```

Linux 서버에서 패킷이 나가는 인터페이스가 불확실하면 `-i any` 로 모든 인터페이스를 함께 잡습니다.[^any] 다만 `-i any` 는 무차별 모드(promiscuous mode)를 켜지 않습니다. 다른 MAC 목적지의 미러 포트 트래픽을 잡을 때는 `-i eth0` 처럼 개별 NIC 를 지정합니다.

macOS 기본 `/usr/sbin/tcpdump` 에서는 개별 장치로 `tcpdump -D` 이름(`en0`·`lo0`)을 씁니다. 모든 인터페이스를 함께 잡으려면 `-i pktap,all`·`-i all`(또는 `-i any`)을 지정합니다.[^any]

### 특정 호스트·포트 실시간 캡처

> 방화벽 ACL(접근 제어 목록) 차단이 의심될 때는 발신 서버와 수신 서버 양쪽에서 같은 호스트·포트 필터로 동시에 캡처합니다.

```bash
# 수신 서버(198.51.100.10) 443번 포트 기준 양단 SYN 송수신 확인 (미실행, Linux 매뉴얼 기준)
#   -nn   IP 주소와 포트 번호를 호스트명·서비스명으로 바꾸지 않고 숫자로 출력
#   -i    캡처할 인터페이스 이름 (macOS 개별 장치는 en0·lo0, 전체는 pktap,all·any)
#   -c    지정한 패킷 수를 잡으면 자동 종료
sudo tcpdump -nn \
  -i any \
  -c 20 \
  'host 198.51.100.10 and port 443'

# 클라이언트가 여럿일 때 발신(192.0.2.10)·수신(198.51.100.10) 쌍으로 좁히기 (미실행, Linux 매뉴얼 기준)
sudo tcpdump -nn \
  -i any \
  -c 20 \
  'host 192.0.2.10 and host 198.51.100.10 and port 443'
```

위 필터에서 `198.51.100.10` 은 수신 서버 IP, `192.0.2.10` 은 발신 클라이언트 IP 입니다. 발신 측에 `[S]` 가 찍히는데 수신 측에서 `[S]` 가 전혀 안 보이면 중간 ACL 이나 라우팅 차단을 의심합니다.

단, 이 판정은 수신 측 종료 요약의 `packets dropped by kernel` 이 `0` 일 때 성립합니다. NIC 링 버퍼 드롭(`ip -s link`)이나 XDP(드라이버 단계 패킷 필터) 차단이 없는지도 함께 확인합니다.

반대로 수신 측에 `[S]` 가 찍혔는데 응답이 안 나가면 외부 ACL 은 통과한 상태입니다. 호스트 방화벽보다 먼저 수신 패킷이 잡히는 이유는 [방화벽보다 먼저 잡히는 수신 패킷](#방화벽보다-먼저-잡히는-수신-패킷)에서 봅니다.

### pcap 저장과 오프라인 분석

> 운영 서버에서는 `-w` 로 원본 패킷을 순환 저장한 뒤 로컬에서 `-r` 이나 Wireshark 로 열어 분석합니다.

```bash
# 100MB(10진 1,000,000B×100) 단위 파일 5개로 순환 저장 (미실행, Linux 매뉴얼 기준)
#   -C   파일 크기 상한(1,000,000바이트 단위) 초과 시 새 파일로 전환
#   -W   순환 유지할 최대 파일 개수 (capture.pcap0~capture.pcap4 덮어쓰기)
#   -w   터미널 출력 대신 원본 패킷을 pcap 파일로 기록
sudo tcpdump -nn \
  -i any \
  -C 100 \
  -W 5 \
  -w capture.pcap \
  'host 198.51.100.10 and port 443'
```

`-c` 없이 시작한 순환 캡처는 `Ctrl+C` 로 멈춥니다. `-C 100 -W 5` 는 `capture.pcap0`~`capture.pcap4` 다섯 파일만 덮어써 디스크 포화를 막습니다. 기본 `snaplen` 이 Linux `262144`바이트·macOS `524288`바이트라 `-s` 없이도 일반 프레임이 잘리지 않습니다. `-s 0` 은 기본값이 작던 구버전과 호환하기 위한 표기입니다.[^snap]

```bash
# 저장된 첫 순환 파일(capture.pcap0)에서 처음 4개 패킷 읽기 (일반 권한 실행, macOS 실측 형식)
#   -r   라이브 인터페이스 대신 저장된 pcap 파일에서 읽기
tcpdump -nn -c 4 -r capture.pcap0
```

아래는 macOS 26.6.2에서 실습 캡처(`a1-handshake.pcap`)를 `-r` 로 읽은 실측 출력입니다. 파일명(`capture.pcap0`)과 IP 주소(`203.0.113.0/24`)만 예시 형식으로 치환했습니다.

```bash
# 결과
reading from file capture.pcap0, link-type EN10MB (Ethernet)
00:24:17.510945 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.511700 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.512394 IP 203.0.113.2.4433 > 203.0.113.3.52066: Flags [S.], seq 3749399912, ack 3990368840, win 65160, options [mss 1460,sackOK,TS val 447681464 ecr 2903332709,nop,wscale 10], length 0
00:24:17.512399 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [.], ack 1, win 63, options [nop,nop,TS val 2903332710 ecr 447681464], length 0
```

각 줄은 `시각 · 프로토콜 · 출발지 > 목적지: Flags [기호], seq·ack, win, options, length` 순입니다. 여기서 `win` 은 수신 창 크기, `length` 는 페이로드 바이트 수입니다.

처음 두 줄의 `[S]` 는 `0.755ms` 간격에 `seq` 가 같습니다(`-v` 로 확인한 IP ID `5115` 도 동일). TCP 재전송이 아니라 가상 네트워크 브리지에서 동일 프레임이 중복 캡처된 사례입니다.

네 번째 줄의 `ack 1` 은 `tcpdump` 가 첫 `SYN`·`SYN-ACK` 를 본 뒤부터 상대 시퀀스 번호로 전환해 표시한 값입니다. 절대 시퀀스 번호를 그대로 보려면 `-S` 옵션을 붙입니다.[^relseq]

### SYN·RST 플래그만 골라 보기

> 트래픽이 많은 서버에서는 BPF 비트 마스크로 TCP 헤더의 `SYN` 과 `RST` 비트가 켜진 패킷만 추려냅니다.

`tcp[tcpflags]` 는 TCP 헤더 13번 바이트의 플래그 필드를 가리킵니다. 비트 AND(`&`) 연산으로 원하는 비트 조합만 걸러 냅니다.[^bpf]

```bash
# 앞 절의 capture.pcap0 에서 TCP SYN 또는 RST 비트가 켜진 패킷만 출력 (macOS 실측 형식)
tcpdump -nn \
  -c 3 \
  -r capture.pcap0 \
  'tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'

# 정상 종료(FIN)까지 함께 보려면 tcp-fin 을 추가 (macOS 실측 검증)
tcpdump -nn \
  -c 5 \
  -r capture.pcap0 \
  'tcp[tcpflags] & (tcp-syn|tcp-rst|tcp-fin) != 0'
```

아래는 앞 절과 같은 랩 캡처 파일에 첫 번째 `SYN|RST` 필터를 적용한 실측 출력입니다. 네 번째 `[.]`(ACK) 패킷이 걸러졌고 파일명(`capture.pcap0`)과 주소(`203.0.113.0/24`)는 예시 형식으로 치환했습니다.

```bash
# 결과
reading from file capture.pcap0, link-type EN10MB (Ethernet)
00:24:17.510945 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.511700 IP 203.0.113.3.52066 > 203.0.113.2.4433: Flags [S], seq 3990368839, win 64240, options [mss 1460,sackOK,TS val 2903332709 ecr 0,nop,wscale 10], length 0
00:24:17.512394 IP 203.0.113.2.4433 > 203.0.113.3.52066: Flags [S.], seq 3749399912, ack 3990368840, win 65160, options [mss 1460,sackOK,TS val 447681464 ecr 2903332709,nop,wscale 10], length 0
```

비트 AND(`&`) 식은 `SYN` 과 `RST` 중 하나라도 켜져 있으면 참입니다. 그래서 `SYN` 과 `ACK` 가 함께 켜진 `[S.]` 도 포함됩니다. 순수 `SYN` 만 고르려면 `'tcp[tcpflags] == tcp-syn'` 을 씁니다.

괄호와 `&`·`|` 기호는 셸 해석을 막기 위해 작은따옴표로 감쌉니다. `tcp[...]` 바이트 색인은 IPv4 전용입니다. IPv6 TCP 플래그는 오프라인 `tshark` 로 거르거나 확장 헤더가 없을 때 다음 식을 씁니다. `'ip6 and ip6[6] == 6 and (ip6[53] & 0x06 != 0)'` 이 `SYN`·`RST` 를 잡습니다.[^bpf]

### 출력 형식과 상세 옵션 비교

> 같은 `demo.pcap` 파일에 `-A`·`-e`·`-v`·`-vv`·`-tttt`·`-q` 를 적용해 출력 차이를 비교합니다.

Debian 12.15 에서 `tcpdump`·`iputils-ping`·`iproute2`·`netcat-openbsd` 로 준비합니다. HTTP `8080/tcp`·UDP `1500/udp` 수신기와 `ping -c 2` 까지 `lo` 의 15패킷을 `demo.pcap` 에 담습니다.

```bash
# 사전 패키지 (Debian 12): apt-get install -y --no-install-recommends tcpdump iputils-ping iproute2 netcat-openbsd
# 캡처 권한(root 또는 CAP_NET_RAW) 필요, 기존 demo.pcap 초기화
rm -f demo.pcap

# lo 캡처 시작 (-U·--immediate-mode 로 버퍼 지연 없이 즉시 기록)
#   -U                 패킷마다 즉시 출력 파일에 기록
#   --immediate-mode   커널 버퍼 대기 없이 패킷을 바로 전달
tcpdump -nn \
  -U \
  --immediate-mode \
  -i lo \
  -w demo.pcap \
  '(host 127.0.0.1 and host 127.0.0.2) and (tcp port 8080 or udp port 1500 or icmp)' \
  >/dev/null 2>&1 &
CAP_PID=$!

# UDP 수신기 실행 (없으면 ICMP port unreachable 이 icmp 결과에 섞임)
#   nc -l   지정 주소·포트에서 수신 대기
#   nc -u   UDP 모드 사용
nc -u -l 127.0.0.2 1500 >/dev/null &
UDP_PID=$!
sleep 0.3

# HTTP 1회 응답 리스너 실행 (요청이 먼저 찍히도록 지연, 변수로 묶어 단일 write 전송)
#   nc -N   입력 EOF 뒤 소켓 종료 (HTTP 1회 응답 뒤 연결 정리)
HTTP_RESP=$(printf 'HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok')
(sleep 0.3; printf '%s' "$HTTP_RESP") | nc -l -N 127.0.0.2 8080 >/dev/null &
HTTP_PID=$!
sleep 0.05

# HTTP 요청(46바이트), UDP 10바이트 전송, ICMP ping 2회
#   nc -s   출발지 IP 를 127.0.0.1 로 고정
#   nc -w   유휴·연결 대기 상한(초)
#   ping -I 출발지 주소 지정
#   ping -c 보낼 에코 요청 수
HTTP_REQ=$(printf 'GET /health HTTP/1.1\r\nHost: 127.0.0.2:8080\r\n\r')
printf '%s\n' "$HTTP_REQ" | nc -s 127.0.0.1 -w 1 127.0.0.2 8080 >/dev/null
printf '0123456789' \
  | nc -u -s 127.0.0.1 -w 1 127.0.0.2 1500
ping -I 127.0.0.1 -c 2 127.0.0.2 >/dev/null

# 버퍼 반영 뒤 캡처와 리스너 종료 (비대화형 셸에서도 동작하는 SIGTERM)
sleep 0.3
kill "$CAP_PID" "$HTTP_PID" "$UDP_PID" 2>/dev/null || true
wait "$CAP_PID" "$HTTP_PID" "$UDP_PID" 2>/dev/null || true

# 생성된 demo.pcap 패킷 수 확인
tcpdump -nn -r demo.pcap | wc -l
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
15
```

```bash
# HTTP 평문 요청 패킷을 ASCII 로 출력 (Debian 12.15 실측)
#   -A   링크 계층 헤더를 제외한 패킷 내용을 ASCII 로 출력
tcpdump -nn \
  -A \
  -c 1 \
  -r demo.pcap \
  'tcp port 8080 and greater 100'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675761 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [P.], seq 3504712810:3504712856, ack 2894397272, win 256, options [nop,nop,TS val 1988383990 ecr 3682448030], length 46: HTTP: GET /health HTTP/1.1
E..b.
@.@. ..........W.....j...X.....W.....
v.T..}..GET /health HTTP/1.1
Host: 127.0.0.2:8080


```

평문 HTTP 본문은 `-A` 로 바로 보입니다. 아래는 같은 파일에서 링크 헤더(`-e`)와 상세도(`-v`·`-vv`)를 비교한 결과입니다.

```bash
# 이더넷 헤더와 프레임 길이 포함 출력 (Debian 12.15 실측)
#   -e   각 줄에 MAC 주소와 ethertype 등 링크 계층 헤더 출력
tcpdump -nn \
  -e \
  -c 2 \
  -r demo.pcap \
  'icmp'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:21.938572 00:00:00:00:00:00 > 00:00:00:00:00:00, ethertype IPv4 (0x0800), length 98: 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 1, length 64
18:13:21.938615 00:00:00:00:00:00 > 00:00:00:00:00:00, ethertype IPv4 (0x0800), length 98: 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 1, length 64
```

`lo` 는 실제 MAC 주소가 없어 `00:00:00:00:00:00` 으로 찍힙니다. 일반 NIC(`eth0` 등)에서는 송수신 MAC 주소가 보입니다.

```bash
# IP 헤더 상세 출력과 추가 프로토콜·체크섬 검사 비교 (Debian 12.15 실측)
#   -v    TTL·IP ID·플래그·총 길이 등 상세 정보와 IP·ICMP 체크섬 검증 추가
#   -vv   NFS·SMB 등 추가 필드 해석 및 UDP 체크섬 검증까지 확장
tcpdump -nn -v -r demo.pcap 'udp'
tcpdump -nn -vv -r demo.pcap 'udp'
```

```bash
# 결과 (실측 · Debian 12.15, -v)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP (tos 0x0, ttl 64, id 20589, offset 0, flags [DF], proto UDP (17), length 38)
    127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
```

```bash
# 결과 (실측 · Debian 12.15, -vv)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP (tos 0x0, ttl 64, id 20589, offset 0, flags [DF], proto UDP (17), length 38)
    127.0.0.1.55798 > 127.0.0.2.1500: [bad udp cksum 0xfe26 -> 0x1cea!] UDP, length 10
```

`-vv` 에서만 `[bad udp cksum ...]` 검증이 붙습니다. `lo` 에서는 커널이 체크섬 계산을 생략하므로 실제 손상이 아닌 경고가 찍힐 수 있습니다.[^chk-lo]

```bash
# 날짜를 포함한 시각 출력 (Debian 12.15 실측)
#   -tttt   시·분·초·마이크로초 앞에 날짜(YYYY-MM-DD) 추가
tcpdump -nn \
  -tttt \
  -c 2 \
  -r demo.pcap \
  'icmp'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
2026-12-29 18:13:21.938572 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 1, length 64
2026-12-29 18:13:21.938615 IP 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 1, length 64
```

`-t` 는 시각을 숨기고 `-tt` 는 epoch 초를 찍습니다. `-ttt` 는 직전 패킷과의 간격, `-ttttt` 는 첫 패킷과의 간격을 찍습니다.[^opt-t]

```bash
# 기본 출력과 간략 출력(-q) 비교 (Debian 12.15 실측)
#   -q   TCP 플래그·옵션·시퀀스 같은 상세 필드를 빼고 짧게 출력
tcpdump -nn -c 2 -r demo.pcap 'tcp port 8080'
tcpdump -nn -q -c 2 -r demo.pcap 'tcp port 8080'
```

```bash
# 결과 (실측 · Debian 12.15, 기본)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675606 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [S], seq 3504712809, win 65495, options [mss 65495,sackOK,TS val 1988383990 ecr 0,nop,wscale 8], length 0
18:13:20.675643 IP 127.0.0.2.8080 > 127.0.0.1.40535: Flags [S.], seq 2894397271, ack 3504712810, win 65483, options [mss 65495,sackOK,TS val 3682448030 ecr 1988383990,nop,wscale 8], length 0
```

```bash
# 결과 (실측 · Debian 12.15, -q)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675606 IP 127.0.0.1.40535 > 127.0.0.2.8080: tcp 0
18:13:20.675643 IP 127.0.0.2.8080 > 127.0.0.1.40535: tcp 0
```

`-q` 는 한 줄이 짧아져 흐름 개수만 훑을 때 유리합니다. Debian 12.15 의 `tcpdump(1)` 은 `-n` 설명에 주소와 포트 이름 변환 생략을 함께 적지만 관례상 `-nn` 을 씁니다.[^opt-n]

### ICMP 캡처와 복합 필터 실측

> 앞 절의 `demo.pcap` 에서 `icmp`, `portrange`, 방향·대역·부정, 길이 경계 필터를 실측합니다.

```bash
# IPv4 ICMP 패킷만 출력 (ping -I 127.0.0.1 -c 2 127.0.0.2)
tcpdump -nn -r demo.pcap 'icmp'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:21.938572 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 1, length 64
18:13:21.938615 IP 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 1, length 64
18:13:22.981610 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 2, length 64
18:13:22.981620 IP 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 2, length 64
```

`icmp` 는 IPv4(`ip proto 1`)만 잡습니다. IPv6 `ping` 은 `icmp6` 로 거릅니다.[^bpf-ops]

```bash
# 포트 범위 1000-2000 일치 패킷만 출력
tcpdump -nn -r demo.pcap 'portrange 1000-2000'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
```

아래는 출발지·목적지·포트 결합(`and`)과 대역·부정 결합(`not`) 결과입니다.

```bash
# 출발지·목적지·TCP 포트를 결합해 클라이언트 발신 3패킷만 출력
tcpdump -nn \
  -c 3 \
  -r demo.pcap \
  'src 127.0.0.1 and dst 127.0.0.2 and tcp port 8080'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675606 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [S], seq 3504712809, win 65495, options [mss 65495,sackOK,TS val 1988383990 ecr 0,nop,wscale 8], length 0
18:13:20.675654 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [.], ack 2894397272, win 256, options [nop,nop,TS val 1988383990 ecr 3682448030], length 0
18:13:20.675761 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [P.], seq 0:46, ack 1, win 256, options [nop,nop,TS val 1988383990 ecr 3682448030], length 46: HTTP: GET /health HTTP/1.1
```

```bash
# 127.0.0.0/8 대역에서 8080번 포트를 제외한 패킷만 출력
tcpdump -nn -r demo.pcap 'net 127.0.0.0/8 and not port 8080'
```

```bash
# 결과 (실측 · Debian 12.15)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
18:13:21.938572 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 1, length 64
18:13:21.938615 IP 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 1, length 64
18:13:22.981610 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 2, length 64
18:13:22.981620 IP 127.0.0.2 > 127.0.0.1: ICMP echo reply, id 13094, seq 2, length 64
```

`less` 와 `greater` 가 경계값을 포함한다는 사실은 52바이트 UDP 프레임으로 확인됩니다.

```bash
# 52바이트 UDP 프레임 기준 less(<=) 경계 실측
tcpdump -nn -e -r demo.pcap 'udp and less 52'
echo '--- less 51 ---'
tcpdump -nn -e -r demo.pcap 'udp and less 51'

# 52바이트 UDP 프레임 기준 greater(>=) 경계 실측
tcpdump -nn -e -r demo.pcap 'udp and greater 52'
echo '--- greater 53 ---'
tcpdump -nn -e -r demo.pcap 'udp and greater 53'
```

```bash
# 결과 (실측 · Debian 12.15, less 52 / less 51)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 00:00:00:00:00:00 > 00:00:00:00:00:00, ethertype IPv4 (0x0800), length 52: 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
--- less 51 ---
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
```

```bash
# 결과 (실측 · Debian 12.15, greater 52 / greater 53)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 00:00:00:00:00:00 > 00:00:00:00:00:00, ethertype IPv4 (0x0800), length 52: 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
--- greater 53 ---
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
```

`less 52` 와 `greater 52` 는 모두 일치했고 `less 51` 과 `greater 53` 은 0패킷이었습니다. 미만이 아니라 이하(`<=`), 초과가 아니라 이상(`>=`)입니다.[^bpf-ops]



## 주의사항과 동작 원리

> 원격 SSH 자기 캡처 루프, Linux `AF_PACKET` 방화벽 훅 비대칭, 커널 버퍼 드롭, BPF 따옴표 누락·인터페이스 `@ifN` 함정을 정리했습니다.

### 필터 없는 SSH 캡처의 무한 루프

> 원격 SSH 세션에서 필터 없이 `tcpdump` 를 돌리면 자신의 터미널 출력이 다시 캡처돼 화면이 폭주합니다.

```bash
# 기본 SSH 포트(22)를 제외하고 캡처 (미실행, 원격 서버용)
sudo tcpdump -nn -i any 'not port 22'

# 비표준 SSH 포트(예: 2222) 제외와 대상 필터를 괄호로 결합 (미실행, 원격 서버용)
sudo tcpdump -nn -i any 'not port 2222 and (host 198.51.100.10 and port 443)'
```

원격 서버에서는 SSH 포트를 제외하거나 대상 호스트·포트를 명시합니다. `not` 은 `and`·`or` 보다 결합 우선순위가 높으므로 다른 필터와 합칠 때는 대상 조건을 괄호로 묶습니다.[^bpf]

### 방화벽보다 먼저 잡히는 수신 패킷

> Linux 에서 `tcpdump` 는 L2 패킷 소켓 `AF_PACKET` 탭으로 동작해 수신은 방화벽보다 먼저, 송신은 방화벽 통과 뒤에 잡힙니다.

Linux 커널은 수신과 송신에서 `ptype_all` 탭과 Netfilter 방화벽을 지나는 순서가 반대입니다.[^hook]
![수신·송신 경로에서 tcpdump 캡처 시점 비대칭](_assets/tcpdump.af-packet-flow.svg)

도식은 외부 `SYN` 패킷이 NIC 에 도착하는 수신 흐름(`R1~R5`)과 로컬 소켓이 응답을 내보내는 송신 흐름(`T1~T6`)을 위아래로 대조합니다.

1. 수신 경로 (`R1~R5`): `eth0` 드라이버가 `netif_receive_skb` 로 패킷을 넘깁니다(`R1`·`R2`). `ptype_all` 탭이 `R3` 에서 사본을 먼저 `tcpdump` 에 넘깁니다. 이후 패킷은 `PREROUTING`(`R4`)을 거쳐 `INPUT`(`R5`)에서 `DROP` 됩니다.
2. 송신 경로 (`T1~T6`): 로컬 소켓 응답은 `T1` 의 Netfilter `OUTPUT` 체인에서 먼저 검사됩니다. 통과한 패킷만 `POSTROUTING`(`T2`)과 `dev_queue_xmit`(`T3`)을 지납니다. 이어 `dev_queue_xmit_nit` 탭(`T4`)에서 `T5` 로 캡처된 뒤 `eth0`(`T6`)에 나갑니다.

수신 서버의 `tcpdump` 에 `[S]` 가 보이는데 응답이 안 나가면 외부 네트워크 ACL 은 통과한 상태입니다. 이때는 호스트 방화벽(`INPUT`), 역경로 필터(`rp_filter`), `accept` 큐를 점검합니다. `rp_filter` 는 응답 경로와 수신 NIC 의 일치를 검사하고 `accept` 큐는 3-way 완료 연결을 담습니다.

호스트 방화벽이 패킷을 통과시킨 상태에서 애플리케이션만 미기동이라면 무응답이 아니라 `[R.]` 가 나갑니다. 양단 캡처 조합 판정과 후속 점검 명령은 [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md#2단계-양단-tcpdump-대조)에 정리돼 있습니다.

### 종료 요약의 커널 드롭 수치

> 캡처를 마칠 때 출력되는 `packets dropped by kernel` 이 `0` 보다 크면 버퍼가 밀려 일부 패킷을 놓쳤다는 뜻입니다.

```bash
# 커널 캡처 버퍼를 8192KiB(8MiB)로 키우고 파일로 직접 저장 (미실행, Linux 매뉴얼 기준)
#   -B   OS 커널 캡처 버퍼 크기 (KiB 단위, 8192 = 8MiB)
sudo tcpdump -nn \
  -i any \
  -B 8192 \
  -w capture.pcap \
  'host 198.51.100.10 and port 443'
```

```bash
# 결과 (Ctrl+C 중단 시 종료 요약 3줄 형식, tcpdump(1) 매뉴얼 기준)
120 packets captured
120 packets received by filter
0 packets dropped by kernel
```

`packets dropped by kernel` 이 늘어나면 BPF 필터로 대상을 더 좁힙니다. 여기에 `-B` 버퍼 확장과 `-w` 파일 저장을 함께 써서 출력 병목을 줄입니다.[^drop]

### BPF 연산자 따옴표 누락 함정

> `&&`·`||`·`!`·괄호를 따옴표 없이 적으면 셸이 먼저 해석해 명령이 실패하거나 잘못된 필터가 조용히 돕니다.

```bash
# ✗ && 는 셸 명령 연결자로 분리돼 뒤의 tcp 를 명령으로 실행함 (exit 127)
bash -c 'tcpdump -nn -c 1 -r demo.pcap src 127.0.0.1 && tcp port 8080'; echo "rc=$?"

# ✗ || 는 앞 tcpdump 가 0 으로 끝나면 뒤 조건(udp)을 버림 (exit 0)
bash -c 'tcpdump -nn -c 1 -r demo.pcap tcp || udp'; echo "rc=$?"

# ✗ 대화형 Bash 의 ! 는 큰따옴표 안에서도 히스토리 확장으로 실패함 (비대화형은 -o histexpand 로 재현)
printf 'set -o history -o histexpand\ntcpdump -nn -c 1 -r demo.pcap !port 8080\n' | bash -s; echo "rc=$?"
printf 'set -o history -o histexpand\ntcpdump -nn -c 1 -r demo.pcap "!port 8080"\n' | bash -s; echo "rc=$?"

# ✗ 괄호도 따옴표 없으면 셸 문법 오류로 종료 코드 2
bash -c 'tcpdump -nn -c 2 -r demo.pcap icmp or (udp and portrange 1000-2000)'; echo "rc=$?"

# ✓ 필터 전체를 작은따옴표로 감싸 libpcap 에 그대로 전달
tcpdump -nn -c 1 -r demo.pcap '!port 8080'
tcpdump -nn -c 2 -r demo.pcap 'icmp or (udp and portrange 1000-2000)'
```

```bash
# 결과 (실측 · Debian 12.15, 따옴표 누락 오류)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675606 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [S], seq 3504712809, win 65495, options [mss 65495,sackOK,TS val 1988383990 ecr 0,nop,wscale 8], length 0
bash: line 1: tcp: command not found
rc=127
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.675606 IP 127.0.0.1.40535 > 127.0.0.2.8080: Flags [S], seq 3504712809, win 65495, options [mss 65495,sackOK,TS val 1988383990 ecr 0,nop,wscale 8], length 0
rc=0
bash: line 2: !port: event not found
rc=0
bash: line 2: !port: event not found
rc=0
bash: -c: line 1: syntax error near unexpected token `('
bash: -c: line 1: `tcpdump -nn -c 2 -r demo.pcap icmp or (udp and portrange 1000-2000)'
rc=2
```

```bash
# 결과 (실측 · Debian 12.15, 작은따옴표 사용 시 정상 출력)
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
reading from file demo.pcap, link-type EN10MB (Ethernet), snapshot length 262144
18:13:20.928725 IP 127.0.0.1.55798 > 127.0.0.2.1500: UDP, length 10
18:13:21.938572 IP 127.0.0.1 > 127.0.0.2: ICMP echo request, id 13094, seq 1, length 64
```

`||` 사례는 오류가 나지 않고 `tcp` 필터만 조용히 적용됩니다. 단어 연산자(`and`·`or`·`not`)와 작은따옴표 `'...'` 를 함께 쓰는 습관이 안전합니다.

### 인터페이스 이름 뒤 `@ifN` 함정

> `ip link show` 결과를 파이프로 잘라 쓰면 컨테이너·브리지 인터페이스의 `@ifN` 접미사가 남아 `tcpdump -i` 가 실패합니다.

```bash
# ✗ 컨테이너 veth 환경에서는 eth0@if614 처럼 피어 번호가 남고 state UNKNOWN(lo)도 누락됨
IFNAME=$(ip link show | grep 'state UP' | awk '{print $2}' | sed 's/://')
echo "IFNAME=$IFNAME"
tcpdump -i "$IFNAME" -c 1; echo "rc=$?"

# ✓ 캡처 가능한 실제 장치 이름만 나열하는 tcpdump -D
tcpdump -D

# ✓ ip -br link 결과를 쓸 때는 @ 뒤 접미사를 제거
ip -br link
ip -br link | awk '{sub(/@.*/,"",$1); print $1, $2}'
```

```bash
# 결과 (실측 · Debian 12.15, @if614 전달 시 실패)
IFNAME=eth0@if614
tcpdump: eth0@if614: No such device exists
(No such device exists)
rc=1
```

```bash
# 결과 (실측 · Debian 12.15, tcpdump -D)
1.eth0 [Up, Running, Connected]
2.any (Pseudo-device that captures on all interfaces) [Up, Running]
3.lo [Up, Running, Loopback]
4.bluetooth-monitor (Bluetooth Linux Monitor) [Wireless]
5.nflog (Linux netfilter log (NFLOG) interface) [none]
6.nfqueue (Linux netfilter queue (NFQUEUE) interface) [none]
7.dbus-system (D-Bus system bus) [none]
8.dbus-session (D-Bus session bus) [none]
```

```bash
# 결과 (실측 · Debian 12.15, ip -br link 원본과 @ 제거 결과)
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
eth0@if614       UP             52:ae:e8:8c:db:ec <BROADCAST,MULTICAST,UP,LOWER_UP>
lo UNKNOWN
eth0 UP
```

`ip -br link` 도 `veth` 쌍은 `eth0@if614` 로 찍습니다. `tcpdump -i` 에 넣을 이름을 찾을 때는 `tcpdump -D` 를 바로 쓰거나 `@.*` 를 지운 값을 씁니다.[^ifname-at]



## 관련 문서

> 포트 진단, 소켓 상태, 패킷 분석 이론을 함께 봅니다.

- [nc 참조 시트](./nc.md) — 임시 리스너 열기와 TCP 포트 연결 확인
- [traceroute 참조 시트](./traceroute.md) — 패킷이 막히는 중간 라우터 홉 추적
- [ss 참조 시트](./ss.md) — 로컬 서버의 실제 리스닝 소켓과 포트 확인
- [무엇을 보려면 무엇을 치는가](../../network/03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md) — 계층별 관측 도구와 양단 캡처의 관측 경계
- [TCP·ICMP 차단 신호와 TTL](../../network/03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md) — RST·DROP·REJECT, ICMP Type 3 코드, 위조 RST 의 TTL 판별
- [신규 서버 네트워크 ACL 진단](../../network/03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md) — 방화벽 차단 판별 순서



## 참고 자료

> macOS 실측, Ubuntu 24.04 읽기 전용 조회, tcpdump·libpcap 공식 매뉴얼과 Linux 커널 소스를 기준으로 작성했습니다.

- 검증 환경: macOS 26.6.2 `/usr/sbin/tcpdump` (`4.99.1`, `libpcap 1.10.1` 실측) · Ubuntu 24.04 LTS `/usr/bin/tcpdump` (`4.99.4`, `libpcap 1.10.4` 읽기 전용 조회)
- 추가 검증 환경: Debian 12.15 컨테이너 `/usr/bin/tcpdump` (`4.99.3`, `libpcap 1.10.3 with TPACKET_V3`, `OpenSSL 3.0.22` 실측)
- [tcpdump(1) 공식 매뉴얼](https://www.tcpdump.org/manpages/tcpdump.1.html)
- [pcap-filter(7) 공식 매뉴얼](https://www.tcpdump.org/manpages/pcap-filter.7.html)
- [the-tcpdump-group/tcpdump status-exit-codes.h (4.99.4)](https://github.com/the-tcpdump-group/tcpdump/blob/tcpdump-4.99.4/status-exit-codes.h)
- [Linux kernel v6.8 net/core/dev.c](https://github.com/torvalds/linux/blob/v6.8/net/core/dev.c)

[^priv]: tcpdump(1) DESCRIPTION 및 Linux `packet(7)`(`CAP_NET_RAW` 권한 요구). <https://www.tcpdump.org/manpages/tcpdump.1.html>
[^env]: macOS 26.6.2 `tcpdump 4.99.1` 실측 및 Ubuntu 24.04 LTS `tcpdump 4.99.4`·`libpcap 1.10.4` 읽기 전용 조회 대조 기준(2026-12-25).
[^exit-code]: macOS 26.6.2 실측 및 `the-tcpdump-group/tcpdump` `status-exit-codes.h` (`tcpdump-4.99.4`) 종료 코드 정의.
[^any]: tcpdump(1) `-i` 항목 — Linux 2.2+ `any`(non-promiscuous) 및 macOS Apple `tcpdump` `pktap,all`·`all` 규약.
[^snap]: tcpdump(1) `-s`·`-C`·`-W` 항목 및 `tcpdump.c` `MakeFilename` (`tcpdump-4.99.4`) 순환 파일명 규약.
[^relseq]: tcpdump(1) `-S` 및 TCP Packets 절 — 상대·절대 TCP 시퀀스 번호 출력 규약.
[^bpf]: pcap-filter(7) `expr relop expr`·`tcp[tcpflags]`·연산자 우선순위 및 IPv4 전용 바이트 색인 규약. <https://www.tcpdump.org/manpages/pcap-filter.7.html>
[^hook]: Linux 커널 v6.8 `net/core/dev.c`(`__netif_receive_skb_core`, `ptype_all`, `__dev_queue_xmit`, `dev_queue_xmit_nit`), `net/ipv4/ip_input.c`(`NF_INET_PRE_ROUTING`·`NF_INET_LOCAL_IN`), `net/ipv4/ip_output.c`(`NF_INET_LOCAL_OUT`·`NF_INET_POST_ROUTING`) 및 `iptables(8)` TABLES(`filter` 테이블 `INPUT`·`OUTPUT` 체인).
[^drop]: tcpdump(1) `-B` 및 종료 요약(`packets dropped by kernel`) 항목. <https://www.tcpdump.org/manpages/tcpdump.1.html>
[^env-deb12]: Debian 12.15 컨테이너(`/usr/bin/tcpdump` `4.99.3`, `libpcap 1.10.3 with TPACKET_V3`, `Bash 5.2.15`) `lo` 캡처 파일 `demo.pcap` 실측(2026-12-30).
[^bpf-ops]: pcap-filter(7) `portrange`(both inclusive), `less`(`len <= length`), `greater`(`len >= length`), `icmp`(`ip proto 1`), `icmp6`(`ip6 proto 58`), `tcp`/`udp`(`proto \tcp`/`proto \udp`), 연산자 우선순위(`Negation has the highest precedence`, `explicit and tokens`). <https://www.tcpdump.org/manpages/pcap-filter.7.html>
[^chk-lo]: Debian 12.15 `tcpdump 4.99.3` 실측(`-v` 대비 `-vv` 에서 `[bad udp cksum ...]` 출력) 및 Linux 루프백 체크섬 오프로딩 동작.
[^opt-t]: tcpdump(1) `-t`·`-tt`·`-ttt`·`-tttt`·`-ttttt` 항목. <https://www.tcpdump.org/manpages/tcpdump.1.html>
[^opt-n]: Debian 12.15 tcpdump(1) `-n` 항목("Don't convert addresses (i.e., host addresses, port numbers, etc.) to names."). <https://www.tcpdump.org/manpages/tcpdump.1.html>
[^ifname-at]: Debian 12.15 `iproute2 6.1.0-3` `ip link show`·`ip -br link`(`eth0@if614`, `lo UNKNOWN`) 및 `tcpdump -D`·`-i eth0@if614` 실측.
