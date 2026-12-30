# K8s 제로트러스트·복원력

> [상위 방향](../../goal.md)(본질 기반 적용)을 동적 시크릿·Istio 제로트러스트·용량·카오스 검증과 Go 운영 도구 개발에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-resilience-mesh/` 으로 이동



## 최종 목표

- OpenBao·Vault Raft HA, Kubernetes Auth, 동적 DB 리스 회전 원리를 설명한다. PKI 엔진과 Istio 플러그인 CA 연계 경계를 짚는다.
- Istio `AuthorizationPolicy` 기본 거부·`dry-run` 전환과 `Sidecar` 스코프 튜닝을 구현한다. `istiod` 리비전 카나리 업그레이드와 서킷 브레이커를 검증한다.
- k6 Open-loop 포화 곡선과 HPA 스케일업 지연 계측으로 용량 여유분을 산정한다. Chaos Mesh `Workflow`·`StatusCheck` 가드레일로 GameDay 를 실행한다.
- Go `controller-runtime` Custom Operator(`envtest` 통합 테스트)와 진단·복구 CLI 를 구현한다. Chaos 주입 시 MTTR 단축을 실측한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 (+5d) | - | 연속 착수는 선행 트랙 완주 시 `destroy` 를 유예하고 `auto-stop` 으로 유지·인계한 경우에만 적용한다. 이때 GCP `k8s-cluster` 를 일반망(`enable_airgap=false`)으로 복귀시키고 임시 리소스를 정리해 이어받는다. 휴지기 `destroy` 뒤 단독 착수하면 `terraform apply` 와 `k8s-practice-manifest` 부트스트랩(`scripts/`·App-of-Apps)을 재적용한다. 이어서 사설 루트/중간 CA 재발급(또는 보관 키 복원)과 Harbor 재구축·내부 Helm OCI 차트 재발행까지 복원한다. `openbao-helm` 기본 호스트 `required` `podAntiAffinity`(노드당 1파드)를 충족하려 `worker_count = 3`(`terraform apply`·`kubeadm join`)으로 확장한다. 확장 상태에서 OpenBao(또는 Vault CE, BUSL 배경 포함) 3-Pod Raft HA 를 `pd-standard` PVC 로 분산 배포한다. Seal·Unseal, Raft Snapshot 백업·복원, 워커 1대 격리·중지 기반 리더 재선출·페일오버를 실측하고 노드를 복귀시킨다. 3워커 확장 상태에서 Kubernetes Auth 와 PostgreSQL 동적 계정 임대/만료 회수·`lease revoke` 무중단 재연결을 마친다. PKI 중간 CA(`intermediate/generate/exported` 로 `ca-key.pem` 추출)를 Istio `cacerts` 플러그인 CA 로 연동하고 Audit 디바이스도 검증한다. G1 마지막에 Raft peer 제거와 단일 인스턴스(`server.ha.replicas: 1`)로 전환한다. 이때 `server.ha.disruptionBudget.enabled: false` 도 병기한다. replicas 1 의 PDB 가 `maxUnavailable: 0` 으로 drain 을 막기 때문이다. 워커 축소 직전 `kubectl drain`·`delete node` 를 마치고 재스케줄 뒤 Unseal 을 확인한다. 이어서 기본 워커 수로 축소해 G2 이후 단계에서도 OpenBao 가 정상 동작함을 확인한다. |
| **G2** | 2주차 전반 (+10d) | - | 기존 `STRICT` mTLS 네임스페이스의 `allow-nothing` 과 `ALLOW` 후보 정책에 `istio.io/dry-run: "true"` 를 먼저 붙인다. Envoy RBAC 그림자 거부 로그(`shadow denied`)·메트릭으로 정상 호출 경로를 식별·보완한다. 필수 `ALLOW` 정책을 강제 모드로 전환한 뒤 마지막에 `allow-nothing` 을 강제 적용해 무중단 전환을 검증한다. `Sidecar` CRD(`egress.hosts`)와 `exportTo` 적용 전후 `istioctl pc endpoints` 수·Envoy 메모리·`pilot_xds_pushes` 를 정량 비교한다. 두 리비전의 `istiod` 를 병행 기동해 `istioctl tag` 로 무중단 카나리 업그레이드와 롤백을 검증한다. `connectionPool` 상한 초과(`UO`), 2홉 Fault Injection(`FI`)·Outlier Detection 퇴출(`UH`), 업스트림 TCP·TLS 연결 실패(`UF`)를 분리 실측한다. 단일 홉 `fault.abort` 주입(`FI`)은 업스트림에 닿지 않아 퇴출을 유발하지 않음도 대조 확인한다. |
| **G3** | 2주차 후반~3주차 전반 (+16d) | - | k6 Open-loop(`ramping-arrival-rate`) Breakpoint·Spike 시나리오로 앱·Envoy·DB 커넥션 풀의 포화점(Knee)을 도출한다. 급증 트래픽에서 HPA 스케일업 지연(메트릭 수집·스케줄·앱 Ready·워밍업) 구간의 p99 와 5xx 를 계측한다. 실측치로 Headroom·PDB·`maxSurge` 용량 기준표를 작성한다. `Chaos Mesh` 를 설치하고 격리 네임스페이스에서 `PodChaos`·`NetworkChaos`·`StressChaos`·`HTTPChaos` 를 주입한다. `Workflow` 와 `HTTP` 타입 `StatusCheck`(`v2.8.10+`, Prometheus `criteria.expression` 으로 SLO 임계 초과 시 자동 중단) GameDay 리허설을 완주한다. |
| **G4** | 3주차 후반 (+21d) | - | Go `controller-runtime`(Kubebuilder)으로 워크로드 보호 가드레일 Custom Operator(CRD·Reconciler·Finalizer·Status Condition)를 구현한다. `envtest` 단위·통합 테스트를 작성해 CI 게이트에 연결한다. 장애 시 K8s Events·Pod 상태·`istioctl pc`·Envoy `RESPONSE_FLAGS`·소켓 상태를 수집하고 `--dry-run` 기본 멱등 Runbook 을 실행하는 Go 진단·복구 CLI 를 개발한다. G3 의 Chaos Mesh 장애를 재주입해 수작업 대비 CLI·Operator 적용 후 MTTR 단축을 실측한다. 전 구간 결과를 3분 구두 방어로 마감한다. 후속 연속 트랙이 있으면 `auto-stop` 상태로 인계한다. 휴지기에는 먼저 Argo CD 루트(App-of-Apps) `selfHeal`·자동 동기화를 중지해 재생성을 막는다. 이어서 워크로드와 동적 PVC 를 삭제한다. GCE 디스크 잔존 `0`건을 확인한 뒤 `terraform destroy` 해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 동적 시크릿·PKI·Istio 플러그인 CA (G1)**
  - [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) — OpenBao·ESO 연동과 GitOps 시크릿 관리 4패턴 비교
  - [secrets/01-03](../../../07_devops/docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) — 암호화 키 수명주기와 회전·폐기 정책
  - [distributed/01-01](../../../05_data/docs/distributed/01-01.합의%20알고리즘%20—%20Raft·Paxos·리더%20선출과%20쿼럼.md) — OpenBao·Vault Integrated Storage(Raft) 리더 선출과 쿼럼
  - [audit/01-01](../../../06_observability/docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 시크릿 접근 감사 로그 수집과 보존 경계
  - `07_devops/docs/secrets/01-04` (작성 예정) — Vault·OpenBao 동적 시크릿·PKI
- **2단계 · Istio Zero Trust L7·xDS 튜닝·리비전 카나리 (G2)**
  - [istio/05-01](../../../08_cloud/docs/istio/05-01.PeerAuthentication·mTLS%20전환과%20진단.md) — `STRICT` mTLS 신원 검증과 핸드셰이크 진단
  - [istio/05-02](../../../08_cloud/docs/istio/05-02.AuthorizationPolicy·L7%20인가와%20평가%20순서.md) — `allow-nothing`·`dry-run`·`CUSTOM`/`DENY`/`ALLOW` 평가 순서
  - [istio/02-01](../../../08_cloud/docs/istio/02-01.xDS%20동기화%20프로토콜.md) — `istiod` 설정 변환과 Envoy xDS ACK·NACK 동기화
  - [istio/03-03](../../../08_cloud/docs/istio/03-03.장애%20주입·서킷%20브레이커%20검증.md) — 2홉 장애 주입·Outlier Detection·`RESPONSE_FLAGS` 실증
  - [istio-in-action/11-01](../../../08_cloud/book/istio-in-action/11-01.컨트롤%20플레인의%20성능은%20낡은%20설정의%20수명이다.md) — `Sidecar` 스코프 제한과 xDS 푸시 부하 튜닝
  - `08_cloud/docs/istio/02-02` (작성 예정) — `Sidecar` 스코프·리비전 카나리
- **3단계 · 동적 용량 검증과 Chaos Mesh GameDay (G3)**
  - [performance/01-01](../../../02_os/docs/performance/01-01.Coordinated%20Omission과%20꼬리%20지연%20측정.md) — Open-loop 부하 생성과 꼬리 지연(p99) 왜곡 방지
  - [gitops/01-07](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) — k6 `ramping-arrival-rate` 스크립트와 Thresholds 설계
  - [kubernetes/operations/01-04](../../../08_cloud/docs/kubernetes/operations/01-04.클러스터%20사양%20산정.md) — 정적 `Allocatable` 산정과 용량 기준선
  - [kubernetes/workloads/03-01](../../../08_cloud/docs/kubernetes/workloads/03-01.HorizontalPodAutoscaler·수평%20확장과%20VPA%20경계.md) — HPA 스케일업 지연·안정화 윈도와 VPA 경계
  - [chaos-mesh/01-01](../../../08_cloud/docs/chaos-mesh/01-01.Chaos%20Mesh%20아키텍처·장애%20주입·가드레일.md) — Chaos Mesh CRD 5종·`Workflow`·`StatusCheck` 자동 중단
  - [foundations/01-03](../../../06_observability/docs/foundations/01-03.SLO와%20알림%20—%20Error%20Budget,%20Burn%20Rate.md) — Multi-Window Burn-Rate 경보 설계(실습: GameDay 중단 기준 설계에 적용)
  - `08_cloud/docs/kubernetes/operations/01-06` (작성 예정) — 동적 용량·포화 곡선
- **4단계 · Go Operator·`envtest` 와 결정적 진단·복구 CLI (G4)**
  - [kubernetes/architecture/03-01](../../../08_cloud/docs/kubernetes/architecture/03-01.컨트롤%20루프·SSA·Kubebuilder%20Operator%20패턴.md) — Kubebuilder 컨트롤 루프·Finalizer·`Status` 조건·SSA
  - [kubernetes/api/04-01](../../../08_cloud/docs/kubernetes/api/04-01.List-Watch·Informer·resourceVersion과%20410%20Gone.md) — `Informer` 캐시와 멱등 Reconcile 경계
  - [incident-management/01-02](../../../06_observability/docs/incident-management/01-02.런북.md) — 결정적 진단 절차와 안전 Runbook 실행 조건
  - [platform/03-01](../../../07_devops/docs/platform/03-01.API·Event%20기반%20운영%20자동화%20패턴.md) — 멱등 실행·`--dry-run`·폭발 반경 제한 안전장치
  - `08_cloud/docs/kubernetes/architecture/03-02` (작성 예정) — `envtest`·운영 CLI 설계

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 자격증명 무중단 교체 | [secrets/02-01](../../../07_devops/docs/secrets/02-01.운영%20자격증명%20일괄%20교체%20절차.md) | 동적 시크릿 회전과 정적 계정 일괄 교체 절차를 비교할 때 |
| Istio 보안·진단 심화 | [istio-in-action/09-01](../../../08_cloud/book/istio-in-action/09-01.거의%20안전한%20기본값을%20닫아%20가는%20순서.md) · [istio-in-action/10-01](../../../08_cloud/book/istio-in-action/10-01.프록시는%20다%20알고%20있고%20사람은%20못%20읽는다.md) · [istio/06-01](../../../08_cloud/docs/istio/06-01.Envoy%20L7%20메트릭·Spring%20Boot%20Actuator%20통합%20관측.md) · [istio/06-03](../../../08_cloud/docs/istio/06-03.Kiali%20토폴로지·설정%20검증.md) | `dry-run` 차단 원인·Envoy 프록시 설정과 L7 메트릭·Kiali 설정 검증을 대조할 때 |
| 용량 모델·커넥션 풀·KEDA | [systems-performance/02-03](../../../02_os/book/systems-performance/02-03.방법론%20—%20모델링·용량계획·통계·시각화.md) · [connection-pool/01-04](../../../05_data/docs/connection-pool/01-04.커넥션%20풀%20고갈%20진단과%20타임아웃·풀러%20경계.md) · [keda/01-01](../../../08_cloud/docs/keda/01-01.KEDA%20아키텍처·ScaledObject·Scale-to-Zero.md) | 부하 포화점이 앱 CPU 가 아니라 DB 커넥션 풀에 먼저 걸리거나 이벤트 확장을 비교할 때 |
| 진단 루틴·포스트모템 | [kubernetes/operations/03-01](../../../08_cloud/docs/kubernetes/operations/03-01.모니터링%20개요·트러블슈팅%20루틴.md) · [kubernetes/operations/03-03](../../../08_cloud/docs/kubernetes/operations/03-03.kubectl%20debug·ephemeral%20container·볼륨%20attach%20장애%20진단.md) · [incident-management/01-03](../../../06_observability/docs/incident-management/01-03.포스트모템.md) | 진단 CLI 수집 항목 우선순위를 정하거나 GameDay 결과를 회고 문서로 정리할 때 |
| 선행·인접 트랙 경계 | [security-pki-mtls](../security-pki-mtls/goal.md) · [observability-slo](../observability-slo/goal.md) · [k8s-ops-advanced](../k8s-ops-advanced/goal.md) · [k8s-multicluster-control](../k8s-multicluster-control/goal.md) · [cicd-idp-platform](../cicd-idp-platform/goal.md) | 인계·재적용할 `STRICT` mTLS·Prometheus/Grafana 기반과 기존 트랙의 제외 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - OpenBao·HashiCorp Vault Docs (Raft·K8s Auth·Dynamic DB·PKI·Audit)
  - Istio Docs (`AuthorizationPolicy` Dry-Run·`Sidecar`·`istioctl tag`·`cacerts`)
  - Grafana k6 Docs (`ramping-arrival-rate`) · Chaos Mesh Docs (`Workflow`·`StatusCheck`)
  - Kubebuilder Book · `controller-runtime` (`envtest`·Finalizer·Status)
- **실습 환경·저장소**
  - 선행 기반: 단기 2(`security-pki-mtls`)의 루트 CA·`STRICT` mTLS 를 쓴다. 중기 2(`observability-slo`)의 Prometheus·Grafana·SLO 알림도 함께 쓴다.
  - 클러스터 인계: 연속 착수는 선행 트랙이 `destroy` 를 유예하고 `auto-stop` 으로 유지·인계한 경우다. 이때 일반망(`enable_airgap=false`)으로 돌리고 임시 리소스를 지워 이어받는다. 단독 착수면 `terraform apply` 와 `k8s-practice-manifest` 부트스트랩(`scripts/`·App-of-Apps)을 재적용한다. 사설 루트/중간 CA 재발급(또는 보관 키 복원)과 Harbor 재구축·내부 Helm OCI 차트 재발행도 함께 복원한다.
  - GCP 사양: `bastion` `e2-small`·`master` `e2-medium`·`worker` `e2-standard-4`(Spot)다. `worker_count` 는 가변이다. G1 은 `worker_count = 3` 에서 Raft·Auth·동적 DB·PKI·Audit 을 마친 뒤 단일 인스턴스로 전환하고 축소한다. `pd-standard`·일일 자동 정지 타이머로 월 ₩50,000 상한을 지킨다. 연속 트랙이 있으면 `auto-stop` 으로 인계한다. 휴지기에는 먼저 Argo CD 루트(App-of-Apps) `selfHeal`·자동 동기화를 중지해 재생성을 막는다. 이어서 워크로드와 동적 PVC 를 삭제한다. GCE 디스크 잔존 `0`건을 확인한 뒤 `terraform destroy` 해 고정비 `$0` 으로 복귀한다.
  - `k8s-practice-app` `ops-operator/` (구현 예정) — Go Operator·`envtest`·진단 CLI
  - `k8s-practice-manifest` `platform/openbao/` (구현 예정) — OpenBao Raft·PKI·Dynamic DB
  - `k8s-practice-manifest` `platform/istio-zt/` (구현 예정) — L7 인가·`Sidecar`·카나리
  - `k8s-practice-manifest` `labs/chaos-capacity/` (구현 예정) — k6·Chaos Mesh GameDay
- **제외 범위**
  - 2계층 루트 CA·Harbor OCI·정적 ESO·최초 `STRICT` mTLS 전환은 `security-pki-mtls` 소관이다.
  - LGTM 구축·OTel 자동계측·SLI/SLO 정의는 `observability-slo` 소관이며 이 트랙은 소비만 한다.
  - Argo Rollouts 카나리는 `k8s-ops-advanced`, Backstage·Crossplane 은 `cicd-idp-platform` 소관이다.
  - 멀티클러스터 CAPI·Velero DR 은 `k8s-multicluster-control`, 2.5D 시각화는 `k8s-pixel-town` 소관이다.
  - AWS 상시 EKS 멀티클러스터와 유료 Cloud HSM 리소스는 GCP 월 ₩50,000 예산 상한상 제외한다.



## 공부 방식

정책과 도구를 정상 경로에서만 확인하면 실제 과부하나 장애 순간에 인가 차단·xDS 폭증·스케일링 지연이 겹쳐 무너진다. 이를 막으려고 기준선 측정 → 장애·부하 주입 → 자동 복구 검증 루프를 돈다.

- 기준선 먼저: `Sidecar` 전 Envoy 메모리·xDS 크기, 포화점 전 p99·5xx, 수작업 MTTR 을 먼저 적는다.
- 안전한 점진 잠금: L7 인가는 `dry-run` 그림자 거부 로그·메트릭 확인 뒤 `ALLOW`, 마지막에 `allow-nothing` 순으로 강제한다. Chaos Mesh 는 격리 네임스페이스와 `HTTP` `StatusCheck` 자동 중단 없이 실행하지 않는다.
- SWE 방식 검증: Go Operator 와 진단 CLI 는 PR·린트·`envtest` 테스트를 통과해야 올린다. 복구 명령은 `--dry-run` 기본과 멱등성 검사를 필수로 둔다.
- 비용 통제·3분 방어: G1 검증을 마친 뒤 단일 인스턴스로 전환하고 확장 워커를 기본 수로 축소한다. 완주 뒤 연속 트랙이 있으면 `auto-stop` 으로 인계한다. 휴지기에는 먼저 Argo CD 루트(App-of-Apps) `selfHeal`·자동 동기화를 중지해 재생성을 막는다. 이어서 워크로드와 동적 PVC 를 삭제한다. GCE 디스크 잔존 `0`건을 확인한 뒤 `terraform destroy` 해 고정비 `$0` 으로 돌아간다. 동적 시크릿·xDS 스코프·포화 곡선·Operator 경계를 3분 구두 방어로 마감한다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-resilience-mesh/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-resilience-mesh/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
