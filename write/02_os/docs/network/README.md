---
title: "02_os/docs/network — 네트워크"
tags: [moc, network, tls, ssh, tunneling]
status: draft
source:
  - https://www.rfc-editor.org/rfc/rfc9846
related:
  - ../../README.md
  - ../../network-keywords.md
  - ../proxy/README.md
updated: 2026-12-30
review:
  status: pending
---

# 네트워크
---

> 책 한 권에 묶이지 않는 네트워크 주제를 번호 묶음으로 모읍니다. 프로토콜의 동작, 설정이 바꾸는 것, 운영에서 확인하는 방법을 다룹니다.

## 번호별 주제

> 이미 파일이 있는 묶음만 장 번호를 붙이고, 아직 쓰지 않은 주제는 번호 없는 후보 묶음으로 둡니다.

- `01` TLS·PKI: 1.2·1.3 비교([01-01](./01-01.TLS%201.2%C2%B71.3%20%EB%B9%84%EA%B5%90.md)), 1.3 끄기 영향([01-02](./01-02.TLS%201.3%20%EB%81%84%EA%B8%B0%EC%99%80%20%EA%B7%B8%20%EC%98%81%ED%96%A5.md)), 최소 버전 1.2([01-03](./01-03.TLS%20%EC%B5%9C%EC%86%8C%20%EB%B2%84%EC%A0%84%201.2.md)), 적용 사례([01-04](./01-04.nginx%20%EB%B3%B4%EC%95%88%20%EA%B6%8C%EA%B3%A0%EC%99%80%20TLS%201.3%20%EB%81%84%EA%B8%B0.md)), 사설 Root CA 배포([01-05](./01-05.%EC%82%AC%EC%84%A4%20Root%20CA%C2%B7%EC%8B%A0%EB%A2%B0%20%EC%A0%80%EC%9E%A5%EC%86%8C%20%EB%B0%B0%ED%8F%AC.md)), ACME·DNS-01·Certificate Transparency([01-06](./01-06.ACME%C2%B7DNS-01%C2%B7Certificate%20Transparency.md)), Keyless TLS·원격 서명 분리·TLS Exporter([01-07](./01-07.Keyless%20TLS%C2%B7%EC%9B%90%EA%B2%A9%20%EC%84%9C%EB%AA%85%20%EB%B6%84%EB%A6%AC%EC%99%80%20TLS%20Exporter.md)), 전자서명 비교·키 길이·포스트 퀀텀 암호([01-08](./01-08.%EC%A0%84%EC%9E%90%EC%84%9C%EB%AA%85%20%EB%B9%84%EA%B5%90%C2%B7%ED%82%A4%20%EA%B8%B8%EC%9D%B4%EC%99%80%20%ED%8F%AC%EC%8A%A4%ED%8A%B8%20%ED%80%80%ED%85%80%20%EC%95%94%ED%98%B8.md)), OpenSSL X.509·사설 2계층 CA·CRL([01-09](./01-09.OpenSSL%20X.509%C2%B7%EC%82%AC%EC%84%A4%202%EA%B3%84%EC%B8%B5%20CA%C2%B7CRL.md)). [01-01 부터 읽습니다](./01-01.TLS%201.2%C2%B71.3%20%EB%B9%84%EA%B5%90.md).
- `02` DNS: bind9 권한 서버 구성, macOS·Linux Split DNS, CoreDNS 스텁 도메인 연동과 확인 명령. [02-01 부터 읽습니다](./02-01.bind9%C2%B7Split%20DNS.md).
- `03` 진단·관측: PMTUD([03-01](./03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md)), conntrack/SNAT([03-02](./03-02.%ED%8C%A8%ED%82%B7%EC%9D%B4%20%EC%82%AC%EB%9D%BC%EC%A7%80%EB%8A%94%20%EB%84%A4%20%EC%9E%90%EB%A6%AC.md)), ICMP([03-03](./03-03.TCP%C2%B7ICMP%20%EC%B0%A8%EB%8B%A8%20%EC%8B%A0%ED%98%B8%EC%99%80%20TTL.md)), ACL([03-04](./03-04.%EC%8B%A0%EA%B7%9C%20%EC%84%9C%EB%B2%84%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%20ACL%20%EC%A7%84%EB%8B%A8.md)). [03-01 부터 읽습니다](./03-01.%EB%AC%B4%EC%97%87%EC%9D%84%20%EB%B3%B4%EB%A0%A4%EB%A9%B4%20%EB%AC%B4%EC%97%87%EC%9D%84%20%EC%B9%98%EB%8A%94%EA%B0%80.md).
- `04` HTTP 파싱 경계·전송: HTTP/1.1 메시지 경계(CL·TE)·Request Smuggling·경로 정규화·Nginx `location ^~` 우회 방어와 HTTP/2(`h2c`) Upgrade DoS 조건은 [04-01](./04-01.HTTP%20%ED%8C%8C%EC%8B%B1%20%EA%B2%BD%EA%B3%84%C2%B7Request%20Smuggling%C2%B7h2c%20DoS.md), 단일 연결 다중화·half-close·`yamux`·QUIC 독립 스트림·연결 마이그레이션·RFC 9221 DATAGRAM 은 [04-02](./04-02.QUIC%C2%B7HTTP3%EC%99%80%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%8B%A4%EC%A4%91%ED%99%94.md) 에서 봅니다.
- `05` L2 스위칭·루프: 이더넷 루프·브로드캐스트 스톰·FDB 오염과 STP(802.1D)/RSTP(802.1w)·LACP 비교를 다룹니다. Linux 브리지 STP·VLAN 필터링은 [05-01](./05-01.L2%20%EB%A3%A8%ED%94%84%C2%B7%EB%B8%8C%EB%A1%9C%EB%93%9C%EC%BA%90%EC%8A%A4%ED%8A%B8%20%EC%8A%A4%ED%86%B0%C2%B7STP.md) 에서 봅니다.
- `06` 호스트 경로·라우팅·시계 동기화: `blackhole`·비대칭·헤어핀([06-01](./06-01.%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7%EB%B9%84%EB%8C%80%EC%B9%AD%20%EA%B2%BD%EB%A1%9C%EC%99%80%20%EC%83%81%ED%83%9C%20%EC%9E%A5%EB%B9%84.md)), OSPF·BGP(RFC 8212)·FRR([06-02](./06-02.%EB%8F%99%EC%A0%81%20%EB%9D%BC%EC%9A%B0%ED%8C%85%20%EC%9A%B4%EC%98%81%C2%B7OSPF%20%EC%9D%B8%EC%A0%91%C2%B7BGP%20%EA%B4%91%EA%B3%A0%20%EC%82%AC%EB%8B%A4%EB%A6%AC.md)), NTP·chrony·시계 동기화([06-03](./06-03.NTP%C2%B7chrony%C2%B7%EC%8B%9C%EA%B3%84%20%EB%8F%99%EA%B8%B0%ED%99%94.md)).
- `07` 터널링·포트 포워딩·오버레이: RFC 4254 채널 다중화, `-L`·`-R`·`-D`(SOCKS5)·`ProxyJump` 중첩 암호화, `sshd_config` 포워딩 통제와 WAN 전송 한계는 [07-01](./07-01.SSH%20%ED%84%B0%EB%84%90%EB%A7%81%C2%B7%ED%8F%AC%ED%8A%B8%20%ED%8F%AC%EC%9B%8C%EB%94%A9%C2%B7ProxyJump.md), NAT 매핑·STUN/TURN/ICE·역방향 터널 풀·하트비트·임대 Lease·도구 비교는 [07-02](./07-02.NAT%20Traversal%EA%B3%BC%20%EC%97%AD%EB%B0%A9%ED%96%A5%20%ED%84%B0%EB%84%90%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md), 오버레이·부트스트랩·가십·Kademlia DHT·서명 디스크립터·P2C·Sybil/Eclipse 신뢰 정책은 [07-03](./07-03.%EC%98%A4%EB%B2%84%EB%A0%88%EC%9D%B4%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%C2%B7%ED%94%BC%EC%96%B4%20%ED%83%90%EC%83%89%EA%B3%BC%20%EC%8B%A0%EB%A2%B0%20%EC%A0%95%EC%B1%85.md) 에서 봅니다.
- `08` Netfilter 심화: Martian·`rp_filter` 역경로 검증, `iptables` 타깃과 커널 반환값, 훅 우선순위 숫자와 노드 `sysctl` 사전 점검을 다룹니다. [08-01](./08-01.Netfilter%20%EC%8B%AC%ED%99%94.md) 에서 봅니다.
- 후보 — `06` 보강: ECMP, 라우트 소유자(`proto`), policy routing·VRF, QoS·`tc`
- 후보 — 방화벽·경계 보안·DDoS: 방화벽 유형과 fail-open/fail-close, DDoS 공격·완화, 봇 관리·JA3/JA4, GRE·site-to-site 터널
- 후보 — HTTP·전송 보강: HTTP 캐시(`Cache-Control`·`ETag`·`Vary`), HTTP 성능 축, 닫힌 소켓 쓰기(`EPIPE`·`SIGPIPE`·`RST`)
- 후보 — 데이터센터·광역 경로: spine-leaf(Clos), anycast, MPLS·SD-WAN, 네트워크 설정 자동화(NETCONF·gNMI·YANG)
- 후보 — 원시 소켓과 패킷 캡처 원리: `AF_PACKET`(`SOCK_RAW`·`ETH_P_ALL`)이 `AF_INET` 과 달리 L2 프레임 원본을 복사해 읽는 커널 통로이고 tcpdump·Wireshark 가 이를 쓰는 점, tcpdump 를 설치할 수 없는 폐쇄망에서 Python 표준 라이브러리로 캡처하는 방법
- 후보 — HTTP 인증 헤더: `Authorization: Basic` 이 암호화가 아니라 base64 인코딩이라 평문 HTTP 에서는 캡처로 아이디·비밀번호가 복원되는 이유, Bearer 와의 비교, 80 포트에서 HTTPS 로 리다이렉트하기 전에 자격 증명이 나가는 위험



## 1차 자료

> RFC 와 구현체의 공식 문서를 기준으로 삼습니다.

- [RFC 9846 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc9846)
- [RFC 8446 — The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [RFC 9325 — TLS 사용 권고](https://www.rfc-editor.org/rfc/rfc9325)
- [RFC 5705 — Keying Material Exporters for TLS](https://www.rfc-editor.org/rfc/rfc5705)
- [RFC 9266 — Channel Bindings for TLS 1.3](https://www.rfc-editor.org/rfc/rfc9266)
- [RFC 9345 — Delegated Credentials for TLS and DTLS](https://www.rfc-editor.org/rfc/rfc9345)
- [RFC 8555 — Automatic Certificate Management Environment (ACME)](https://www.rfc-editor.org/rfc/rfc8555)
- [RFC 8737 — ACME TLS-ALPN Challenge Extension](https://www.rfc-editor.org/rfc/rfc8737)
- [RFC 8659 — DNS Certification Authority Authorization (CAA)](https://www.rfc-editor.org/rfc/rfc8659)
- [RFC 8657 — CAA Record Extensions for Account URI and ACME Method Binding](https://www.rfc-editor.org/rfc/rfc8657)
- [RFC 6962 — Certificate Transparency](https://www.rfc-editor.org/rfc/rfc6962)
- [RFC 9162 — Certificate Transparency Version 2.0](https://www.rfc-editor.org/rfc/rfc9162)
- [RFC 8017 — PKCS #1: RSA Cryptography Specifications Version 2.2](https://www.rfc-editor.org/rfc/rfc8017)
- [RFC 6979 — Deterministic Usage of DSA and ECDSA](https://www.rfc-editor.org/rfc/rfc6979)
- [RFC 8032 — Edwards-Curve Digital Signature Algorithm (EdDSA)](https://www.rfc-editor.org/rfc/rfc8032)
- [RFC 10024 — PQ/T Hybrid Key Agreement Mechanisms for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024)
- [NIST SP 800-57 Part 1 Rev. 5 — Recommendation for Key Management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)
- [NISTIR 8105 — Report on Post-Quantum Cryptography](https://csrc.nist.gov/pubs/ir/8105/final)
- [NIST FIPS 203 — ML-KEM Standard](https://csrc.nist.gov/pubs/fips/203/final)
- [NIST FIPS 204 — ML-DSA Standard](https://csrc.nist.gov/pubs/fips/204/final)
- [NIST FIPS 205 — SLH-DSA Standard](https://csrc.nist.gov/pubs/fips/205/final)
- [RFC 7239 — Forwarded HTTP Extension](https://www.rfc-editor.org/rfc/rfc7239)
- [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 9112 — HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112)
- [RFC 9113 — HTTP/2](https://www.rfc-editor.org/rfc/rfc9113)
- [RFC 9000 — QUIC: A UDP-Based Multiplexed and Secure Transport](https://www.rfc-editor.org/rfc/rfc9000)
- [RFC 9001 — Using TLS to Secure QUIC](https://www.rfc-editor.org/rfc/rfc9001)
- [RFC 9221 — An Unreliable Datagram Extension to QUIC](https://www.rfc-editor.org/rfc/rfc9221)
- [RFC 4787 — Network Address Translation (NAT) Behavioral Requirements for Unicast UDP](https://www.rfc-editor.org/rfc/rfc4787)
- [RFC 8489 — Session Traversal Utilities for NAT (STUN)](https://www.rfc-editor.org/rfc/rfc8489)
- [RFC 8656 — Traversal Using Relays around NAT (TURN)](https://www.rfc-editor.org/rfc/rfc8656)
- [RFC 8445 — Interactive Connectivity Establishment (ICE)](https://www.rfc-editor.org/rfc/rfc8445)
- [nginx ngx_http_ssl_module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)
- [RFC 2328 — OSPF Version 2](https://www.rfc-editor.org/rfc/rfc2328)
- [RFC 4271 — BGP-4](https://www.rfc-editor.org/rfc/rfc4271)
- [RFC 8212 — Default EBGP Route Propagation Behavior without Policies](https://www.rfc-editor.org/rfc/rfc8212)
- [Linux 커널 Bridge 문서](https://docs.kernel.org/networking/bridge.html)
- [Linux 커널 ip-sysctl 문서](https://docs.kernel.org/networking/ip-sysctl.html)
- [FRRouting 공식 문서](https://docs.frrouting.org/en/latest/about.html)
- [RFC 5905 — Network Time Protocol Version 4](https://www.rfc-editor.org/rfc/rfc5905)
- [chrony 4.9 `chrony.conf(5)`](https://chrony-project.org/doc/4.9/chrony.conf.html)
- [chrony 4.9 `chronyc(1)`](https://chrony-project.org/doc/4.9/chronyc.html)
- [systemd `timedatectl(1)`](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html)
- [Linux man-pages `hwclock(8)`](https://man7.org/linux/man-pages/man8/hwclock.8.html)
- [RFC 4254 — SSH Connection Protocol](https://www.rfc-editor.org/rfc/rfc4254)
- [RFC 1928 — SOCKS Protocol Version 5](https://www.rfc-editor.org/rfc/rfc1928)
- [Netfilter 공식 문서](https://www.netfilter.org/documentation/)
- [Linux 커널 netfilter_ipv4.h (훅 우선순위)](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/netfilter_ipv4.h)



## 관련 문서

- [02_os 카테고리](../../README.md)
- [네트워크 개발 키워드](../../network-keywords.md)
- [프록시 문서](../proxy/README.md)
