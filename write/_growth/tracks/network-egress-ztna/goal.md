# 아웃바운드 프록시·ZTNA 경계

> [상위 방향](../../goal.md)(변하지 않는 근본)을 폐쇄망 아웃바운드 프록시 통제, VPN 과노출·횡적 이동 방어와 ZTNA·역방향 터널, CT 비노출 ACME DNS-01·Netfilter 심화 방어에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/network-egress-ztna/` 으로 이동



## 최종 목표

- Squid 포워드 프록시와 Dante SOCKS5(`client`·`socks`·`socks5h://`)로 폐쇄망 아웃바운드 허용 목록을 구현한다. SSL Bump 복호화 경계도 판정한다.
- VPN L3 과노출과 `ForwardAgent` 탈취 위험을 진단한다. `ProxyJump`(`-W %h:%p`)·`sshd_config`·ZTNA 역방향 터널(임대 TTL·`fail-closed`)로 전환한다.
- 내부 도메인 CT 비노출용 ACME `DNS-01`(CNAME 위임·CAA)과 사설 CA 경계를 설계한다. Netfilter 우선순위·`rp_filter` 폐기를 검증해 3분 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **폐쇄망 아웃바운드 허용 목록(Squid·Dante)과 SSL Bump 경계**: 폐쇄망 워크로드의 무분별한 외부 통신과 메타데이터(`169.254.169.254`)·루프백 SSRF 노출, 비HTTP TCP·UDP 출구 공백을 막기 위해 Squid 와 Dante 를 구성한다. Squid 에서 포트 제한(`!Safe_ports`·`CONNECT !SSL_ports`)·`dstdomain` 선행 점 규칙(`.example.com`)·`acl` OR 대 `http_access` AND 첫 일치 평가·말미 `http_access deny all` 을 작성하고 `squid -k parse` 로 사전 검증한다. Dante 1.4+ 문법으로 사설 `internal` 바인딩·`user.unprivileged` 권한 분리·1관문 `client`→2관문 `socks`(`127.0.0.0/8`·내부 대역 선차단·`command: connect udpassociate`·기본 거부)를 구성하고 `sockd -V` 로 검증한다. `curl -x` 와 `curl --socks5-hostname`(`socks5h://` `ATYP=0x03` 원격 DNS 해석)으로 허용·차단과 `access.log`(`TCP_TUNNEL/200`·`TCP_DENIED/403`)를 대조한다. 비인가 도메인·IP·비허용 포트 차단율 `100%`, `socks5://` 대 `socks5h://` 해석 차이, SSL Bump 도입 시 인증서 피닝 앱 연결 중단과 `splice` 우회 한계를 실증하고 3분 구두 방어한다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | **VPN L3 과노출·`ForwardAgent` 탈취 방어와 ZTNA·Bastion·역방향 터널**: Split-tunnel Client VPN 의 L3 서브넷 과노출과 개발망 겸용 Bastion 의 `ForwardAgent`(`ssh -A`) `SSH_AUTH_SOCK` 대리 서명 횡적 이동 위험을 재현한다. 또한 NAT·CGNAT(`100.64.0.0/10`) 뒤 서비스의 `conntrack` 유휴 만료(UDP `30s`/`120s`·NAT Gateway TCP `350s` 대 리눅스 `tcp_keepalive_time 7200s`)로 터널이 조용히 끊기는 장애를 재현한다. 전용 Management VPC·격리 데모 VPC 분리, `ForwardAgent no`·`ProxyJump`(`-J`·`-W %h:%p` 이중 종단 암호화), `sshd_config`(`AllowTcpForwarding local`·`AllowAgentForwarding no`·`GatewayPorts no`·`PermitOpen` 화이트리스트·`ForceCommand /bin/false`) 최소 허용 정책으로 잠근다. NIST SP 800-207 PEP·PDP 모델과 ZTNA 아웃바운드 역방향 터널(사전 대기 연결 풀·`15~30s` 앱 하트비트·지수 백오프+jitter·`Pending`→`Active`→`Expired`→`Closed` 임대 TTL과 `fail-closed`·취소 전파)로 전환하고 `conntrack -L`·`ss -tnpo`·`sysctl` 로 유지 상태를 확인한다. `ForwardAgent` 대리 인증 차단율 `100%`, 인바운드 개방 포트 `0개` 상태의 단일 앱 L7 도달성, 유휴 구간 단절 `0건` 및 임대 만료 시 좀비 세션 즉시 회수를 실증하고 3분 구두 방어한다. |
| **G3** | 2주차 후반 (+14d) | - | **내부 도메인 CT 비노출 ACME DNS-01 자동화와 Netfilter 심화 방어**: 내부 호스트명으로 공인 ACME 인증서를 발급할 때 공개 Certificate Transparency(CT) 머클 트리에 내부 자산명이 영구 노출되는 사고와 주 도메인 DNS API 키 유출 위험을 진단한다. `dig +noall +answer TXT`/`CAA` 와 `openssl x509 -noout -ext ct_precert_scts` 로 `DNS-01`·CAA(`issue`·`issuewild`·`validationmethods=dns-01`·`SERVFAIL` 차단)·SCT(180일 이하 로그 2개·운영자 2곳 이상)를 검증한다. 주 도메인 `_acme-challenge` CNAME 전용 존 위임으로 API 권한을 격리하고 와일드카드·사설 Root CA 분기 정책을 설계한다. 방화벽 규칙에 차단이 없는데 비대칭 경로 패킷이 사라지는 장애를 `Netfilter` 훅 우선순위 정수(`raw -300` `NOTRACK`→`conntrack -200`→`mangle -150`→`dstnat -100`→`filter 0`→`security +50`→`LOCAL_IN srcnat +100`→`confirm INT_MAX`), 커널 반환값(`NF_DROP`·`NF_STOLEN`·`NF_REPEAT`), `rp_filter` `max(all, iface)` 규칙으로 진단한다. `ip route get`·`nstat -az TcpExtIPReversePathFilter`·`log_martians` 로 Strict(`1`) 대 Loose(`2`) 폐기 카운터를 실측하고 3분 구두 방어와 커리어 발전 메모를 마친 뒤 실습 리소스를 정리해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 폐쇄망 아웃바운드 프록시(Squid·Dante)와 SSL Bump 경계 (G1)**
  - [proxy/04-01](../../../02_os/docs/proxy/04-01.포워드%20프록시·Squid·SSL%20Bump.md) — Squid 캐시·`dstdomain`·`http_access` 첫 일치·`CONNECT`·SSL Bump 부작용
  - [proxy/04-02](../../../02_os/docs/proxy/04-02.SOCKS5%20프록시·Dante.md) — Dante 1.4+ 권한 분리·`client`/`socks` 2단계 규칙·`socks5h://` 원격 DNS
- **2단계 · VPN 과노출·Bastion 횡적 이동 방어와 ZTNA·역방향 터널 (G2)**
  - [identity-access/04-01](../../../02_os/docs/identity-access/04-01.VPN·전용망·ZTNA%20원격%20접근%20통제.md) — VPN L3 과노출·Split/Full-tunnel·NIST SP 800-207 ZTNA·아웃바운드 커넥터
  - [identity-access/05-01](../../../02_os/docs/identity-access/05-01.Bastion·PAM·JIT%20와%20VPC%20망%20분리%20횡적%20이동%20방어.md) — 전용 Management VPC·`ForwardAgent` 위험·PAM·JIT 단명 SSH 인증서
  - [network/07-01](../../../02_os/docs/network/07-01.SSH%20터널링·포트%20포워딩·ProxyJump.md) — RFC 4254 채널·`-L`/`-R`/`-D`·`ProxyJump`(`-W %h:%p`)·`sshd_config` 최소 허용
  - [network/07-02](../../../02_os/docs/network/07-02.NAT%20Traversal과%20역방향%20터널%20아키텍처.md) — CGNAT·`conntrack` 유휴 만료·사전 대기 풀·앱 하트비트·임대 TTL·`fail-closed`
- **3단계 · CT 비노출 ACME DNS-01 자동화와 Netfilter 심화 방어 (G3)**
  - [network/01-06](../../../02_os/docs/network/01-06.ACME·DNS-01·Certificate%20Transparency.md) — ACME 주문 전이·CAA·`DNS-01` CNAME 위임·CT Precertificate·SCT 검증
  - [network/08-01](../../../02_os/docs/network/08-01.Netfilter%20심화.md) — `Martian`·`rp_filter` `max` 규칙·훅 우선순위(`raw -300`~`confirm`)

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 사설 CA·키리스·전자서명 | [network/01-05](../../../02_os/docs/network/01-05.사설%20Root%20CA·신뢰%20저장소%20배포.md) · [network/01-07](../../../02_os/docs/network/01-07.Keyless%20TLS·원격%20서명%20분리와%20TLS%20Exporter.md) · [network/01-08](../../../02_os/docs/network/01-08.전자서명%20비교·키%20길이와%20포스트%20퀀텀%20암호.md) | CT 비노출용 사설 Root CA 신뢰 저장소 배포, 키리스 서명 경계, 서명 알고리즘을 비교할 때 |
| 오버레이 메시·무포트 관리형 | [network/07-03](../../../02_os/docs/network/07-03.오버레이%20네트워크·피어%20탐색과%20신뢰%20정책.md) · [public-cloud/02-02](../../../08_cloud/docs/public-cloud/02-02.GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) | Tailscale·Headscale 오버레이 피어 탐색과 GCP IAP·AWS SSM 무포트 터널 접속을 대조할 때 |
| 명령어 참조 시트 | [curl](../../../02_os/docs/cmd/net/curl.md) · [conntrack](../../../02_os/docs/cmd/net/conntrack.md) · [ss](../../../02_os/docs/cmd/net/ss.md) · [ssh](../../../02_os/docs/cmd/ssh/ssh.md) · [openssl](../../../02_os/docs/cmd/security/openssl.md) | `-x`/`socks5h://`, `conntrack -L`, `ss -tnpo`, `ProxyJump`, `x509` SCT 검증 옵션을 조회할 때 |
| 인접 트랙 경계 | [security-pki-mtls](../security-pki-mtls/goal.md) · [network-edge-gateway](../network-edge-gateway/goal.md) · [network-linux-debug](../network-linux-debug/goal.md) | 사설 2계층 CA·mTLS, L7 인바운드 프록시, L2/L3·신규 서버 ACL 트랙과의 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Squid Config Docs(`acl`·`http_access`·`ssl_bump`) · Dante Docs(`sockd.conf(5)`)
  - RFC 1928·1929(SOCKS5) · RFC 4254(SSH) · OpenSSH `ssh_config(5)`·`sshd_config(5)`
  - NIST SP 800-207(Zero Trust Architecture) · NIST SP 800-53(AC-6·SC-7)
  - RFC 4787·5382·6598(NAT·CGNAT) · RFC 8555(ACME) · RFC 8659·8657(CAA) · RFC 6962
  - Linux Kernel Docs(`ip-sysctl.html`·`nf_conntrack-sysctl.rst`·`netfilter_ipv4.h`)
- **실습 환경·저장소**
  - G1~G3 는 격리 컨테이너·Netns 토폴로지 또는 GCP 단일 VM(`pd-standard`)에서 재현한다. 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 를 지킨다.
  - ACME `DNS-01`·CAA·CT 진단은 스테이징 엔드포인트와 `dig`·`openssl` 실측으로 검증한다.
  - 실습 설정 파일·검증 스크립트는 `k8s-practice-manifest`(`labs/`·`scripts/`, 구현 예정)에 둔다.
- **제외 범위**
  - 사설 2계층 CA·Harbor·`cert-manager`·Istio `STRICT` mTLS 는 [security-pki-mtls](../security-pki-mtls/goal.md) 소관이다.
  - L7 인바운드 프록시·Gateway API 무중단 전환은 [network-edge-gateway](../network-edge-gateway/goal.md) 소관이다.
  - L2/L3·OSPF/BGP·신규 서버 ACL 18랩은 [network-linux-debug](../network-linux-debug/goal.md) 소관이다.



## 공부 방식

아웃바운드 통제와 원격 접근 경계는 정상 통신만 확인하면 오픈 프록시, `ForwardAgent` 탈취, CT 영구 노출, 무로그 패킷 폐기가 그대로 남는다. 이를 막으려고 공격·우회 재현 → 최소 허용 경계 잠금 → 계측·차단율 실증 루프를 돈다.

- 우회 먼저: 비인가 도메인·`169.254.169.254` SSRF 와 `socks5://` DNS 유출을 먼저 재현한다. `ssh -A` 소켓 접근과 비대칭 `rp_filter` 폐기도 함께 깨뜨린다.
- 문법 검증·기본 거부: `squid -k parse`·`sockd -V` 통과 후에만 재기동한다. `http_access deny all`·Dante 명시 `block`·`sshd_config` 최소 허용·`fail-closed` 를 필수로 둔다.
- 관측 근거 고정: `access.log`(`TCP_TUNNEL/200`)와 `conntrack -L`·`ss -tnpo` 출력을 남긴다. `dig TXT`/`CAA`·`openssl x509`·`nstat` 카운터도 함께 기록한다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 포워드 프록시·ZTNA·CT 비노출·Netfilter 판단을 검증한다. 완료 즉시 클라우드 리소스를 `terraform destroy` 한다.



## 진행 상태 정본

- `write/_growth/tracks/network-egress-ztna/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/network-egress-ztna/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
