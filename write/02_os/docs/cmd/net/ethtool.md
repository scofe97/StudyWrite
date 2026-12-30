---
title: ethtool 참조 시트
tags: [linux, cheatsheet, network, ethtool, cli, reference]
status: draft
source:
  - ethtool(8) (ethtool 1:6.1-1, Debian 12.15 컨테이너의 man 원문)
  - https://man7.org/linux/man-pages/man8/ethtool.8.html
related:
  - ../README.md
  - ./ip.md
  - ./ss.md
  - ./tcpdump.md
  - ../../network/03-01.무엇을%20보려면%20무엇을%20치는가.md
  - ../../network/03-02.패킷이%20사라지는%20네%20자리.md
  - ../../../book/systems-performance/10-04.네트워크%20%E2%80%94%20관측%20도구.md
updated: 2026-12-30
---

# ethtool 참조 시트

---

> 리눅스 네트워크 인터페이스의 링크 상태, 드라이버 정보, 통계, 오프로드, 링 버퍼를 조회·설정하는 `ethtool` 의 실측 사용법을 모았습니다.

## 개요

> `ethtool` 은 커널의 netlink 인터페이스와 ioctl 호출로 네트워크 드라이버와 하드웨어 설정을 조회하거나 바꿉니다.

`ethtool` 패키지가 제공하는 외부 바이너리입니다(`dpkg -S /sbin/ethtool` 결과 `ethtool: /sbin/ethtool`). 모든 출력은 OrbStack 위 Debian 12.15 컨테이너에서 실측했습니다. 컨테이너는 `--cap-add=NET_ADMIN` 으로 띄웠고 가상 이더넷 쌍(`veth`)을 썼습니다.

가상 장치인 `veth` 는 실제 물리 NIC(Network Interface Card) 하드웨어가 아닙니다. 그래서 링 버퍼(`-g`)나 인터럽트 코얼레싱(`-c`) 같은 요청은 `Operation not supported` 를 냅니다.[^env]



## 핵심 문법

> 대괄호 안의 전역 플래그 뒤에 조회·변경 옵션을 적고, 마지막 인자로 대상 인터페이스 이름을 넘깁니다.

```bash
# 호출 형태 (ethtool -h 출력 발췌)
ethtool [ FLAGS ]  DEVNAME
ethtool [ FLAGS ] -i|--driver DEVNAME
ethtool [ FLAGS ] -S|--statistics DEVNAME
ethtool [ FLAGS ] -k|--show-features|--show-offload DEVNAME
ethtool [ FLAGS ] -K|--features|--offload DEVNAME FEATURE on|off ...
ethtool [ FLAGS ] -g|--show-ring DEVNAME
ethtool [ FLAGS ] -G|--set-ring DEVNAME [ rx N ] [ tx N ] ...
ethtool [ FLAGS ] -l|--show-channels DEVNAME
ethtool [ FLAGS ] -L|--set-channels DEVNAME [ rx N ] [ tx N ] [ other N ] [ combined N ]
ethtool [ FLAGS ] -c|--show-coalesce DEVNAME
ethtool [ FLAGS ] -C|--coalesce DEVNAME [ rx-usecs N ] ...

# 링크 속도와 드라이버 정보를 본다 (링크 상태와 드라이버 정보 조회)
ethtool <인터페이스>
ethtool -i <인터페이스>

# 드라이버별 통계 카운터를 본다 (드라이버 통계와 패킷 드롭 확인)
ethtool -S <인터페이스>

# 오프로드 기능을 조회하거나 켜고 끈다 (오프로드 조회와 켜고 끄기)
ethtool -k <인터페이스>
ethtool -K <인터페이스> <기능> <on|off>

# 링 버퍼·큐·코얼레싱 설정을 조회한다 (링 버퍼·큐·코얼레싱 조회와 경계)
ethtool -g <인터페이스>
ethtool -l <인터페이스>
ethtool -c <인터페이스>
```

### 자주 보는 오프로드와 통계 항목

> 오프로드는 CPU 가 하던 패킷 분할·체크섬 계산을 드라이버나 하드웨어로 넘기는 기능이며, 아래 이름은 출력과 옵션에서 자주 쓰는 항목입니다.

```bash
# 오프로드 항목 (-k 출력 이름 / -K 단축 이름)
# tcp-segmentation-offload      tso   큰 TCP 데이터를 NIC 가 MTU 단위로 나누게 함
# generic-segmentation-offload  gso   TSO 를 지원하지 않는 경로에서 송신 분할을 늦춤
# generic-receive-offload       gro   수신 패킷을 드라이버 단계에서 합쳐 CPU 부담을 줄임
# large-receive-offload         lro   수신 TCP 패킷을 하드웨어에서 병합함 (일부 환경 고정)
# rx-checksumming               rx    수신 패킷의 체크섬 검증을 NIC 쪽으로 넘김

# 물리 NIC 대표 드롭 카운터 (드라이버마다 이름이 다름, 의미 정본은 03-02 노트)
# rx_missed_errors              링 버퍼가 차서 호스트 메모리에 담지 못한 수신 패킷
# rx_dropped                    지원하지 않는 프로토콜이나 L2 필터링 등으로 버린 수신 패킷
# rx_no_buffer_count            일부 드라이버에서 수신 버퍼 부족을 세는 카운터
# rx_fifo_errors                장치 FIFO 오버플로 이벤트 수 (드롭 수와 1:1 아닐 수 있음)
```

드롭 4지점과 `rx_missed_errors`·`rx_dropped` 의 정의 차이는 [패킷이 사라지는 네 자리](../../network/03-02.패킷이%20사라지는%20네%20자리.md)에서 다룹니다.



## 종료 코드

> `ethtool(8)` 원문에는 종료 코드 절이 없으므로 스크립트는 `0` 과 0 이 아닌 값으로 성패를 가릅니다.[^exit]

```bash
# 실측된 종료 코드 (Debian 12.15, ethtool 1:6.1-1)
# 0   조회 또는 변경 성공
# 1   잘못된 인자, 지원하지 않는 조회(-g/-l/-c), [fixed] 항목 변경 실패
# 71  -i 로 존재하지 않는 인터페이스 조회 실패
# 75  인자 없는 기본 조회로 존재하지 않는 인터페이스 조회 실패
# 81  지원하지 않는 링 버퍼 변경(-G) 실패
```

```bash
# 버전 출력은 0 을 돌려준다
#   --version   ethtool 버전 문자열을 출력하고 종료한다
ethtool --version; echo $?
# ethtool version 6.1
# 0

# 드라이버 조회(-i)에서 없는 인터페이스는 71 을 돌려준다
ethtool -i nonexistent0; echo $?
# Cannot get driver information: No such device
# 71

# 루프백(lo) 링 버퍼 조회(-g)는 미지원 오류와 1 을 돌려준다
ethtool -g lo; echo $?
# netlink error: Operation not supported
# 1

# 루프백(lo) 링 버퍼 변경(-G)은 미지원 오류와 81 을 돌려준다
ethtool -G lo rx 4096; echo $?
# netlink error: Operation not supported
# 81
```

```bash
# 알 수 없는 옵션은 안내 줄과 1 을 돌려준다
ethtool --badopt; echo $?
```

```bash
# 결과
ethtool: bad command line argument(s)
For more information run ethtool -h
1
```

```bash
# 옵션 없는 기본 조회에서 없는 인터페이스는 netlink 오류 뒤 75 를 돌려준다
ethtool nonexistent0; echo $?
```

```bash
# 결과
netlink error: no device matches name (offset 24)
netlink error: No such device
netlink error: no device matches name (offset 24)
netlink error: No such device
netlink error: no device matches name (offset 24)
netlink error: No such device
netlink error: no device matches name (offset 24)
netlink error: No such device
netlink error: no device matches name (offset 24)
netlink error: No such device
No data available
75
```

하위 명령에 따라 종료 코드가 `1`, `71`, `75`, `81` 로 갈립니다. 특정 실패 번호를 외워 분기하지 말고 `0` 여부와 표준 오류 문구를 함께 확인합니다.



## 유스케이스

### 실습 준비

> `--cap-add=NET_ADMIN` 으로 띄운 Debian 12 컨테이너에 `ethtool`·`iproute2` 만 설치한 뒤 아래 블록을 실행하면 모든 예제가 쓰는 전용 `veth` 쌍이 생깁니다.

```bash
# 실습용 veth 쌍을 만들고 양쪽 링크를 올린다
# 「링크 상태와 드라이버 정보 조회」 부터 여러 곳에서 쓴다
#   ip link add   가상 네트워크 인터페이스를 생성한다
#   ip link set   인터페이스 관리 상태(up/down)를 바꾼다
ip link add veth-a type veth peer name veth-b
ip link set veth-a up
ip link set veth-b up
```

### 링크 상태와 드라이버 정보 조회

> 속도·이중화·링크 감지 여부와 연결된 커널 드라이버 및 지원 기능을 확인합니다.

```bash
# veth-a 의 링크 속도와 감지 상태를 조회한다
ethtool veth-a
```

```bash
# 결과
Settings for veth-a:
	Supported ports: [  ]
	Supported link modes:   Not reported
	Supported pause frame use: No
	Supports auto-negotiation: No
	Supported FEC modes: Not reported
	Advertised link modes:  Not reported
	Advertised pause frame use: No
	Advertised auto-negotiation: No
	Advertised FEC modes: Not reported
	Speed: 10000Mb/s
	Duplex: Full
	Auto-negotiation: off
	Port: Twisted Pair
	PHYAD: 0
	Transceiver: internal
	MDI-X: Unknown
	Link detected: yes
```

`veth` 는 가상 장치라 물리 케이블 협상 모드는 `Not reported` 로 나옵니다. `Link detected: yes` 와 `Speed: 10000Mb/s`, `Duplex: Full` 만 확인하고 실제 회선 협상 상태로 오해하지 않습니다.

```bash
# 커널 드라이버 이름과 지원 기능 플래그를 조회한다
#   -i   인터페이스에 연결된 드라이버 정보를 조회한다 (--driver)
ethtool -i veth-a
```

```bash
# 결과
driver: veth
version: 1.0
firmware-version: 
expansion-rom-version: 
bus-info: 
supports-statistics: yes
supports-test: no
supports-eeprom-access: no
supports-register-dump: no
supports-priv-flags: no
```

`driver: veth` 와 빈 `bus-info` 를 보고 가상 장치임을 바로 가릴 수 있습니다. 물리 NIC 라면 `bus-info` 에 PCI 주소가 찍히고 `firmware-version` 도 드라이버가 채워 줍니다.

### 드라이버 통계와 패킷 드롭 확인

> 드라이버가 직접 세는 카운터를 전수 출력한 뒤 드롭·에러 계열 이름만 걸러 읽습니다.[^stats]

```bash
# 드라이버 전용 통계를 모두 출력한다
#   -S   표준 또는 드라이버별 통계 카운터를 조회한다 (--statistics)
ethtool -S veth-a
```

```bash
# 결과
NIC statistics:
     peer_ifindex: 3
     rx_queue_0_xdp_packets: 0
     rx_queue_0_xdp_bytes: 0
     rx_queue_0_drops: 0
     rx_queue_0_xdp_redirect: 0
     rx_queue_0_xdp_drops: 0
     rx_queue_0_xdp_tx: 0
     rx_queue_0_xdp_tx_errors: 0
     tx_queue_0_xdp_xmit: 0
     tx_queue_0_xdp_xmit_errors: 0
     rx_pp_alloc_fast: 0
     rx_pp_alloc_slow: 0
     rx_pp_alloc_slow_ho: 0
     rx_pp_alloc_empty: 0
     rx_pp_alloc_refill: 0
     rx_pp_alloc_waive: 0
     rx_pp_recycle_cached: 0
     rx_pp_recycle_cache_full: 0
     rx_pp_recycle_ring: 0
     rx_pp_recycle_ring_full: 0
     rx_pp_recycle_released_ref: 0
```

`veth` 의 `ethtool -S` 는 짝 인터페이스의 번호(`peer_ifindex`)와 XDP·페이지 풀 카운터를 주로 냅니다. 물리 NIC 에서 자주 찾는 `rx_missed_errors` 나 `rx_no_buffer_count` 는 드라이버마다 이름이 다르므로 아래 패턴으로 훑습니다.

```bash
# 드롭·에러·미스·FIFO 이름이 들어간 줄만 걸러 본다
#   grep -iE   대소문자를 가리지 않고 확장 정규식으로 줄을 고른다
ethtool -S veth-a | grep -iE 'drop|err|miss|fifo'
```

```bash
# 결과
     rx_queue_0_drops: 0
     rx_queue_0_xdp_drops: 0
     rx_queue_0_xdp_tx_errors: 0
     tx_queue_0_xdp_xmit_errors: 0
```

출력 값은 부팅이나 인터페이스 생성 이후의 누적치입니다. 일정 간격으로 두 번 조회해 증가분이 있는지 판단하는 절차는 [무엇을 보려면 무엇을 치는가](../../network/03-01.무엇을%20보려면%20무엇을%20치는가.md)와 [패킷이 사라지는 네 자리](../../network/03-02.패킷이%20사라지는%20네%20자리.md)에 있습니다.

### 오프로드 조회와 켜고 끄기

> 현재 켜져 있는 오프로드 기능 목록과 변경 가능 여부를 보고, 고정되지 않은 항목을 껐다가 원복합니다.[^offload]

```bash
# 오프로드와 기타 커널 기능 상태를 조회한다
#   -k   프로토콜 오프로드와 기능 상태를 출력한다 (--show-features, --show-offload)
ethtool -k veth-a
```

```bash
# 결과
Features for veth-a:
rx-checksumming: on
tx-checksumming: on
	tx-checksum-ipv4: off [fixed]
	tx-checksum-ip-generic: on
	tx-checksum-ipv6: off [fixed]
	tx-checksum-fcoe-crc: off [fixed]
	tx-checksum-sctp: on
scatter-gather: on
	tx-scatter-gather: on
	tx-scatter-gather-fraglist: on
tcp-segmentation-offload: on
	tx-tcp-segmentation: on
	tx-tcp-ecn-segmentation: on
	tx-tcp-mangleid-segmentation: on
	tx-tcp6-segmentation: on
	tx-tcp-accecn-segmentation: on
generic-segmentation-offload: on
generic-receive-offload: off
large-receive-offload: off [fixed]
rx-vlan-offload: on
tx-vlan-offload: on
ntuple-filters: off [fixed]
receive-hashing: off [fixed]
highdma: on
rx-vlan-filter: off [fixed]
vlan-challenged: off [fixed]
tx-gso-robust: off [fixed]
tx-fcoe-segmentation: off [fixed]
tx-gre-segmentation: on
tx-gre-csum-segmentation: on
tx-ipxip4-segmentation: on
tx-ipxip6-segmentation: on
tx-udp_tnl-segmentation: on
tx-udp_tnl-csum-segmentation: on
tx-gso-partial: off [fixed]
tx-tunnel-remcsum-segmentation: off [fixed]
tx-sctp-segmentation: on
tx-esp-segmentation: off [fixed]
tx-udp-segmentation: on
tx-gso-list: on
tx-nocache-copy: off
loopback: off [fixed]
rx-fcs: off [fixed]
rx-all: off [fixed]
tx-vlan-stag-hw-insert: on
rx-vlan-stag-hw-parse: on
rx-vlan-stag-filter: off [fixed]
l2-fwd-offload: off [fixed]
hw-tc-offload: off [fixed]
esp-hw-offload: off [fixed]
esp-tx-csum-hw-offload: off [fixed]
rx-udp_tunnel-port-offload: off [fixed]
tls-hw-tx-offload: off [fixed]
tls-hw-rx-offload: off [fixed]
rx-gro-hw: off [fixed]
rx-gro-list: off
macsec-hw-offload: off [fixed]
rx-udp-gro-forwarding: off
hsr-tag-ins-offload: off [fixed]
hsr-tag-rm-offload: off [fixed]
hsr-fwd-offload: off [fixed]
hsr-dup-offload: off [fixed]
```

`[fixed]` 가 없는 항목만 `-K` 로 바꿀 수 있습니다. 여기서는 기본값이 `on` 인 `tcp-segmentation-offload`(`tso`)를 껐다가 다시 켭니다.

```bash
# tso 를 끄고 -k 로 바뀐 값을 확인한다
#   -K   오프로드나 커널 기능을 켜거나 끈다 (--features, --offload)
ethtool -K veth-a tso off
ethtool -k veth-a | grep '^tcp-segmentation-offload:'
# tcp-segmentation-offload: off

# tso 를 다시 켜서 원래 상태로 되돌린다
ethtool -K veth-a tso on
ethtool -k veth-a | grep '^tcp-segmentation-offload:'
# tcp-segmentation-offload: on
```

`tso` 를 바꿀 때 이 환경에서는 별도 표준 출력 줄이 나오지 않고 종료 코드 `0` 으로 끝납니다. 따라서 변경 뒤에는 `ethtool -k` 로 실제 상태를 다시 읽어 확인합니다.

### 링 버퍼·큐·코얼레싱 조회와 경계

> 가상 `veth` 에서 하드웨어 링 버퍼·채널(큐)·인터럽트 코얼레싱을 조회해 지원되는 항목과 미지원 경계를 가릅니다.[^channels]

```bash
# 수신·송신 링 버퍼 크기를 조회한다
#   -g   RX/TX 링 버퍼 항목 수를 조회한다 (--show-ring)
ethtool -g veth-a; echo $?
# netlink error: Operation not supported
# 1

# 인터럽트 코얼레싱(모아서 알리기) 설정을 조회한다
#   -c   코얼레싱 대기 시간과 패킷 수 기준을 조회한다 (--show-coalesce)
ethtool -c veth-a; echo $?
# netlink error: Operation not supported
# 1
```

```bash
# 채널(IRQ 와 그 IRQ 를 일으키는 큐 묶음) 수를 조회한다
#   -l   장치의 RX/TX/Other/Combined 채널 수를 조회한다 (--show-channels)
ethtool -l veth-a; echo $?
```

```bash
# 결과
Channel parameters for veth-a:
Pre-set maximums:
RX:		8
TX:		8
Other:		n/a
Combined:	n/a
Current hardware settings:
RX:		1
TX:		1
Other:		n/a
Combined:	n/a
0
```

이 커널의 `veth` 는 `-g` 와 `-c` 에서 `Operation not supported` 를 냅니다. 반면 `-l` 은 `RX`·`TX` 채널 수(`Pre-set maximums: 8`, 현재 `1`)를 돌려줍니다. 다만 `Combined` 는 `n/a` 라 지원하지 않습니다. 물리 NIC 의 변경 구문은 아래와 같습니다.[^ring-coalesce]

```bash
# 물리 NIC 전용 변경 구문 — 이 환경 미실행 (ethtool(8) 매뉴얼 근거)
#   -G rx N        수신 링 버퍼 항목 수를 N 으로 바꾼다 (--set-ring)
#   -L combined N  송수신 겸용 채널 수를 N 으로 바꾼다 (--set-channels)
#   -C rx-usecs N  수신 인터럽트 대기 시간(마이크로초)을 바꾼다 (--coalesce)
ethtool -G <물리-인터페이스> rx 4096
ethtool -L <물리-인터페이스> combined 4
ethtool -C <물리-인터페이스> rx-usecs 50
```

위 세 명령은 물리 NIC 드라이버 전용 예시이며 가상 `veth` 컨테이너에서는 실행하지 않았습니다. 실제 운영 NIC 에 적용하기 전에 반드시 `-g`·`-l`·`-c` 로 현재 값과 `Pre-set maximums` 상한을 먼저 확인합니다.

### 실습 정리

```bash
# veth-a 를 지우면 짝으로 묶인 veth-b 도 함께 사라진다
#   ip link del   가상 네트워크 인터페이스를 삭제한다
ip link del veth-a
ip link show veth-a; echo $?
# Device "veth-a" does not exist.
# 1

ip link show veth-b; echo $?
# Device "veth-b" does not exist.
# 1
```



## 주의사항과 동작 원리

### 고정 오프로드 항목의 변경 거부

> `ethtool -k` 출력에 `[fixed]` 가 붙은 기능은 드라이버가 변경을 막아 두었으므로 `-K` 로 바꿀 수 없습니다.[^env]

```bash
# 단독 실행용 veth 쌍을 만들고 [fixed] 항목 몇 줄을 확인한다
ip link add veth-fix-a type veth peer name veth-fix-b
ip link set veth-fix-a up
ethtool -k veth-fix-a | grep '\[fixed\]' | head -n 5
```

```bash
# 결과
	tx-checksum-ipv4: off [fixed]
	tx-checksum-ipv6: off [fixed]
	tx-checksum-fcoe-crc: off [fixed]
large-receive-offload: off [fixed]
ntuple-filters: off [fixed]
```

```bash
# [fixed] 인 lro 를 켜려 하면 오류 문구와 1 을 내고 상태는 그대로 남는다
ethtool -K veth-fix-a lro on; echo $?
```

```bash
# 결과
Could not change any device features
Actual changes:
rx-lro: off [requested on]
1
```

```bash
# 상태 재확인 뒤 임시 veth 쌍을 지운다
ethtool -k veth-fix-a | grep '^large-receive-offload:'
# large-receive-offload: off [fixed]

ip link del veth-fix-a
```

`[fixed]` 표기 자체의 설명은 `ethtool(8)` 원문에 따로 실려 있지 않습니다. 변경 전에는 `ethtool -k` 출력에서 해당 기능 줄에 `[fixed]` 가 붙었는지 먼저 확인합니다.

### 설정 변경의 비영속성과 링크 리셋

> `ethtool -K`·`-G`·`-L` 은 실행 중인 장치 상태만 바꾸므로 인터페이스가 다시 만들어지거나 재부팅되면 기본값으로 돌아갑니다.[^persist]

```bash
# 임시 veth 에서 tso 를 끈 뒤 지웠다가 같은 이름으로 다시 만든다
ip link add veth-tmp-a type veth peer name veth-tmp-b
ethtool -K veth-tmp-a tso off
ethtool -k veth-tmp-a | grep '^tcp-segmentation-offload:'
# tcp-segmentation-offload: off

ip link del veth-tmp-a
ip link add veth-tmp-a type veth peer name veth-tmp-b
ethtool -k veth-tmp-a | grep '^tcp-segmentation-offload:'
# tcp-segmentation-offload: on

ip link del veth-tmp-a
```

컨테이너 재부팅 자체와 물리 NIC 링크 리셋은 이 환경에서 실행하지 않았습니다. 영구 반영이 필요하면 systemd-networkd·NetworkManager·ifupdown 같은 호스트 네트워크 설정 도구에 기록합니다.

물리 NIC 에서 `-G` 나 `-L` 로 링 버퍼 크기나 큐 수를 바꿀 때는 드라이버가 잠시 링크를 리셋해 통신이 끊길 수 있습니다. 운영 서버에서는 원격 접속 단절에 대비해 콘솔을 확보하거나 변경 창에서 실행합니다.

### 컨테이너 veth와 호스트 NIC 구분

> 컨테이너 안의 `eth0` 은 대부분 가상 `veth` 라 물리 NIC 의 링 버퍼 드롭이 보이지 않습니다.

```bash
# 컨테이너 내부 eth0 의 드라이버와 링 버퍼 지원 여부를 확인한다
ethtool -i eth0 | grep -E '^(driver|bus-info|supports-statistics):'
```

```bash
# 결과
driver: veth
bus-info: 
supports-statistics: yes
```

```bash
ethtool -g eth0; echo $?
# netlink error: Operation not supported
# 1
```

`driver: veth` 가 보이면 컨테이너 내부에서는 하드웨어 링 버퍼 크기도 물리 드롭 카운터도 조회할 수 없습니다. 실제 링 버퍼 포화 여부는 호스트 네임스페이스에서 물리 NIC 이름에 `ethtool -S` 와 `ethtool -g` 를 실행해 확인합니다.



## 관련 문서

> 인터페이스 설정, 소켓·패킷 관측, 드롭 진단 이론은 아래 문서에서 이어서 봅니다.

- [ip 참조 시트](./ip.md) — 인터페이스 생성·상태·통계 조회와 `veth` 관리
- [ss 참조 시트](./ss.md) — 드라이버 다음 단계인 커널 소켓·큐 상태 조회
- [tcpdump 참조 시트](./tcpdump.md) — 카운터로 가려진 드롭의 실제 패킷 내용 확인
- [무엇을 보려면 무엇을 치는가](../../network/03-01.무엇을%20보려면%20무엇을%20치는가.md) — 증상별 진단 도구 선택과 누적 카운터 판독
- [패킷이 사라지는 네 자리](../../network/03-02.패킷이%20사라지는%20네%20자리.md) — 링 버퍼 포화와 `rx_missed_errors`·`rx_dropped` 구분
- [네트워크 — 관측 도구](../../../book/systems-performance/10-04.네트워크%20%E2%80%94%20관측%20도구.md) — 정적 성능 점검에서의 `ethtool` 활용
- [리눅스 명령어 시트](../README.md) — 다른 명령어 참조 시트 목록



## 참고 자료

> 검증 환경과 1차 매뉴얼 출처입니다.

- 검증 환경: OrbStack Docker `debian:12` (`--cap-add=NET_ADMIN`), Debian 12.15 — 2026-12-30 실측
- 커널·패키지: `7.3.7-orbstack`, `ethtool 1:6.1-1`, `iproute2 6.1.0-3`
- 미실행 범위: 물리 NIC 변경 구문(`-G rx 4096`, `-L combined 4`, `-C rx-usecs 50`), 컨테이너 재부팅 초기화, 물리 NIC 링크 리셋은 가상 `veth` 컨테이너 환경 특성상 실행하지 않았습니다
- [ethtool(8) — Linux manual page](https://man7.org/linux/man-pages/man8/ethtool.8.html)

[^env]: `ethtool(8)` DESCRIPTION — "ethtool is used to query and control network device driver and hardware settings, particularly for wired Ethernet devices." BUGS — "Not supported (in part or whole) on all network drivers."
[^exit]: `ethtool(8)` (Ethtool version 6.1, December 2022) 원문에는 `EXIT STATUS` 절이 없습니다. 본문 종료 코드 `0`·`1`·`71`·`75`·`81` 은 Debian 12.15 컨테이너 실측값입니다.
[^stats]: `ethtool(8)` `-S --statistics` — "NIC- and driver-specific statistics and standard statistics are independent, devices may implement either, both or none. There is little commonality between naming of NIC- and driver-specific statistics across vendors."
[^offload]: `ethtool(8)` `-K --features --offload` — "Changes the offload parameters and other features of the specified network device. The following feature names are built-in and others may be defined by the kernel."
[^channels]: `ethtool(8)` `-l --show-channels` — "Queries the specified network device for the numbers of channels it has. A channel is an IRQ and the set of queues that can trigger that IRQ."
[^ring-coalesce]: `ethtool(8)` `-G --set-ring` `rx N` — "Changes the number of ring entries for the Rx ring.", `-L --set-channels` `combined N` — "Changes the number of multi-purpose channels.", `-C --coalesce` — "Changes the coalescing settings of the specified network device."
[^persist]: `ethtool(8)` `-E --change-eeprom` — "Because of the persistent nature of writing to the EEPROM, a device-specific magic key must be specified to prevent the accidental writing to the EEPROM." `-s --change` `mdix` — "if necessary may reset the link to cause the change to take effect." `-G`/`-L`/`-K` 의 재부팅 초기화와 물리 NIC 링크 리셋 가능성은 `ethtool(8)` 해당 옵션 절에 직접 명시돼 있지 않은 일반 리눅스 드라이버 동작입니다.
