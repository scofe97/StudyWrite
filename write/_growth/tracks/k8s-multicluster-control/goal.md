# 멀티클러스터·HA·DR·GPU

> [상위 방향](../../goal.md)(본질 기반 적용)을 멀티클러스터 제어·CAPI/Velero DR·온프레미스 HA·이기종 차트·GPU 스케줄링에 적용한 보조 트랙이다.

## 일정

- **계획 기간**: 2026-12-29 ~ 2027-01-25 (28d)
- **실제 진행**: 2026-12-29 ~ 진행 중 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-multicluster-control/` 으로 이동



## 최종 목표

- `List-Watch`·`SharedInformer` 의 `resourceVersion` 일관성과 Flux 조정 루프를 설명한다. Argo CD Pull 모델과 제어 경계를 비교한다.
- Flux `HelmRelease`·`HelmRepository` CRD 동적 조립과 `observedGeneration` 수렴 판정을 구현한다. Redis Lua 원자 리스와 수신단 `Idempotency-Key`·Outbox 멱등성을 테스트로 증명한다.
- Cluster API 선언형 프로비저닝과 Velero `snapshotMoveData` 오프클러스터 DR 리허설로 정량 RPO·RTO 를 계측한다. 호스트 HA Fencing 과 `MachineHealthCheck` 경합 차단 경계를 정리한다.
- 온프레미스 HA 3계층(VIP→HAProxy→API)·IPVS 분리·`stacked etcd` 쿼럼을 실측한다. Vanilla K8s 대 OpenShift 단일 Helm 차트와 `Kustomize` overlay 기준을 비교한다.
- NVIDIA GPU Operator 기반 `Standard`/`MIG` 상호 배타와 `MIG`+`Time-Slicing` 중첩 구성을 검증한다. DCGM Exporter 복합 라벨(`UUID`·`GPU_I_ID`·`GPU_I_PROFILE`) 집계와 키 충돌 해소를 확인한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 2027-01-04 | - | Kubernetes Client API 의 `List-Watch`·`SharedInformer`(`resourceVersion` 일관성·Bookmark·`410 Gone` 재연결)로 멀티클러스터 애드온 상태 감시기를 구현한다. FluxCD `HelmRelease`·`HelmRepository` CRD 를 동적 조립해 배포·업그레이드·롤백과 `observedGeneration`·조건 전환 시각·`configDigest` 기반 수렴 판정(`observedGeneration == null` fail-closed 포함)을 검증한다. Redis Lua `EVAL` 원자 세션 리스와 단조 증가 버전으로 중복 폴링 및 이전 세션 결과 발행을 차단한다. 수신단 HTTP `Idempotency-Key` + DB 유니크 제약 또는 Outbox 로 콜백 재전송·장애 시 단일 반영을 증명한다. Argo CD Pull 모델과 Flux Helm Controller 조정 루프의 제어 경계 차이를 비교 정리한다. 이어서 Argo CD(Git 선언 동기화)와 FluxCD `HelmRelease`(OCI 차트·Helm 생명주기) 하이브리드 전환을 실측한다. Kustomize `configMapGenerator`(`disableNameSuffixHash: true`) `valuesFrom` 분리, `HelmRelease` `argocd.argoproj.io/sync-wave: "1"` 선행 제어, `PRUNE=false` 와 Argo CD 버전별 `tracking-id` 제거로 무중단 소유권 이관을 검증한다. |
| **G2** | 2027-01-11 | - | Cluster API(CAPI) 관리 클러스터에서 워크로드 클러스터를 선언형으로 프로비저닝하고 조정 루프의 상태 전이를 추적한다. Velero 기본 CSI 스냅샷(매니페스트만 오브젝트 스토리지 업로드)의 한계를 구분한다. `snapshotMoveData: true`(CSI 스냅샷 데이터 이동)와 MinIO S3 오프클러스터 백업·복원 리허설로 정량 RPO·RTO 를 계측한다. 백업 부분 실패(`PartiallyFailed`) 차단 게이트, 앱 정합성 `backup-hook`, 업그레이드 뒤 폐지 API 대응(`enableAPIGroupVersions`)을 검증한다. 호스트 HA(Masakari·Pacemaker/STONITH·IPMI)의 관리망/스토리지망 분리 단절 판별과 CAPI `MachineHealthCheck` 이중 복구 경합 방지(`unhealthyConditions.timeout` 조정 및 `cluster.x-k8s.io/skip-remediation` 어노테이션 활용, `nodeStartupTimeout` 은 미연결 신규 Machine 전용으로 구분)를 정리한다. |
| **G3** | 2027-01-18 | - | 온프레미스 HA 3계층 진입점(`L3 keepalived VRRP VIP` → `L4 HAProxy(:16443)` → `API 서버(:6443)`)과 별도 서비스 프록시 `kube-proxy IPVS(rr)` 의 분리 구조를 설계·검증한다. `keepalived.conf`(`vrrp_script`)와 `haproxy.cfg` 를 작성한다. 1노드 강제 종료 시 VIP 전환 시간, 3멤버 `stacked` `etcd` 쿼럼 유지와 장애 도메인 한계, 인증서 SAN 경로 일치를 실측한다. Vanilla Kubernetes(PSA·NFS·Ingress) 대 OpenShift 4.x(내장 K8s 버전 분리 표기, `restricted-v2` SCC 임의 UID·Cinder `RWO` `Recreate`·Route) 차이를 단일 Helm 차트로 흡수해 양쪽 렌더링·기동 이식성을 검증한다. `Kustomize` overlay 대 단일 `Helm` 차트 선택 기준을 비교 실측한다. |
| **G4** | 2027-01-25 | - | Kubernetes Device Plugin 과 NVIDIA GPU Operator 기반으로 동일 물리 GPU `UUID` 의 `Standard` 모드 대 `MIG` 모드 상호 배타를 검증한다. `MIG` 인스턴스 위 `Time-Slicing` 중첩(`replicas`) 구성 원리와 격리·스케줄링 트레이드오프를 비교한다. GPU 모델별 MIG 슬라이스 배치 슬롯 단편화 제약을 분석한다. 런타임 프로파일 변경 시 점유 워크로드 확인과 노드 `drain` 뒤 MIG Manager 재구성 절차 및 Kubernetes DRA(`ResourceClaim`) 방향성을 정리한다. 모의 DCGM Exporter 메트릭 파이프라인에서 물리 GPU `UUID` + `GPU_I_ID` + `GPU_I_PROFILE` 복합 라벨 집계를 검증하고 `UUID` 누락 시 다중 노드·다중 GPU 키 충돌을 재현·해소한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · K8s Watch/Informer · Flux · 리스/멱등성 (G1)**
  - [kubernetes/api/04-01](../../../08_cloud/docs/kubernetes/api/04-01.List-Watch·Informer·resourceVersion과%20410%20Gone.md) — `List-Watch`·`SharedInformer`·Bookmark·`410 Gone` 재연결
  - [kubernetes/architecture/03-01](../../../08_cloud/docs/kubernetes/architecture/03-01.컨트롤%20루프·SSA·Kubebuilder%20Operator%20패턴.md) — 선언형 조정 루프·`observedGeneration`·낙관적 동시성과 CRD 제어
  - [gitops/03-01](../../../07_devops/docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md) — Flux `HelmRelease`·`HelmRepository` 조정 루프 대 Argo CD 비교
  - [gitops/03-02](../../../07_devops/docs/gitops/03-02.Argo%20CD·FluxCD%20HelmRelease%20무중단%20전환.md) — `disableNameSuffixHash`·`sync-wave: "1"`·`PRUNE=false`·`tracking-id` 제거 이관
  - [kubernetes/operations/04-01](../../../08_cloud/docs/kubernetes/operations/04-01.멀티%20클러스터%20관리·Rancher·K9s·프록시%20접근과%20GitOps%20전환.md) — 멀티클러스터 제어 평면 접근과 GitOps 역할 분리
  - [kubernetes/api/01-01](../../../08_cloud/docs/kubernetes/api/01-01.kubeconfig·여러%20클러스터%20접근.md) — 멀티클러스터 컨텍스트와 인증 경계
  - [consistency/02-01](../../../04_messaging/docs/consistency/02-01.Outbox.md) — Transactional Outbox 와 이중 쓰기 방지
  - [consistency/03-04](../../../04_messaging/docs/consistency/03-04.Exactly-once%20의미론과%20Consumer%20Idempotency.md) — 수신단 멱등성·중복 콜백 단일 반영 경계
  - [system-design/04-02](../../../03_architecture/book/system-design/04-02.처리율%20제한%20미들웨어는%20규칙과%20Redis%20카운터로%20429%20를%20돌려주고%20분산%20환경의%20경쟁%20조건과%20동기화를%20푼다.md) — Redis Lua 스크립트 원자 실행과 분산 경쟁 조건 통제
  - `08_cloud/docs/kubernetes/multicluster-flux.md` (작성 예정) — 수렴·Redis 리스·멱등성
- **2단계 · CAPI 생명주기 · Velero DR · 호스트 HA (G2)**
  - [production-kubernetes/02-02](../../../08_cloud/book/production-kubernetes/02-02.Deployment%20Models%20—%20머신%20자동화와%20업그레이드.md) — Cluster API 선언형 머신 프로비저닝과 업그레이드 자동화
  - [kubernetes/operations/02-02](../../../08_cloud/docs/kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) — 마이너 업그레이드 순서와 컨트롤 플레인 `etcd` 복구
  - [kubernetes/operations/02-03](../../../08_cloud/docs/kubernetes/operations/02-03.Velero%20백업과%20볼륨%20데이터%20이동.md) — Velero `snapshotMoveData` 데이터 이동·`backup-hook`·복원 검증
  - [pacemaker/01-01](../../../02_os/docs/pacemaker/01-01.Cluster%20Architecture·Quorum·Fencing.md) — 쿼럼·Split-Brain 방지와 STONITH Fencing 원리
  - [virtualization/05-02](../../../02_os/docs/virtualization/05-02.OpenStack%20Nova·libvirt%20제어%20상태%20머신과%20qcow2.md) — 컴퓨트 호스트 제어 상태 머신과 비동기 폴링 판정
  - `08_cloud/docs/kubernetes/capi-velero-ha.md` (작성 예정) — CAPI·Velero DR·HA 경합
- **3단계 · 온프레미스 HA 3계층 · `stacked etcd` · 이기종 차트 (G3)**
  - [kubernetes/operations/01-05](../../../08_cloud/docs/kubernetes/operations/01-05.API%20서버%20HA·로드밸런서.md) — `keepalived` VIP·HAProxy L4 앞단 로드밸런서와 API 서버 HA
  - [kubernetes/operations/02-01](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) — `stacked` `etcd` 쿼럼·헬스 판독·스냅샷과 유지보수
  - [production-kubernetes/02-01](../../../08_cloud/book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md) — 고가용성 컨트롤 플레인·`etcd` 장애 도메인과 API LB 경로
  - [proxy/00-01](../../../02_os/docs/proxy/00-01.HAProxy%20구조와%20앞단%20프록시%20장애%20진단.md) — HAProxy 앞단 프록시 구성·헬스체크와 연결 진단
  - [networking-and-kubernetes/02-03](../../../08_cloud/book/networking-and-kubernetes/02-03.iptables·IPVS·eBPF%20—%20kube-proxy를%20이해하는%20세%20기술.md) — 서비스 프록시 `kube-proxy` IPVS(`rr`) 대 iptables·eBPF 분리 구조
  - [openshift/02-01](../../../08_cloud/docs/openshift/02-01.SCC·임의%20UID·PSA%20연동.md) — OpenShift `restricted-v2` SCC 임의 UID 제약과 Vanilla PSA 연동
  - [openshift/01-01](../../../08_cloud/docs/openshift/01-01.Ingress·Route%20TLS%20인증서%20전파.md) — Ingress 와 OpenShift Route TLS 노출 차이
  - [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) — `RWO` 블록 볼륨(Cinder) Multi-Attach 와 `Recreate` 전략 경계
  - [helm/02-01](../../../07_devops/docs/helm/02-01.Helm%20차트%20작성.md) — 배포판 분기를 흡수하는 조건부 템플릿과 단일 차트 설계
  - [kustomize/Kustomize](../../../07_devops/docs/kustomize/Kustomize.md) — `Kustomize` overlay 대 단일 `Helm` 차트 선택 기준
  - `08_cloud/docs/kubernetes/onprem-ha-chart.md` (작성 예정) — HA 3계층·`etcd`·이기종 차트
- **4단계 · GPU Operator · `MIG`+`Time-Slicing` · DCGM 관측 (G4)**
  - [kubernetes/scheduling/02-01](../../../08_cloud/docs/kubernetes/scheduling/02-01.GPU%20노드·Device%20Plugin·Container%20Toolkit.md) — Device Plugin·GPU Operator·MIG/Time-Slicing·DRA·DCGM
  - `08_cloud/docs/kubernetes/gpu-mig-dcgm.md` (작성 예정) — MIG+Time-Slicing·DCGM 라벨

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 멀티클러스터 Argo CD | [argocd/07-01](../../../07_devops/book/argocd-up-and-running/07-01.여러%20클러스터%20관리하기%20—%20허브%20앤%20스포크·클러스터%20Secret·멀티%20클러스터%20배포.md) | 허브-스포크 Argo CD 멀티클러스터와 Flux 에이전트 모델을 대조할 때 |
| HTTP 멱등 키 설계 | [bytebytego/07-02](../../../03_architecture/book/bytebytego-system-design/07-02.결제%20정확성은%20멱등%20키로%20이중%20청구를%20막고%20대사로%20장부%20불일치를%20찾고%20토큰화로%20카드%20정보를%20지킨다.md) | 수신단 `Idempotency-Key` 와 재전송 중복 차단·대사 흐름을 점검할 때 |
| CSI 볼륨 스냅샷 | [kubernetes/storage/01-04](../../../08_cloud/docs/kubernetes/storage/01-04.VolumeSnapshot·스냅샷%20복원·PVC%20복제.md) | Velero `snapshotMoveData` 아래 CSI `VolumeSnapshot` 객체 수명주기를 추적할 때 |
| 라이브 마이그레이션 | [virtualization/05-03](../../../02_os/docs/virtualization/05-03.라이브%20마이그레이션과%20쿠버네티스%20노드.md) | 호스트 장애 대피와 계획된 라이브 마이그레이션·`drain` 경계를 가를 때 |
| Raft 리더·쿼럼 원리 | [distributed/01-01](../../../05_data/docs/distributed/01-01.합의%20알고리즘%20—%20Raft·Paxos·리더%20선출과%20쿼럼.md) | 3멤버 `stacked` `etcd` 장애 도메인과 쿼럼 상실 조건을 바닥부터 확인할 때 |
| API TLS·SAN 보안 | [kubernetes/security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md) | VIP·HAProxy 앞단 전환 시 컨트롤 플레인 인증서 SAN 일치를 점검할 때 |
| Helm 스키마·Diff 검증 | [helm/01-04](../../../07_devops/docs/helm/01-04.Helm%20values%20스키마·Diff%20검증.md) | 이기종 배포판 `values.yaml` 분기를 스키마와 Diff 로 회귀 검증할 때 |
| CSI 교체·데이터 이전 | [kubernetes/storage/01-03](../../../08_cloud/docs/kubernetes/storage/01-03.CSI%20드라이버%20교체와%20기존%20PV%20데이터%20이전.md) | NFS 와 블록 CSI 간 볼륨 이전·호환 경계를 점검할 때 |
| 업그레이드·PVC 롤백 | [k8s-ops-advanced](../k8s-ops-advanced/goal.md) | 클러스터 업그레이드·PVC 롤백 드릴과 DR 절차를 맞출 때 |
| 메트릭·경보 연계 | [observability-slo](../observability-slo/goal.md) | DCGM Exporter 지표를 Prometheus·Grafana·SLO 경보로 연결할 때 |
| GPU·VRAM 서빙 제약 | [llm-serving/01-01](../../../10_AI/docs/llm-serving/01-01.LLM%20서빙·VRAM·폐쇄망%20교체.md) | MIG 슬라이스별 VRAM 제약이 추론 워크로드 배치에 미치는 영향을 볼 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes API Conventions (`List-Watch`·`resourceVersion`·Bookmark·`observedGeneration`)
  - Kubernetes `client-go` SharedInformer Docs & DRA(`ResourceClaim`) Docs
  - FluxCD Helm Controller Specs (`HelmRelease`·`HelmRepository` v2)
  - Argo CD Architecture & Multi-Cluster Docs
  - Redis Lua `EVAL` Scripting Docs & HTTP `Idempotency-Key` 규약
  - Cluster API Book (CAPI Core·`MachineHealthCheck`·`skip-remediation`·Providers)
  - Velero Docs (CSI `snapshotMoveData`·`backup-hook`·`enableAPIGroupVersions`)
  - OpenStack Masakari Host HA & Pacemaker/STONITH Docs
  - `keepalived` VRRP·HAProxy TCP L4·`etcd` Operations & `kube-proxy` IPVS Docs
  - OpenShift 4.x (`restricted-v2` SCC·Route)·Helm·Kustomize Docs
  - NVIDIA GPU Operator (`MIG`·`Time-Slicing`·MIG Manager·DCGM Exporter) Docs
- **실습·배포 저장소**
  - `k8s-practice-manifest` `labs/multicluster/` (구현 예정) — CAPI·Flux·Velero·HA 3계층·차트·DCGM
  - `k8s-practice-app` `multicluster-catalog/` (구현 예정) — Informer·Flux·리스·멱등
- **제외 범위**
  - 고비용 상시 물리 GPU 클러스터 구동과 대규모 분산 학습(NCCL·InfiniBand RDMA) 튜닝은 제외한다.
  - 상용 OpenShift 클러스터 상시 유지와 멀티 클라우드 상용 매니지드 서비스(EKS/GKE/AKS) 동시 상시 운영은 제외한다.
  - 특정 조직 환경에 종속된 비표준 배포 스크립트와 사내 전용 플랫폼 설정은 제외한다.



## 공부 방식

단일 클러스터 가정으로 제어 로직과 인프라를 짜면 재연결·DR 복원·HA 절체·이기종 배포판·GPU 집계에서 곧바로 깨진다. 이를 막으려고 검증 가능한 리허설 루프를 돈다.

- 예측 먼저: `410 Gone` 재동기화와 Velero `snapshotMoveData` RPO 한계를 적는다. 1노드 종료 시 VIP 절체와 `etcd` 쿼럼 변화도 먼저 예측한다.
- 리허설 실증: `kind`·CAPD·VM 랩에서 Flux 수렴과 Redis 리스, MinIO S3 복원 RPO·RTO 를 잰다. VIP 전환 시간과 DCGM 복합 라벨 집계도 계측한다.
- 호환 매트릭스 검증: 단일 Helm 차트를 Vanilla(PSA·NFS·Ingress)와 OpenShift(SCC·`RWO`·Route)로 교차 렌더한다. `Kustomize` overlay 와 관리 비용도 비교한다.
- 사흘 뒤 복습: Flux 대 Argo CD 와 Fencing 대 `MachineHealthCheck` 경합을 문서 없이 설명한다. `stacked etcd` 한계와 `MIG`+`Time-Slicing` 선택 기준도 복기한다.



## 진행 상태 정본

- [STATE.md](STATE.md) (`write/_growth/tracks/k8s-multicluster-control/STATE.md`)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-multicluster-control/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
