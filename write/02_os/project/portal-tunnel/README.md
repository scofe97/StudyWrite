---
title: portal-tunnel — 프로젝트 인덱스
tags: [moc, study-index, lab, portal-tunnel, networking, reverse-tunnel, go]
status: draft
source:
  - https://github.com/gosuda/portal-tunnel/tree/129b6de5  # 2026-10-20, v2.6.4+5
related:
  - ../../docs/network/07-02.NAT%20Traversal%EA%B3%BC%20%EC%97%AD%EB%B0%A9%ED%96%A5%20%ED%84%B0%EB%84%90%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md
  - ../../docs/network/04-02.QUIC%C2%B7HTTP3%EC%99%80%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%8B%A4%EC%A4%91%ED%99%94.md
  - ../../docs/network/01-07.Keyless%20TLS%C2%B7%EC%9B%90%EA%B2%A9%20%EC%84%9C%EB%AA%85%20%EB%B6%84%EB%A6%AC%EC%99%80%20TLS%20Exporter.md
  - ../../docs/network/07-03.%EC%98%A4%EB%B2%84%EB%A0%88%EC%9D%B4%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%C2%B7%ED%94%BC%EC%96%B4%20%ED%83%90%EC%83%89%EA%B3%BC%20%EC%8B%A0%EB%A2%B0%20%EC%A0%95%EC%B1%85.md
  - ../../docs/proxy/01-05.L4%20%ED%94%84%EB%A1%9D%EC%8B%9C%EC%99%80%20TLS%20passthrough%C2%B7SNI%C2%B7PROXY%20protocol.md
  - ../../docs/identity-access/02-01.JWT%C2%B7JWS%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%84%9C%EB%AA%85%20%EA%B2%80%EC%A6%9D%C2%B7Replay%20%EB%B0%A9%EC%96%B4.md
  - ../../book/sshm_ssh-mastery/09-01.%ED%8F%AC%ED%8A%B8%20%ED%8F%AC%EC%9B%8C%EB%94%A9%20%E2%80%94%20local%C2%B7remote%C2%B7dynamic%20%EA%B3%BC%20%EB%A6%AC%EB%B2%84%EC%8A%A4%20%ED%84%B0%EB%84%90%EC%9D%98%20%EC%B5%9C%EC%86%8C%20%EB%AA%A8%ED%98%95.md
  - ../../project/network-fundamentals-lab/05-01.%EC%97%B0%EA%B2%B0%EC%9D%80%20%EC%96%91%20%EB%81%9D%EB%A7%8C%EC%9D%98%20%EC%9D%BC%EC%9D%B4%20%EC%95%84%EB%8B%88%EB%8B%A4.md
  - ../../network-keywords.md
  - ../../../01_language/go-keywords.md
  - ../../../10_AI/project/flats/README.md
updated: 2026-12-29
---

# portal-tunnel — 프로젝트 인덱스

---

> Go 기반 오픈소스 역방향 터널 `gosuda/portal-tunnel`(기준 커밋 `129b6de5`, v2.6.4+5)을 로컬에서 직접 빌드·기동·실측하고, macOS 트러블슈팅과 코드 리뷰·기여까지 정리한 프로젝트 인덱스입니다. 일반 프로토콜·암호·프록시 이론은 `docs/` 와 `book/` 정본 문서로 위임합니다.

## 이 폴더는 무엇인가

> 기존 22편에 섞여 있던 일반 이론을 `docs/` 와 `book/` 정본으로 승격하고, 여기에는 로컬 빌드·실측·트러블슈팅·코드 리뷰 7편만 남긴 실습 중심 프로젝트 폴더입니다.

기준 대상은 MIT 라이선스 오픈소스 [gosuda/portal-tunnel](https://github.com/gosuda/portal-tunnel) 의 커밋 `129b6de5`(2026-10-20, v2.6.4 이후 5커밋)입니다.

- **이 폴더가 맡는 것**: 로컬 클론 빌드와 바이너리 기동, 단일 포트 `18443`·역방향 풀·WS/yamux·QUIC 백홀·SNI·MITM 프로브·SIWE/ES256K 토큰·동적 정책 실측, `go test`·e2e 하네스·macOS 루프백/인증서 마찰, 코드 리뷰와 기여 로드맵.
- **위임하는 것**: NAT 매핑·홀펀칭·터널 제품 비교, QUIC·`yamux` 프레임, `http.Hijacker`, WebSocket 프록시, L4 TLS passthrough·SNI, ACME·DNS-01·CT, Keyless TLS·TLS Exporter, 전자서명·PQC, JWT·JWS·Replay 방어, 오버레이 피어 탐색·신뢰 정책 같은 일반 이론은 아래 `docs/`·`book/` 정본으로 연결합니다.

이전 `v2.6.4` 이후 커밋 5개에서 반영된 핵심 변경은 다음 넷입니다.

- `#647`: 임대마다 도는 MITM 백그라운드 프로브 (`02-01` 편)
- `#648`: 같은 시각 서명 descriptor 충돌 거부와 relay 행동 카탈로그 (`03-01` 편)
- `#656`: credential subject 허용 목록과 신원 헤더 제거 (`03-01`·`04-01` 편)
- `#658`: 집 안 서비스 원격 접속 안내 (`04-01` 편)

## 로컬 클론·빌드 진입

> 로컬 환경에서 `relay-server` 와 `portal` 바이너리를 빌드하고 단일 포트 `18443` 으로 최소 역방향 노출을 검증하는 진입 명령입니다.

`relay-server` 는 프런트엔드 정적 웹 산출물을 임베드하므로 `make build-frontend` 를 먼저 실행합니다. 상세 로그와 응답 실측은 [01-01](./01-01.%EB%A1%9C%EC%BB%AC%20%EB%B9%8C%EB%93%9C%C2%B7%EA%B8%B0%EB%8F%99%EA%B3%BC%20%EC%97%AD%EB%B0%A9%ED%96%A5%20%EC%97%B0%EA%B2%B0%20%ED%92%80%20%EC%8B%A4%EC%B8%A1.md)에서 다룹니다.

```bash
# 1. 프런트엔드 및 바이너리 빌드
make build-frontend
GOTOOLCHAIN=go1.27.0 CGO_ENABLED=0 go build -trimpath -o bin/relay-server ./cmd/relay-server
GOTOOLCHAIN=go1.27.0 CGO_ENABLED=0 go build -trimpath -o bin/portal ./cmd/portal-tunnel

# 2. 중계 서버 기동 (단일 포트 18443)
./bin/relay-server --portal-url https://localhost:18443 --identity-path <dir>/relay-certs --discovery=false

# 3. 로컬 백엔드(예: 13000) 노출
./bin/portal expose 13000 --name demo --relays https://localhost:18443 --discovery=false --identity-path <dir>/tunnel-identity.json

# 4. 공개 요청 확인 (자체 서명 개발 인증서)
curl -sk --resolve demo-<주소 40hex 소문자>.localhost:18443:127.0.0.1 https://demo-<주소 40hex 소문자>.localhost:18443/
```

기여·검증 시에는 `make vet`, `make lint`, `make test` 를 통과해야 합니다. macOS 루프백(`127.0.0.2`) bind 실패로 인한 e2e 3건 실패와 `curl` LibreSSL/OpenSSL 의 `*.localhost` 와일드카드 검증 차이는 각각 `04-02` 와 `02-01` 에 실측으로 남겨 두었습니다.

## 노트 목록 (7편)

> 수송 실측(`01-01`~`01-02`), TLS·인증서 마찰(`02-01`), 신원·다중 릴레이(`03-01`), SDK·CLI·테스트(`04-01`~`04-02`), 코드 리뷰(`05-01`)의 7편으로 구성합니다.

| 편 | 문서 | 핵심 실측·주제 | 연결 정본 |
|---|---|---|---|
| `01-01` | [로컬 빌드·기동과 역방향 연결 풀 실측](./01-01.%EB%A1%9C%EC%BB%AC%20%EB%B9%8C%EB%93%9C%C2%B7%EA%B8%B0%EB%8F%99%EA%B3%BC%20%EC%97%AD%EB%B0%A9%ED%96%A5%20%EC%97%B0%EA%B2%B0%20%ED%92%80%20%EC%8B%A4%EC%B8%A1.md) | `make build-frontend`, 단일 포트 `18443` TCP/UDP 리슨, friendly/canonical URL 2종, `ready=1/2` 보충 로그, 첫 바이트 프레이밍·하트비트 | `docs/network/07-02`, `docs/network/04-02`, `go/net-http/03-06`, `sshm 09-01` |
| `01-02` | [보조 캐리어(WS·yamux)·임대 수명주기·QUIC 백홀 실측](./01-02.%EB%B3%B4%EC%A1%B0%20%EC%BA%90%EB%A6%AC%EC%96%B4%28WS%C2%B7yamux%29%C2%B7%EC%9E%84%EB%8C%80%20%EC%88%98%EB%AA%85%EC%A3%BC%EA%B8%B0%C2%B7QUIC%20%EB%B0%B1%ED%99%80%20%EC%8B%A4%EC%B8%A1.md) | WebSocket+`yamux` 전환·스트림 인증, 임대 수명주기·취소 전파, 전용 포트 원시 TCP·QUIC `DATAGRAM`(`UDP_ENABLED`) 실측 | `docs/network/04-02`, `go/net-http/03-06`, `docs/proxy/03-01` |
| `02-01` | [SNI 라우팅·keyless TLS·MITM 프로브·로컬 인증서 마찰](./02-01.SNI%20%EB%9D%BC%EC%9A%B0%ED%8C%85%C2%B7keyless%20TLS%C2%B7MITM%20%ED%94%84%EB%A1%9C%EB%B8%8C%C2%B7%EB%A1%9C%EC%BB%AC%20%EC%9D%B8%EC%A6%9D%EC%84%9C%20%EB%A7%88%EC%B0%B0.md) | SNI 인그레스 분기·`keyless.Client` 로컬 TLS 종단, MITM self-probe(`--ban-mitm`, PR #647), `*.localhost` Go `x509` vs OpenSSL/LibreSSL `curl` 실측, 내장 DNS·ENS 구성 | `docs/proxy/01-05`, `docs/network/01-06`, `docs/network/01-07`, `paw 04-02` |
| `03-01` | [신원 키·SIWE·임대 토큰과 다중 릴레이 정책 실측](./03-01.%EC%8B%A0%EC%9B%90%20%ED%82%A4%C2%B7SIWE%C2%B7%EC%9E%84%EB%8C%80%20%ED%86%A0%ED%81%B0%EA%B3%BC%20%EB%8B%A4%EC%A4%91%20%EB%A6%B4%EB%A0%88%EC%9D%B4%20%EC%A0%95%EC%B1%85%20%EC%8B%A4%EC%B8%A1.md) | `secp256k1` 키·EIP-55 주소, SIWE 12줄 챌린지·ES256K `aud` 분리 토큰 디코딩, 사전 인증 예산·동적 정책, 다중 릴레이·MOLS 격자·IVNP 경계 | `docs/network/01-08`, `docs/identity-access/02-01`, `docs/network/07-03` |
| `04-01` | [Go SDK 임베딩과 CLI·Agent 서비스 운영](./04-01.Go%20SDK%20%EC%9E%84%EB%B2%A0%EB%94%A9%EA%B3%BC%20CLI%C2%B7Agent%20%EC%84%9C%EB%B9%84%EC%8A%A4%20%EC%9A%B4%EC%98%81.md) | `sdk.Expose`·`net.Listener` 임베딩 예제, `bin/portal --help`·`portal expose` 조립 로그, `portal agent` TOML·로컬 제어 API·`systemd`/`launchd` | `go/net-http/03-06`, `flats/03-04` |
| `04-02` | [e2e 하네스·macOS 트러블슈팅과 첫 기여](./04-02.e2e%20%ED%95%98%EB%84%A4%EC%8A%A4%C2%B7macOS%20%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%EA%B3%BC%20%EC%B2%AB%20%EA%B8%B0%EC%97%AC.md) | `make vet`/`lint`/`test`, macOS `go test ./... -count=1` 결과와 e2e 3건 `127.0.0.2` bind 실패·`lo0 alias` 우회, 기여 정책·첫 기여 경로 | `docs/network/03-01`, `docs/network/06-01` |
| `05-01` | [코드 리뷰와 기여 로드맵](./05-01.%EC%BD%94%EB%93%9C%20%EB%A6%AC%EB%B7%B0%EC%99%80%20%EA%B8%B0%EC%97%AC%20%EB%A1%9C%EB%93%9C%EB%A7%B5.md) | 커밋 `129b6de5` 6속성 평가, 불변식 5건(KL-1·CP-3·TR-1·TR-3·CP-4), 의문·가설 6건(E2E-1·OB-1·CP-2·PF-1·TR-2·TR-4), 단계별 기여 로드맵 | `docs/network/01-07`, `docs/network/07-02`, `docs/network/07-03`, `docs/proxy/01-05`, `docs/identity-access/02-01` |

## `docs/`·`book/` 이론 정본 라우팅

> 기존 `portal-tunnel` 에서 분리·승격된 일반 이론 10편과 관련 책·실습 정본의 연결 표입니다.

| 영역 | 정본 문서 | 위임하는 주제 |
|---|---|---|
| 수송·다중화 | [QUIC·HTTP3와 스트림 다중화](../../docs/network/04-02.QUIC%C2%B7HTTP3%EC%99%80%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%8B%A4%EC%A4%91%ED%99%94.md) | half-close, TCP HOL 차단, `yamux` 12B 프레임·윈도, QUIC 독립 스트림·RFC 9221 `DATAGRAM` |
| NAT·터널 | [NAT Traversal과 역방향 터널 아키텍처](../../docs/network/07-02.NAT%20Traversal%EA%B3%BC%20%EC%97%AD%EB%B0%A9%ED%96%A5%20%ED%84%B0%EB%84%90%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98.md) | NAT 유형·유휴 TTL·STUN/TURN/ICE, 역방향 풀·하트비트, 분산 Lease/TTL, 터널 제품 비교 |
| L4·SNI 프록시 | [L4 프록시와 TLS passthrough·SNI·PROXY protocol](../../docs/proxy/01-05.L4%20%ED%94%84%EB%A1%9D%EC%8B%9C%EC%99%80%20TLS%20passthrough%C2%B7SNI%C2%B7PROXY%20protocol.md) | 복호화 없는 `ClientHello` SNI peek·버퍼링·Slowloris 슬롯 예산·PROXY protocol |
| Go 업그레이드 | [HTTP Hijacker와 프로토콜 업그레이드](../../../01_language/docs/go/net-http/03-06.HTTP%20Hijacker%EC%99%80%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C.md) | Go `http.Hijacker`·`bufio.ReadWriter` 잔여 버퍼·`Server.Shutdown` 비추적 |
| WebSocket 프록시 | [WebSocket 프록시와 Upgrade·Connection 전달](../../docs/proxy/03-01.WebSocket%20%ED%94%84%EB%A1%9D%EC%8B%9C%EC%99%80%20Upgrade%C2%B7Connection%20%EC%A0%84%EB%8B%AC.md) | HTTP `101` Upgrade·홉별 헤더 전달·프록시 터널링 |
| ACME·CT | [ACME·DNS-01·Certificate Transparency](../../docs/network/01-06.ACME%C2%B7DNS-01%C2%B7Certificate%20Transparency.md) | RFC 8555 ACME 상태 머신, DNS-01 와일드카드, RFC 6962 CT 로그 |
| Keyless TLS | [Keyless TLS·원격 서명 분리와 TLS Exporter](../../docs/network/01-07.Keyless%20TLS%C2%B7%EC%9B%90%EA%B2%A9%20%EC%84%9C%EB%AA%85%20%EB%B6%84%EB%A6%AC%EC%99%80%20TLS%20Exporter.md) | 서명 키/세션 키 분리, `CertificateVerify`·transcript binding, TLS Exporter·MITM 탐지 한계 |
| 전자서명·PQC | [전자서명 비교·키 길이와 포스트 퀀텀 암호](../../docs/network/01-08.%EC%A0%84%EC%9E%90%EC%84%9C%EB%AA%85%20%EB%B9%84%EA%B5%90%C2%B7%ED%82%A4%20%EA%B8%B8%EC%9D%B4%EC%99%80%20%ED%8F%AC%EC%8A%A4%ED%8A%B8%20%ED%80%80%ED%85%80%20%EC%95%94%ED%98%B8.md) | RSA vs ECDSA(`secp256k1`) vs Ed25519, 보안 비트 대비 키 길이, PQC |
| JWT·Replay 방어 | [JWT·JWS 구조와 서명 검증·Replay 방어](../../docs/identity-access/02-01.JWT%C2%B7JWS%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EC%84%9C%EB%AA%85%20%EA%B2%80%EC%A6%9D%C2%B7Replay%20%EB%B0%A9%EC%96%B4.md) | RFC 7515/7519, ES256K, `alg` 혼동, 2단계 챌린지·nonce/replay 방어, Capability 토큰 |
| 오버레이·신뢰 | [오버레이 네트워크·피어 탐색과 신뢰 정책](../../docs/network/07-03.%EC%98%A4%EB%B2%84%EB%A0%88%EC%9D%B4%20%EB%84%A4%ED%8A%B8%EC%9B%8C%ED%81%AC%C2%B7%ED%94%BC%EC%96%B4%20%ED%83%90%EC%83%89%EA%B3%BC%20%EC%8B%A0%EB%A2%B0%20%EC%A0%95%EC%B1%85.md) | 부트스트랩·signed descriptor·충돌 방어·P2C·Sybil/Eclipse·사전 인증 예산 |
| SSH 리버스 터널 | [포트 포워딩 — local·remote·dynamic 과 리버스 터널의 최소 모형](../../book/sshm_ssh-mastery/09-01.%ED%8F%AC%ED%8A%B8%20%ED%8F%AC%EC%9B%8C%EB%94%A9%20%E2%80%94%20local%C2%B7remote%C2%B7dynamic%20%EA%B3%BC%20%EB%A6%AC%EB%B2%84%EC%8A%A4%20%ED%84%B0%EB%84%90%EC%9D%98%20%EC%B5%9C%EC%86%8C%20%EB%AA%A8%ED%98%95.md) | 단일 `ssh -R` 연결과 다중 연결 풀 비교 |
| 중간 장비·NAT 실습 | [연결은 양 끝만의 일이 아니다](../../project/network-fundamentals-lab/05-01.%EC%97%B0%EA%B2%B0%EC%9D%80%20%EC%96%91%20%EB%81%9D%EB%A7%8C%EC%9D%98%20%EC%9D%BC%EC%9D%B4%20%EC%95%84%EB%8B%88%EB%8B%A4.md) | NAT·방화벽 conntrack 상태 추적 실습 |
| TLS 핸드셰이크 분석 | [인증서와 두 서명 (paw 04-02)](../../book/paw_packet-analysis-wireshark/04-02.%EC%9D%B8%EC%A6%9D%EC%84%9C%EC%99%80%20%EB%91%90%20%EC%84%9C%EB%AA%85.md) | 패킷 캡처 관점의 TLS 인증서 체인·서명 검증 |

## 맡지 않는 것·작성 규약

> 이 폴더에 일반 이론 설명이나 비공개 실측 자산을 두지 않기 위한 경계와 작성 규약입니다.

- **맡지 않는 것**: 언어·구현 중립 네트워크·암호·프록시 원리(정본 `docs/` 로 위임), `flats` 어댑터 내부 설계([flats 시리즈](../../../10_AI/project/flats/README.md) 담당), 공인 DNS-01 실도메인·ENS 온체인처럼 로컬에서 재현 불가능한 절차의 추정 결과.
- **작성 규약**: 모든 신규 도식은 `_assets/[번호].[이름].svg` 와 `_assets/_gen/gen-[번호].[이름].py` 로 관리하며, 본문은 실측 로그·코드 근거·미실측 경계를 구분해 기록합니다. 공개 저장소이므로 로컬 사용자 경로·회사 정보·실제 키를 절대 남기지 않고 마스킹하거나 임시 개발 키만 사용합니다.
- **관련 로드맵**: [네트워크 로드맵](../../network-keywords.md) · [Go 로드맵](../../../01_language/go-keywords.md)
