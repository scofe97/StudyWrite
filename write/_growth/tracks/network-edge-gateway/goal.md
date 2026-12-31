# L7 프록시·Gateway 전환

> [상위 방향](../../goal.md)(변하지 않는 근본)을 L7 리버스 프록시 5xx 진단·속도 제한·인증 위임·Gateway API 무중단 전환과 CDN 오리진 보호에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/network-edge-gateway/` 으로 이동



## 최종 목표

- Nginx·HAProxy·Envoy 의 `502`·`503`·`504` 로그·응답 플래그, 유휴 기한 불변식, 응답 버퍼링 배압 경계를 설명한다.
- 속도 제한(`429`·예외 경로), `OAuth2 Proxy`·OIDC 경계, `Request Smuggling` 차단을 설정한다. 이어서 `ingress-nginx` 를 Gateway API 로 무중단 전환한다.
- Gateway 이중 평면 메트릭·프록시 3종 exporter·CDN 오리진 보호 경보를 구축한다. 장애 증상을 1분 안에 계층 분리해 3분 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **간헐 `502`·헤더 버퍼 `502`·스트리밍 워커 고갈 RCA**: Nginx·HAProxy·Envoy 앞단에서 세 장애를 재현한다. 유휴 기한 역전(`proxy_idle > backend_idle`)으로 터지는 간헐적 `502`(Envoy `503 UC`·HAProxy `SH`), 대형 SSO·JWT 쿠키 헤더로 터지는 `upstream sent too big header` `502` 와 `proxy_busy_buffers_size <= (N-1)*B` 불변식 위반에 따른 기동 실패, SSE·스트리밍에 `proxy_buffering off` 전역 적용 시 느린 클라이언트가 백엔드 워커를 고갈시키는 배압 장애다. 3제품 로그·응답 플래그(Nginx `$upstream_addr`·`$upstream_status`·`$request_id`, Envoy `%RESPONSE_FLAGS%`(`UF`·`UC`·`UH`·`UT`·`UPE`)·`%RESPONSE_CODE_DETAILS%`, HAProxy `%tsc`(`SC`·`SH`·`sH`·`PH`))로 1분 내 반환 주체와 실패 계층을 분리한다. `proxy_idle < backend_idle` 계단식 불변식, 대상 `location` 한정 버퍼 세트 상향, 스트리밍 경로 한정 `proxy_buffering off`(`X-Accel-Buffering: no`) 가드레일을 적용한다. 교정 후 부하 재측정에서 간헐 `502` `0건`과 느린 수신 시 일반 API 워커 점유 유지(`proxy_buffering on` 대 `off` 대조)를 실측하고 3분 구두 방어한다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | **Rate Limit 헬스체크 연쇄 차단과 인증 위임·스머글링 방어**: 트래픽 스파이크 방어용 Rate Limit 을 루트 `/` 에 일률 적용해 Nginx 기본 `503` 과 예외 경로 누락으로 `/healthz`·`/readyz`·메트릭까지 차단되는 연쇄 장애를 재현한다. Nginx `limit_req`(`map` 빈 키 예외·`limit_req_status 429`·`burst`·`nodelay`·`add_header Retry-After ... always`·`limit_req_dry_run`), HAProxy `stick-table`, Envoy 로컬·전역 RLS(`fail-open` 기본 `timeout 20ms` 대 `fail-closed` 경계)로 정상·헬스 트래픽 보호율을 계측한다. `OAuth2 Proxy`(`auth_request`·`proxy_pass_request_body off`·`--set-xauthrequest`)와 OIDC `Authorization Code + PKCE(S256)`·`state`·`nonce`·Refresh 회전 경계를 구성한다. 앞단에서 외부 `X-Forwarded-For`·`X-Auth-Request-User` 스푸핑 제거(`set_real_ip_from` 신뢰 홉 고정)와 HTTP Request Smuggling(`CL`+`TE` 동시 수신 `400` 거부·`/public/..;/admin` 및 말미 `;x` 경로 정규화 우회) 차단을 테스트로 검증한다. 스파이크 중 헬스체크·메트릭 통과율 `100%` 와 스푸핑·스머글링 차단율 `100%` 를 실측하고 3분 구두 방어한다. |
| **G3** | 3주차 전반 (+16d) | - | **`ingress-nginx` → Gateway API 무중단 병행 LB 5단계 전환**: `ingress-nginx` 은퇴(2026-03) 대응 시나리오로 핵심 어노테이션 9종·정규식 `rewrite-target`·`auth-url`/`auth-response-headers`·`proxy-body-size`·`whitelist-source-range` 를 Kubernetes Gateway API(`Gateway`·`HTTPRoute`, Envoy Gateway 또는 Istio·NGF)로 매핑한다. `kubectl get ingress -A -o json | jq` 집계와 `ingress2gateway print --providers=ingress-nginx --emitter=standard` 초안 생성 뒤 누락 항목(`ReplacePrefixMatch` 대 `uriRegexRewrite`·`ext-authz` 헤더 전달·`RequestAuthentication` `presence: REQUIRED`·`remoteIpBlocks`+`numTrustedProxies`·`max_request_bytes`)을 수동 보완하고 `VirtualService`·`HTTPRoute` 혼용을 금지한다. 온프레미스 병행 LB 구성 시 같은 MetalLB `IPAddressPool` 에 `L2Advertisement` 와 `BGPAdvertisement` 이중 광고를 금지하고 별도 신규 VIP 를 확보한다. 5단계(집계 → 병행 배포 → `curl --resolve` 사전 검증 → DNS TTL 단축·가중치 `5%→25%→50%→100%` 컷오버와 즉시 롤백 리허설 → 구 VIP 잔여 요청 `0건` 확인 후 철거)를 완주해 전환 중 부하 요청 `5xx` `0건`을 실측하고 3분 구두 방어한다. |
| **G4** | 3주차 후반 (+21d) | - | **Gateway 데이터플레인 관측·CDN 오리진 보호와 3분 방어**: 컨트롤플레인 조건(`Gateway` `Programmed`/`Accepted`, `HTTPRoute` `Accepted`/`ResolvedRefs`/`PartiallyInvalid`)과 데이터플레인 메트릭(Envoy Gateway `:19001/stats/prometheus` `PodMonitor`, Istio `:15090`/`:15020`, `envoy_cluster_manager_cds_update_rejected`·`lds_update_rejected` 분리 경보)을 구축한다. Nginx·Envoy·HAProxy exporter(`stub_status` 8지표 `_total` 함정·로그 보완·`PROMEX` 평균 지연 한계), TLS 만료 3중 방어(`cert-manager :9402` `condition="True"`·프록시 잔여일·Blackbox), 고카디널리티 억제(`stats_overflow`·`addRoutersLabels: false`)를 검증한다. CDN 계층 캐시(`Tiered Cache`·`Origin Shield`·`Request Collapsing`), 오리진 직접 우회 차단(전용 CA `mTLS` `Authenticated Origin Pulls`·`set_real_ip_from` `CF-Connecting-IP` 복원), `Vary` 정규화·`CDN-Cache-Control`·`Surrogate-Key` Soft Purge 대 Hard Purge 경계를 정리한다. 오류 라우트·만료 임박 인증서 경보 발화와 오리진 직접 접속 차단을 실증한 뒤 3분 구두 방어와 커리어 발전 메모를 마치고 실습 리소스를 정리해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 5xx 진단·Keepalive 불변식·응답 버퍼링 (G1)**
  - [proxy/00-02](../../../02_os/docs/proxy/00-02.프록시%20502·503·504%20로그·응답%20플래그%20진단%20시트.md) — Nginx·Envoy·HAProxy `502`·`503`·`504` 로그·응답 플래그 진단 시트
  - [proxy/01-07](../../../02_os/docs/proxy/01-07.upstream%20keepalive·http-reuse·idle%20timeout.md) — 업스트림 연결 풀·`proxy_idle < backend_idle` 유휴 기한 불변식·재시도 조건
  - [proxy/01-12](../../../02_os/docs/proxy/01-12.proxy_buffer_size·proxy_buffering·응답%20버퍼링.md) — `proxy_buffer_size` `502`·버퍼 기동 불변식·스트리밍 배압 경계
- **2단계 · 속도 제한·인증 위임·OIDC·HTTP 파싱 경계 (G2)**
  - [proxy/01-09](../../../02_os/docs/proxy/01-09.분산%20속도%20제한과%20429·limit_req·stick-table.md) — 예외 분리·Nginx `limit_req` `429`·HAProxy `stick-table`·Envoy RLS
  - [proxy/01-10](../../../02_os/docs/proxy/01-10.인증%20위임·OAuth2%20Proxy·API%20Gateway.md) — PEP·PDP 분리·Nginx `auth_request`·`OAuth2 Proxy`·Envoy `ext_authz`
  - [identity-access/02-02](../../../02_os/docs/identity-access/02-02.OAuth%202.0·OIDC%20인가%20흐름과%20토큰%20경계.md) — `PKCE(S256)`·`state`·`nonce`·ID/Access/Refresh 토큰 경계
  - [network/04-01](../../../02_os/docs/network/04-01.HTTP%20파싱%20경계·Request%20Smuggling·h2c%20DoS.md) — `CL.TE`·`TE.CL` 스머글링·경로 정규화 우회(`;x`·`..;`)·`h2c` DoS 판별
- **3단계 · `ingress-nginx` → Gateway API 무중단 전환 (G3)**
  - [kubernetes/networking/03-01](../../../08_cloud/docs/kubernetes/networking/03-01.Ingress·Istio·Gateway%20API%20전환.md) — API 선택·어노테이션 9종 매핑·`ingress2gateway`·MetalLB 병행 LB 5단계 컷오버
- **4단계 · Gateway 데이터플레인 관측·프록시 메트릭·CDN 보호 (G4)**
  - [kubernetes/networking/03-02](../../../08_cloud/docs/kubernetes/networking/03-02.Gateway%20API%20데이터플레인%20관측·메트릭.md) — 5대 구현체 메트릭·xDS 거부·TLS 3중 방어·카디널리티 억제
  - [exporters/03-01](../../../06_observability/docs/exporters/03-01.프록시%20메트릭·Nginx·Envoy·HAProxy%20exporter.md) — Nginx `stub_status` 한계·Envoy 원시 통계·HAProxy `PROMEX` 경보 설계
  - [proxy/05-01](../../../02_os/docs/proxy/05-01.CDN%20아키텍처와%20오리진%20보호·캐시%20무효화.md) — Tiered Cache·Origin Shield·mTLS Origin Pull·Soft Purge

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 앞단 프록시·헤더·타임아웃 | [proxy/00-01](../../../02_os/docs/proxy/00-01.HAProxy%20구조와%20앞단%20프록시%20장애%20진단.md) · [proxy/01-01](../../../02_os/docs/proxy/01-01.proxy_set_header·option%20forwardfor.md) · [proxy/01-02](../../../02_os/docs/proxy/01-02.proxy_read_timeout·client_max_body_size·timeout%20server.md) · [proxy/01-11](../../../02_os/docs/proxy/01-11.Server%20헤더%20제거·동적%20모듈%20ABI·error_page.md) | `proxy_set_header` 상속 단절, `504`·`413` 타임아웃 경계, `494`·`error_page` 처리를 보강할 때 |
| L4·분산·WebSocket·HTTP/3 | [proxy/01-05](../../../02_os/docs/proxy/01-05.L4%20프록시와%20TLS%20passthrough·SNI·PROXY%20protocol.md) · [proxy/01-08](../../../02_os/docs/proxy/01-08.부하%20분산%20알고리즘과%20L4%20선택%20기준.md) · [proxy/03-01](../../../02_os/docs/proxy/03-01.WebSocket%20프록시와%20Upgrade·Connection%20전달.md) · [network/04-02](../../../02_os/docs/network/04-02.QUIC·HTTP3와%20스트림%20다중화.md) | L4 TLS 패스스루·PROXY protocol, 부하분산 편중, WebSocket `Upgrade`, HTTP/3 다중화를 비교할 때 |
| JWT 서명·Replay 방어 | [identity-access/02-01](../../../02_os/docs/identity-access/02-01.JWT·JWS%20구조와%20서명%20검증·Replay%20방어.md) | JWKS 키 회전·`alg` 고정·토큰 Replay 차단 세부를 점검할 때 |
| 명령어 참조 시트 | [curl](../../../02_os/docs/cmd/net/curl.md) | `--resolve` SNI 지정, 헤더·응답 코드·리다이렉트 실측 옵션을 조회할 때 |
| 인접 트랙 경계 | [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) · [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) · [network-linux-debug](../network-linux-debug/goal.md) · [k8s-ops-advanced](../k8s-ops-advanced/goal.md) · [network-egress-ztna](../network-egress-ztna/goal.md) | Istio 메시·L2/L3 패킷·Cilium·아웃바운드 프록시 트랙과의 역할 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - RFC 9110·9111·9112(HTTP 의미론·캐싱·프레이밍) · RFC 6585(`429`)
  - RFC 6749·7636·9700(OAuth 2.0·PKCE) · OIDC Core 1.0
  - Nginx Docs(`upstream`·`proxy`·`limit_req`·`auth_request`·`stub_status`)
  - HAProxy 2.8 Docs(`stick-table`·`%tsc`·`PROMEX`)
  - Envoy v1.40.0 Docs(`RESPONSE_FLAGS`·`ext_authz`·`ratelimit`·`stats`)
  - Gateway API v1.7.0 · `ingress2gateway` v1.2.0 · Envoy Gateway · NGF · MetalLB Docs
- **실습 환경·저장소**
  - G1·G2 는 로컬 컨테이너 토폴로지 또는 GCP 단일 테스트 VM 으로 재현한다.
  - G3·G4 는 GCP `k8s-cluster` 3VM(`pd-standard`)에서 병행 전환과 관측 경보를 검증한다. 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 원칙을 지킨다.
  - 실습 설정·전환 매니페스트·부하 스크립트는 `k8s-practice-manifest`(`labs/`·`platform/`, 구현 예정)에 둔다.
- **제외 범위**
  - Istio 기본 `VirtualService`·`ext_authz` 구축은 [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) 소관이다.
  - Istio L7 `AuthorizationPolicy`(`dry-run`)·`Sidecar` xDS 튜닝은 [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) 소관이다.
  - L2/L3·`conntrack` 패킷 진단은 [network-linux-debug](../network-linux-debug/goal.md) 소관이다.
  - Cilium `CiliumEnvoyConfig` 와 eBPF 데이터패스는 [k8s-ops-advanced](../k8s-ops-advanced/goal.md) 소관이다.
  - 포워드 프록시(Squid·Dante)와 ZTNA 아웃바운드 경계는 [network-egress-ztna](../network-egress-ztna/goal.md) 로 분리한다.



## 공부 방식

설정 옵션만 외우면 다단 프록시 장애에서 `502`·`503`·`429` 반환 주체와 설정 거부 지점을 놓친다. 이를 막으려고 고장 재현 → 로그·플래그 계층 분리 → 불변식 교정·재실측 루프를 돈다.

- 고장 먼저: 유휴 기한 역전, 대용량 헤더 초과, 예외 없는 Rate Limit, 누락 어노테이션 전환을 먼저 깨뜨려 실패 신호를 채집한다.
- 3제품 교차 판독: 같은 실패를 Nginx·HAProxy·Envoy 세 로그와 응답 플래그로 대조해 1분 진단 표를 몸에 익힌다.
- 정량 합격선 확인: 간헐 `502` `0건`, 헬스체크 통과율 `100%`, 컷오버 중 `5xx` `0건`, 경보 발화를 수치로 남긴다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 RCA·무중단 컷오버·오리진 보호 경계를 검증한다. 완료 즉시 클라우드 리소스를 `terraform destroy` 한다.



## 진행 상태 정본

- `write/_growth/tracks/network-edge-gateway/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/network-edge-gateway/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
