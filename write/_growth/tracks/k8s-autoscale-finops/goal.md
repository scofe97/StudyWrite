# K8s 오토스케일링·FinOps

> [상위 방향](../../goal.md)(변하지 않는 근본)을 K8s 다층 오토스케일링과 OpenCost FinOps 적정화에 적용한 심화 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-autoscale-finops/` 으로 이동



## 최종 목표

- `autoscaling/v2` HPA 2-Pass 보정과 `spec.behavior` 제어 원리를 설명한다. JVM 메모리 래칫 고착과 VPA 분모 충돌 경계도 짚는다.
- KEDA `ScaledObject`·`ScaledJob`·`TriggerAuthentication` 으로 `0↔1↔N` 이벤트 확장을 구현한다. 중복 HPA 차단과 `fallback` 가드레일도 검증한다.
- Karpenter v1 `NodePool`·`EC2NodeClass` 빈 패킹과 Disruption 4축을 설계한다. PDB 교착·`emptyDir` 오해·Spot/Drift 안전 교체 절차를 실측한다.
- OpenCost `max(request, usage)` 로 Request Slack 과 Idle Slack 을 분해한다. 피크 p99 유지와 유휴 요청 비용 절감을 정량 비교한다.
- 확장·회수·비용 4축의 설계 선택과 장애 진단을 실측 수치 근거로 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | GCP 클러스터(월 ₩50,000 상한·`pd-standard`)에서 JVM 기동 CPU 스파이크로 HPA 가 오발 확장되는 장애를 재현한다. 이어서 G1GC/ZGC 힙 미반환 때문에 메모리 `Utilization` HPA 가 새벽에도 `maxReplicas` 에 고착되는 현상과 Argo CD 자동 Sync(`selfHeal`)가 HPA 의 `replicas` 를 덮어쓰는 3중 충돌을 재현한다. `kubectl describe hpa` 의 `Conditions`(`ScalingActive`·`ScalingLimited`·`AmbiguousSelector`)와 `kubectl top pods` 로 `<unknown>`·플래핑·Sync 이력을 분리 진단한다. `startupProbe` 와 `/actuator/health/readiness` 예열 정렬, `autoscaling/v2` `ContainerResource` CPU 전환(사이드카 제외), `spec.behavior`(`scaleUp: Max`, `scaleDown: stabilizationWindowSeconds: 300`·`selectPolicy: Min`·`preStop` 드레인)을 적용한다. Git `spec.replicas` 생략(`kubectl apply edit-last-applied` 선행) 또는 `ignoreDifferences` + `RespectIgnoreDifferences=true` 이중 방어로 GitOps 충돌을 차단한다. 동일 CPU 지표에 HPA·VPA 를 병용하면 `InPlaceOrRecreate` 에서도 `requests.cpu` 분모 간섭 진동이 남는 경계와 `Guaranteed` + `RequestsOnly` 의 `Recreate` 폴백 조건을 대조한다. 메모리 전용 VPA(`Off` 권고 또는 축 분리)로 격리한 뒤 플래핑·GitOps 충돌·축소 중 502 에러 `0건` 을 실측한다. HPA 파드 증설이 노드 공유 병목(`conntrack` 등)을 새 노드로 전이시킬 때의 진단 경계도 짚는다. 3분 구두 방어와 커리어 발전 메모를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+11d) | - | Kafka 토픽에 컨슈머 랙이 쌓이는데 I/O 대기 탓에 CPU 기반 HPA 가 반응하지 못해 처리 지연이 누적되는 문제를 재현한다. 비피크 시간대 유휴 파드가 비용을 태우는 상황과 장기 배치 파드가 HPA 축소 `SIGTERM` 에 중간 종료되는 사고도 함께 재현한다. KEDA 3컴포넌트(`keda-operator`·`keda-metrics-apiserver`·`keda-admission-webhooks`)를 배포하고 `TriggerAuthentication` 으로 자격 증명을 분리한다. 짧은 스트림 컨슈머는 `ScaledObject`(Kafka Scaler `activationLagThreshold`·`lagThreshold`·`pollingInterval`·`cooldownPeriod`·파티션 상한)로 전환한다. 장기 배치는 `ScaledJob` 으로 격리한다. 기존 수동 HPA 이관(`transfer-hpa-ownership`)과 Webhook 이 표준 HPA 직접 적용을 막지 못하는 경계를 검증한다. Prometheus Scaler `ignoreNullValues: "false"` + `fallback`(`failureThreshold`·`replicas`), `advanced.horizontalPodAutoscalerConfig.behavior`, Argo CD `RespectIgnoreDifferences=true` 가드레일을 적용한다. `kubectl get scaledobject,hpa` 와 Prometheus 메트릭으로 큐 버스트 처리 지연(p95/p99) 단축 폭, 비피크 유휴 파드 `0` 전환율(%), `Fallback=True` 유지 동작을 정량 실측한다. 반응형 HPA·큐 Scaler 와 예측형 사전 예약 스케일링(`CronWorkflow`·KEDA `cron` `minReplicas`) 경계를 대조한다. 3분 구두 방어와 커리어 발전 메모를 마친다. |
| **G3** | 3주차 전반 (+16d) | - | AWS EKS 소규모 당일 PoC(`terraform apply→완주→destroy`, 미실행 시 `NodePool`·Disruption 매니페스트 정적 검증·설계 대조)로 컨트롤러 격리(관리형 노드 그룹/Fargate)를 구성한다. `NodePool`(`requirements`·`weight`·`limits` 비용 상한)·`EC2NodeClass`(`karpenter.sh/discovery` 태그·`al2023@latest`·IMDSv2) 빈 패킹과 Pause Pod(`PriorityClass -10`) 사전 확보를 구축한다. 단일 복제본 PDB(`replicas: 1, minAvailable: 1` → Eviction `429`), 다중 PDB 셀렉터 겹침(`500`), `IfHealthyBudget` 비정상 파드 정체, `emptyDir` 자동 보호 오해(데이터 유실)로 노드 회수가 막히거나 깨지는 장애를 재현한다. `kubectl get pdb -A`, `kubectl describe node`(`Unconsolidatable`·`NodeFailedToDrain`), `kubectl get nodeclaim`, Prometheus 지표(`karpenter_pods_eviction_requests_total{code="429"}`·`karpenter_nodepools_allowed_disruptions`·`karpenter_voluntary_disruption_eligible_nodes`)로 원인을 진단한다. `consolidationPolicy`(`WhenEmptyOrUnderutilized` vs `Balanced`)·`consolidateAfter`, 피크 시간대 UTC `schedule`/`duration` 차단 예산(`nodes: "0"`), `reasons: ["Drifted"]` 정수 상한·`terminationGracePeriod` 강제 마감, `AlwaysAllow` PDB, AWS SQS `--interruption-queue` Spot 2분 선제 드레인(NTH Rebalance 중복 드레인 배제)을 검증한다. PDB 교착 해소 전후 노드 통합 회수율과 Spot 중단·Drift 교체 중 무중단 가용성을 계측한다. 3분 구두 방어와 커리어 발전 메모를 마친 뒤 당일 AWS EKS PoC 리소스를 즉시 `terraform destroy` 한다. |
| **G4** | 3주차 후반 (+21d) | - | 공유 클러스터에서 노드 CPU 실사용률은 낮지만 과다 `requests` 때문에 비용이 줄지 않는 FinOps 적정화 과제를 수행한다. OpenCost 를 연동해 `/allocation?window=...&aggregate=namespace` 의 `includeIdle=true` 와 `shareIdle=true` 로 `max(request, usage)` 배분액을 산출한다. Request Slack(`Pod Requests - P95 Usage`)과 Idle Slack(`Node Allocatable - Pod Requests`)을 네임스페이스별로 분해한다. VPA `updateMode: "Off"`(Goldilocks)와 Prometheus P95/P99 대조로 Right-sizing(CPU `requests` 실측 정렬·CFS 스로틀링 방어, 핵심 메모리 `requests == limits`)을 적용한다. 필수 라벨(`team`·`app`·`env`·`cost-center`) 기반 Showback 과 AWS SCP 태깅(`aws:RequestTag`)·구매 3계층(Compute SP·On-Demand·Spot)·NAT/S3 Gateway Endpoint·EBS `gp3` 모델을 대조한다. G1~G3 적정화 전후 피크 k6 p99 지연·오류율 유지 여부와 네임스페이스별 유휴 요청 비용 절감률(%)을 정량 비교표로 마감한다. 3분 구두 방어와 커리어 발전 메모를 마친다. Argo CD 자동 동기화 중지·PVC 정리·디스크 잔존 `0건` 을 확인한 뒤 GCP 클라우드 리소스를 즉시 `terraform destroy` 한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · HPA·VPA·GitOps 충돌 해소 (G1)**
  - [workloads/03-01](../../../08_cloud/docs/kubernetes/workloads/03-01.HorizontalPodAutoscaler·수평%20확장과%20VPA%20경계.md) — `autoscaling/v2` 2-Pass 보정·`spec.behavior`·JVM 메모리 고착·VPA 경계·Argo CD 방어
- **2단계 · KEDA 이벤트 확장·Scale-to-Zero (G2)**
  - [keda/01-01](../../../08_cloud/docs/keda/01-01.KEDA%20아키텍처·ScaledObject·Scale-to-Zero.md) — KEDA 3컴포넌트·`0↔1↔N` 제어권·`ScaledJob`·`TriggerAuthentication`·`fallback`
- **3단계 · Karpenter 빈 패킹·Disruption·PDB (G3)**
  - [karpenter/01-01](../../../08_cloud/docs/karpenter/01-01.Karpenter%20아키텍처·NodePool·EC2NodeClass.md) — ASG 우회·`NodePool`·`EC2NodeClass`·`NodeClaim`·EC2 Fleet 60종·Pause Pod
  - [karpenter/01-02](../../../08_cloud/docs/karpenter/01-02.Karpenter%20Consolidation·Disruption·PDB%20운영.md) — Disruption 4축·시간대 예산·PDB `429`/`500` 교착·`emptyDir`·Spot/Drift 안전 교체
- **4단계 · OpenCost Slack·비용 모델 (G4)**
  - [public-cloud/04-02](../../../08_cloud/docs/public-cloud/04-02.K8s%20FinOps·OpenCost·Right-sizing.md) — OpenCost 비용 배분·Request/Idle Slack·Goldilocks·Showback
  - [public-cloud/04-01](../../../08_cloud/docs/public-cloud/04-01.AWS%20비용%20최적화·태깅.md) — FinOps 3단계·SCP 태깅·구매 3계층·NAT/S3 Gateway Endpoint·EBS `gp3`

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| G1 파드 수명·종료 | [workloads/01-01](../../../08_cloud/docs/kubernetes/workloads/01-01.파드%20템플릿%20변경·재기동.md) · [02-01](../../../08_cloud/docs/kubernetes/workloads/02-01.OOMKilled%20사례%20—%20Endowus%20Rebalance%20서비스.md) · [02-02](../../../08_cloud/docs/kubernetes/workloads/02-02.Pod%20종료%20코드·Graceful%20Shutdown·비정상%20종료%20진단.md) | 새 ReplicaSet 전환, JVM 오프힙 OOM 격차, HPA 축소 중 `preStop` 502 방어를 확인할 때 |
| G1·G2 GitOps 동기화 | [argocd/05-01](../../../07_devops/book/argocd-up-and-running/05-01.Application%20동기화%20—%20자동%20동기화·Sync%20Option·Hook·Sync%20Wave%20와%20차이%20무시.md) | `ignoreDifferences` 와 `RespectIgnoreDifferences=true` 의 diff·sync 경계를 대조할 때 |
| G3 노드·축출·3차원 | [operations/01-02](../../../08_cloud/docs/kubernetes/operations/01-02.노드%20추가·제거.md) · [scheduling/01-01](../../../08_cloud/docs/kubernetes/scheduling/01-01.노드%20압박%20축출·디스크%20관리.md) · [kubernetes-patterns/29-01](../../../08_cloud/book/kubernetes-patterns/29-01.Elastic%20Scale%20—%20부하에%20맞춰%20세%20차원으로%20자동%20확장.md) | 수동 `drain`·PDB 경계, kubelet 노드 압박 축출, HPA·VPA·CA 3차원 확장 기초를 볼 때 |
| G4 사양·지표·부하 | [operations/01-04](../../../08_cloud/docs/kubernetes/operations/01-04.클러스터%20사양%20산정.md) · [03-02](../../../08_cloud/docs/kubernetes/operations/03-02.자원%20모니터링%20파이프라인.md) · [gitops/01-07](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) · [kernel/01-01](../../../02_os/docs/kernel/01-01.cgroup%20v2.md) | 노드 `Allocatable` 산정, `cAdvisor`·`metrics-server` 파이프라인, k6 회귀 검증, cgroup 스로틀링을 볼 때 |
| G4 스토리지 비용·성능 | [public-cloud/03-02](../../../08_cloud/docs/public-cloud/03-02.AWS%20EBS%20볼륨%20유형·버스트·성능.md) | `st1` 버스트 고갈, 비용 대비 처리량, EBS와 EFS 선택 경계를 참조할 때 |
| 인접 트랙 경계 | [k8s-ops-advanced](../k8s-ops-advanced/goal.md) · [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) · [cicd-event-backpressure](../cicd-event-backpressure/goal.md) · [k8s-serverless-event](../k8s-serverless-event/goal.md) | OpenCost 입문, k6 포화 곡선·카오스, Kafka 배압, Knative HTTP 서버리스와의 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes Docs (`autoscaling/v2` HPA · In-Place Resize · QoS · Eviction · PDB)
  - Kubernetes Autoscaler VPA (`v1.8+` `UpdateMode` · Known Limitations)
  - Argo CD Docs (`diffing` `ignoreDifferences` · `RespectIgnoreDifferences`)
  - KEDA Docs (`v2.21` `ScaledObject`·`ScaledJob`·`TriggerAuthentication`·`fallback`)
  - Karpenter Docs (`v1` `NodePool`·`EC2NodeClass`·Consolidation·Disruption·Metrics)
  - OpenCost Specification & Allocation API · FinOps Container Cost Allocation
  - AWS Well-Architected Cost Optimization Pillar · AWS Organizations SCP/Tag Policies
- **실습 환경·저장소**
  - GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard` 기본, 월 ₩50,000 상한)로 G1·G2·G4 를 수행한다.
  - G3 Karpenter 는 AWS EKS 소규모 당일 PoC(`apply→완주→destroy`, 당일 종료로 상시 비용 `$0`)로 실증한다. 미실행 시 `NodePool`·Disruption 매니페스트 정적 검증과 설계 대조로 대체 검증한다.
  - `k8s-practice-manifest` `labs/autoscale-finops/` (구현 예정) — 오토스케일·FinOps 매니페스트
  - `k8s-practice-app` `autoscale-finops/` (구현 예정) — JVM 스파이크·메모리·Kafka 컨슈머·장기 배치 샘플
- **제외 범위**
  - 기본 OpenCost 설치·클라우드 비용 모델 입문은 `k8s-ops-advanced` 소관이다.
  - k6 Open-loop 포화 곡선·Chaos Mesh GameDay 는 `k8s-resilience-mesh` 소관이다.
  - Kafka Consumer `pause/resume` 배압·Strimzi KRaft·Local PV 는 `cicd-event-backpressure` 소관이다.
  - Knative Serving/Eventing HTTP 서버리스 확장과 추론 라우팅은 `k8s-serverless-event` 소관이다.
  - 상용 AWS EKS 대규모 상시 운영과 유료 Kubecost 엔터프라이즈 정산 구축은 제외한다.



## 공부 방식

정상 경로에서만 오토스케일러를 확인하면 기동 스파이크·분모 충돌·PDB 교착·과다 예약이 운영에서 한꺼번에 터진다. 이를 막으려고 장애 재현 → 가드레일 적용 → 정량 실측 루프를 돈다.

- 예측 먼저: 2-Pass 계산, `activationLagThreshold` 전이, `budgets` 최솟값, Slack 을 먼저 적는다.
- 장애 재현·해소: JVM 3중 충돌, 큐 적체·Scaler 단절, PDB 교착, 과다 `requests` 를 재현해 푼다.
- 정량 실측·회귀: k6 부하 전후 p99 유지 여부, 유휴 파드 `0` 전환율, 노드 회수율, 유휴 요청 비용 절감률(%)을 표로 남긴다.
- 비용 통제·3분 방어: AWS PoC 는 당일 `apply→완주→destroy`, GCP 는 월 ₩50,000 상한 안 마감 뒤 즉시 `destroy` 한다. 단계별 3분 구두 방어와 커리어 발전 메모를 마친다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-autoscale-finops/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-autoscale-finops/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
