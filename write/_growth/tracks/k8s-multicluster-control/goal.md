# 멀티클러스터·CAPI·DR

> [상위 방향](../../goal.md)(본질 기반 적용)을 멀티클러스터 API 제어·CAPI/Velero DR·이기종 K8s/GPU 스케줄링에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-multicluster-control/` 으로 이동



## 최종 목표

- `List-Watch`·`SharedInformer` 의 `resourceVersion` 일관성과 Flux 조정 루프를 설명한다. Argo CD Pull 모델과 제어 경계를 비교한다.
- Flux `HelmRelease`·`HelmRepository` CRD 동적 조립과 비동기 콜백 멱등성 가드를 구현해 멀티클러스터 애드온 수명주기를 제어한다.
- Cluster API 선언형 프로비저닝과 Velero CSI 스냅샷 DR 리허설로 정량 RPO·RTO 를 계측한다. 호스트 HA 의 Fencing 과 인스턴스 대피 경계를 정리한다.
- Vanilla K8s 와 OpenShift 차이를 단일 Helm 차트로 흡수한다. GPU Operator 기반 MIG 대 Time-Slicing 과 DCGM 관측을 검증한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 (+7d) | - | Kubernetes Client API 의 `List-Watch`·`SharedInformer`(`resourceVersion` 일관성·Bookmark·`410 Gone` 재연결)로 멀티클러스터 애드온 상태 감시기를 구현한다. FluxCD `HelmRelease`·`HelmRepository` CRD 를 동적 조립해 애드온 카탈로그의 배포·업그레이드·롤백과 Reconcile 상태 판정을 검증한다. 중복 이벤트와 지연 응답에서 상태 역전을 막는 비동기 콜백 멱등성 가드를 테스트로 증명한다. Argo CD Pull 모델과 Flux Helm Controller 조정 루프의 제어 경계 차이를 비교 정리한다. |
| **G2** | 2주차 (+14d) | - | Cluster API(CAPI) 관리 클러스터에서 워크로드 클러스터를 선언형으로 프로비저닝하고 조정 루프의 상태 전이를 추적한다. 클러스터 마이너 업그레이드 전후 Velero(리소스 매니페스트 + CSI `VolumeSnapshot`) 자동 백업·복원 DR 리허설을 수행해 정량 RPO 와 RTO 를 계측한다. 컴퓨트 호스트 장애 시 Split-Brain 을 막는 Fencing 과 자동 인스턴스 대피·페일오버(Masakari 등 호스트 HA 아키텍처) 책임 경계를 정리한다. |
| **G3** | 3주차 (+21d) | - | Vanilla Kubernetes(PSA·NFS·Ingress)와 엔터프라이즈 배포판(OpenShift/OKD SCC 임의 UID·블록 Cinder RWO·Route) 차이를 단일 Helm 차트로 흡수해 양쪽 렌더링·기동 이식성을 검증한다. Kubernetes Device Plugin 과 NVIDIA GPU Operator 기반 MIG(물리 파티셔닝) 대 Time-Slicing(시분할 공유)의 스케줄링·격리 트레이드오프를 비교한다. 모의 디바이스와 DCGM Exporter 메트릭 파이프라인으로 GPU 지표 수집·레이블 집계 구조를 검증한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · K8s Watch/Informer 제어·Flux 카탈로그 (G1)**
  - [kubernetes/api/04-01](../../../08_cloud/docs/kubernetes/api/04-01.List-Watch·Informer·resourceVersion과%20410%20Gone.md) — `List-Watch`·`SharedInformer`·Bookmark·`410 Gone` 재연결
  - [kubernetes/architecture/03-01](../../../08_cloud/docs/kubernetes/architecture/03-01.컨트롤%20루프·SSA·Kubebuilder%20Operator%20패턴.md) — 선언형 조정 루프·낙관적 동시성과 CRD 제어
  - [gitops/03-01](../../../07_devops/docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md) — Flux `HelmRelease`·`HelmRepository` 조정 루프 대 Argo CD 비교
  - [kubernetes/operations/04-01](../../../08_cloud/docs/kubernetes/operations/04-01.멀티%20클러스터%20관리·Rancher·K9s·프록시%20접근과%20GitOps%20전환.md) — 멀티클러스터 제어 평면 접근과 GitOps 역할 분리
  - [kubernetes/api/01-01](../../../08_cloud/docs/kubernetes/api/01-01.kubeconfig·여러%20클러스터%20접근.md) — 멀티클러스터 컨텍스트와 인증 경계
  - `08_cloud/docs/kubernetes/multicluster-flux.md` (작성 예정) — `HelmRelease`·콜백 멱등성
- **2단계 · CAPI 생명주기·Velero CSI DR·호스트 HA (G2)**
  - [production-kubernetes/02-02](../../../08_cloud/book/production-kubernetes/02-02.Deployment%20Models%20—%20머신%20자동화와%20업그레이드.md) — Cluster API 선언형 머신 프로비저닝과 업그레이드 자동화
  - [kubernetes/operations/02-02](../../../08_cloud/docs/kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) — 마이너 업그레이드 순서와 컨트롤 플레인 etcd 복구
  - [kubernetes/operations/02-03](../../../08_cloud/docs/kubernetes/operations/02-03.Velero%20백업과%20볼륨%20데이터%20이동.md) — Velero 매니페스트·CSI `VolumeSnapshot` 백업과 복원 검증
  - [pacemaker/01-01](../../../02_os/docs/pacemaker/01-01.Cluster%20Architecture·Quorum·Fencing.md) — 쿼럼·Split-Brain 방지와 STONITH Fencing 원리
  - [virtualization/05-02](../../../02_os/docs/virtualization/05-02.OpenStack%20Nova·libvirt%20제어%20상태%20머신과%20qcow2.md) — 컴퓨트 호스트 제어 상태 머신과 비동기 폴링 판정
  - `08_cloud/docs/kubernetes/capi-velero-ha.md` (작성 예정) — CAPI·Velero DR RPO/RTO·호스트 HA
- **3단계 · 이기종 K8s/OpenShift 차트·GPU 스케줄링·DCGM (G3)**
  - [openshift/02-01](../../../08_cloud/docs/openshift/02-01.SCC·임의%20UID·PSA%20연동.md) — OpenShift SCC 임의 UID 제약과 Vanilla PSA 연동
  - [openshift/01-01](../../../08_cloud/docs/openshift/01-01.Ingress·Route%20TLS%20인증서%20전파.md) — Ingress 와 OpenShift Route TLS 노출 차이
  - [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) — RWO 블록 볼륨(Cinder) Multi-Attach 와 스토리지 클래스 경계
  - [helm/02-01](../../../07_devops/docs/helm/02-01.Helm%20차트%20작성.md) — 배포판 분기를 흡수하는 조건부 템플릿과 헬퍼 설계
  - [kubernetes/scheduling/02-01](../../../08_cloud/docs/kubernetes/scheduling/02-01.GPU%20노드·Device%20Plugin·Container%20Toolkit.md) — Device Plugin·GPU Operator·MIG 대 Time-Slicing 과 DCGM 메트릭
  - `08_cloud/docs/kubernetes/helm-gpu-dcgm.md` (작성 예정) — 이기종 차트 호환·모의 DCGM 검증

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 멀티클러스터 Argo CD | [argocd/07-01](../../../07_devops/book/argocd-up-and-running/07-01.여러%20클러스터%20관리하기%20—%20허브%20앤%20스포크·클러스터%20Secret·멀티%20클러스터%20배포.md) | 허브-스포크 Argo CD 멀티클러스터와 Flux 에이전트 모델을 대조할 때 |
| 라이브 마이그레이션 | [virtualization/05-03](../../../02_os/docs/virtualization/05-03.라이브%20마이그레이션과%20쿠버네티스%20노드.md) | 호스트 장애 대피와 계획된 라이브 마이그레이션·`drain` 경계를 가를 때 |
| Helm 스키마·Diff 검증 | [helm/01-04](../../../07_devops/docs/helm/01-04.Helm%20values%20스키마·Diff%20검증.md) | 이기종 배포판 `values.yaml` 분기를 스키마와 Diff 로 회귀 검증할 때 |
| CSI 교체·데이터 이전 | [kubernetes/storage/01-03](../../../08_cloud/docs/kubernetes/storage/01-03.CSI%20드라이버%20교체와%20기존%20PV%20데이터%20이전.md) | NFS 와 블록 CSI 간 볼륨 이전·호환 경계를 점검할 때 |
| 업그레이드·PVC 롤백 | [k8s-ops-advanced](../k8s-ops-advanced/goal.md) | 클러스터 업그레이드·PVC 롤백 드릴과 DR 절차를 맞출 때 |
| 메트릭·경보 연계 | [observability-slo](../observability-slo/goal.md) | DCGM Exporter 지표를 Prometheus·Grafana·SLO 경보로 연결할 때 |
| GPU·VRAM 서빙 제약 | [llm-serving/01-01](../../../10_AI/docs/llm-serving/01-01.LLM%20서빙·VRAM·폐쇄망%20교체.md) | MIG 슬라이스별 VRAM 제약이 추론 워크로드 배치에 미치는 영향을 볼 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes API Conventions (`List-Watch`·`resourceVersion`·Bookmark)
  - Kubernetes `client-go` SharedInformer Docs
  - FluxCD Helm Controller Specs (`HelmRelease`·`HelmRepository` v2)
  - Argo CD Architecture & Multi-Cluster Docs
  - Cluster API Book (CAPI Core·Bootstrap·Infrastructure Providers)
  - Velero Docs (Backup/Restore·CSI `VolumeSnapshot` Plugin)
  - OpenStack Masakari Host HA Architecture Docs
  - OpenShift SCC / Route Docs & NVIDIA GPU Operator (MIG·Time-Slicing·DCGM) Docs
- **실습·배포 저장소**
  - `k8s-practice-manifest` `labs/multicluster/` (구현 예정) — CAPI·Flux·Velero·차트·DCGM
  - `k8s-practice-app` `multicluster-catalog/` (구현 예정) — Informer·`HelmRelease`·멱등성 샘플
- **제외 범위**
  - 고비용 상시 물리 GPU 클러스터 구동과 대규모 분산 학습(NCCL·InfiniBand RDMA) 튜닝은 제외한다.
  - 상용 OpenShift 클러스터 상시 유지와 멀티 클라우드 상용 매니지드 서비스(EKS/GKE/AKS) 동시 상시 운영은 제외한다.
  - 사내 전용 플랫폼 제품이나 특정 조직 환경에 종속된 비표준 배포 스크립트는 제외한다.



## 공부 방식

단일 클러스터 가정으로 제어 로직과 차트를 짜면 멀티클러스터 재연결·DR 복원·이기종 정책에서 곧바로 깨진다. 이를 막으려고 검증 가능한 리허설 루프를 돈다.

- 예측 먼저: `410 Gone` 재동기화 흐름과 CSI 스냅샷의 RPO 한계를 적는다. OpenShift 임의 UID 실패 지점도 먼저 짚는다.
- 리허설 실증: `kind`·CAPD 클러스터에서 Flux `HelmRelease` 롤백과 Velero 복원 RPO·RTO 를 직접 계측한다.
- 호환 매트릭스 검증: 단일 Helm 차트를 Vanilla(PSA·NFS·Ingress)와 OpenShift(SCC·RWO·Route)로 교차 렌더한다.
- 사흘 뒤 복습: Argo CD 대 Flux 경계, Fencing 대 대피 순서, MIG 대 Time-Slicing 선택 기준을 문서 없이 설명한다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-multicluster-control/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-multicluster-control/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
