# Knative 서버리스·이벤트 보장

> [상위 방향](../../goal.md)(변하지 않는 근본)을 Knative Serving·Eventing 전달 보장과 K8s 추론 라우팅 경계 검증에 적용한 심화 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-serverless-event/` 으로 이동



## 최종 목표

- Knative `ksvc` 4계층 CRD 분해와 불변 `Revision` 다이제스트 고정을 설명한다. `spec.traffic` 카나리 분할과 즉시 롤백도 구현한다.
- `queue-proxy` 1초 집계·KPA Stable/Panic 이중 윈도·`Activator`(`target-burst-capacity`) 경로를 검증한다. JVM Cold Start 3단계 완화 효과를 실측한다.
- CloudEvents HTTP 바인딩, 네이티브 `KafkaBroker`, `DeliverySpec`·`KafkaSink` DLQ 를 구현한다. `(ce-source, ce-id)` 멱등성으로 유실 `0건` 을 증명한다.
- *(선택 확장)* 모의 백엔드에서 L4 Service 대비 GAIE(`InferencePool`+EPP) 캐시 라우팅 TTFT 를 대조한다. `LeaderWorkerSet`·KEDA·모델 적재 경계도 짚는다.
- KPA·KEDA·HPA 오토스케일러 선택과 이벤트 전달·추론 라우팅 트레이드오프를 실측 수치로 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | GCP 클러스터(월 ₩50,000 상한·`pd-standard`, 또는 로컬 `kind` + `net-kourier`)에서 HTTP 버스트 트래픽을 주입한다. 기본 HPA(15초 폴링·CPU 후행 지표)가 못 따라가 요청이 드롭되는 현상과 `Scale-to-Zero` 시 JVM Cold Start 로 첫 요청이 `504` 타임아웃 나는 장애를 재현한다. Knative Serving `ksvc` 4계층 CRD(`Service→Configuration→Revision→Route`), 이미지 SHA-256 다이제스트 고정, `tag`/`percent` 카나리 분할·무재빌드 즉시 롤백, `config-gc`(`min <= max`)를 구성한다. `queue-proxy` 1초 집계·KPA 2초 틱, `containerConcurrency`·`target`·`target-utilization-percentage`(`70%`), Stable(60초)/Panic(6초·`200%`) 이중 윈도를 설정한다. `SKS`(`Proxy`↔`Serve`)와 `target-burst-capacity`(`211`·`0`·`-1`) 전환 경계를 검증한다. JVM Cold Start 3단계 완화(`min-scale`·`scale-down-delay`·`scale-to-zero-pod-retention-period` 계층화, `jarmode=tools`·CDS/AOT 캐시, `periodSeconds` 미지정 `50ms` 공격적 `readinessProbe` + `startupProbe < progress-deadline`)를 적용한다. `kubectl get ksvc,revision,kpa,sks` 와 k6 부하로 기본 HPA 대비 버스트 확장 도달 시간, `0→1` 첫 응답 지연, `503`/`504` 드롭률 변화를 정량 비교한다. 3분 구두 방어와 커리어 발전 메모를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | 기본 `MTChannelBasedBroker` + `InMemoryChannel` 에서 `imc-dispatcher` 파드를 재기동해 전달 중 이벤트가 유실되는 장애를 재현한다. `DeadLetterSink` 미준비·최종 실패 시 독성 이벤트가 폐기(`DROPPED`)되는 함정과 `KafkaBroker` `Trigger` 에 `retry` 만 적어 브로커 DLS 가 빠지는 덮어쓰기 사고도 재현한다. CloudEvents v1.0 Binary Mode(`ce-*` 헤더·`ce-datacontenttype` 금지) + `KafkaSource` + 네이티브 `KafkaBroker`(`broker.class: Kafka`, `acks=all` ISR 복제 확인 후 `202`)로 전환한다. `Trigger`(`spec.filters` `exact`/`cesql`·`Prefer: reply` `200`/`202` 계약·`ce-type` 루프 차단)를 구성한다. `Broker` 와 `Trigger` 양쪽에 `DeliverySpec` 5필드(`retry`·`backoffPolicy`·`backoffDelay`·`timeout` 명시로 기본 600초 점유 차단·`deadLetterSink`)를 선언하고 영속 `KafkaSink`(`contentMode: binary`) DLQ 를 연결한다. 수신 `ksvc` 에 DB `PRIMARY KEY (ce_source, ce_id)` 멱등 선점(중복 시 `409` 금지·`200` 반환), `delivery.order`(`unordered` vs `ordered` HoL 블로킹·`ce-partitionkey`), `max.poll.records` 대 `max-scale × containerConcurrency` 배압 상한을 정렬한다. 브로커·디스패처·수신 파드 장애 및 독성 이벤트(`400`/`500`) 주입 시 전달률 `100%`, DLQ(`knativeerrordest`·`knativeerrorcode`·`knativeerrordata`) 전수 회수, 중복 반영 `0건` 을 실측한다. 3분 구두 방어와 커리어 발전 메모를 마친다. |
| **G3** | 2주차 후반 (+14d) | - | *(선택 확장)* 물리 GPU·CUDA 상시 클러스터 없이 경량 모의 추론 백엔드(공통 시스템 프롬프트 프리픽스 캐시 히트/미스 지연을 모사하고 MSP 3지표 `vllm:num_requests_waiting`·`num_requests_running`·`kv_cache_usage_perc` 를 노출하는 HTTP 서버)를 배포한다. 일반 L4 `ClusterIP` Service 라운드로빈에서 프리픽스 캐시 미스와 긴 요청 편차로 TTFT·p99 지연이 튀는 현상을 재현한다. Gateway API Inference Extension(`InferencePool` + Endpoint Picker/EPP, `ext_proc` 기반 프리픽스·대기 큐·KV 캐시 인지 라우팅, `failureMode: FailClose` vs `FailOpen`)로 전환해 L4 Service 대비 캐시 히트율(%)과 TTFT p50/p99 차이를 정량 대조한다. 물리 GPU 없이 매니페스트·컨트롤러 경계 수준으로 `LeaderWorkerSet`(`leaderTemplate`/`workerTemplate`·`RecreateGroupAfterStart`·`ExclusiveTopology` 대 Gang 스케줄링 제약), KEDA 대기 큐 확장(`minReplicas >= 1` vs 배치 0 축소), 모델 적재 4경로(번들링·공유 PVC·`runai_streamer`·`ModelPack`+`ImageVolume`+`Dragonfly` P2P)와 단일 GPU `Recreate` 배포 경계를 정리한다. 3분 구두 방어와 커리어 발전 메모를 마친 뒤 실습 리소스를 즉시 정리(`terraform destroy`, 디스크 잔존 `0건`)한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · Serving·Revision·KPA·Activator (G1)**
  - [knative/01-01](../../../08_cloud/docs/knative/01-01.Knative%20Serving·불변%20Revision과%20트래픽%20분할.md) — `ksvc` 4계층 CRD·다이제스트 고정·카나리/즉시 롤백·`config-gc`·런타임 계약
  - [knative/01-02](../../../08_cloud/docs/knative/01-02.KPA%20오토스케일링·Scale-to-Zero와%20Activator%20경로.md) — `queue-proxy` 동시성·`SKS`·`target-burst-capacity`·Panic·Cold Start 완화
- **2단계 · Eventing·KafkaBroker·DLQ (G2)**
  - [knative/02-01](../../../08_cloud/docs/knative/02-01.Knative%20Eventing·CloudEvents와%20Source·Broker·Trigger.md) — CloudEvents HTTP 바인딩·핵심 3토폴로지·`KafkaSource`·`Trigger` 필터·Reply 체이닝
  - [knative/02-02](../../../08_cloud/docs/knative/02-02.Eventing%20전달%20보장·백오프%20재시도와%20DeadLetterSink.md) — `InMemoryChannel` 유실 대 `KafkaBroker`·`DeliverySpec`·`KafkaSink` DLQ
- **3단계 · 추론 라우팅·LWS·모델 적재 (G3)**
  - [llm-serving/01-02](../../../10_AI/docs/llm-serving/01-02.K8s%20추론%20라우팅과%20멀티노드%20서빙·모델%20적재.md) — GAIE `InferencePool`·EPP·`llm-d`·LWS·`ModelPack`+`Dragonfly`

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| G1 스케일러·JVM | [workloads/03-01](../../../08_cloud/docs/kubernetes/workloads/03-01.HorizontalPodAutoscaler·수평%20확장과%20VPA%20경계.md) · [keda/01-01](../../../08_cloud/docs/keda/01-01.KEDA%20아키텍처·ScaledObject·Scale-to-Zero.md) · [container/02-02](../../../07_devops/docs/artifact/container/02-02.Cloud%20Native%20Buildpacks·Jib·Golden%20Dockerfile.md) | KPA·내장 HPA·KEDA 4종 경계와 JVM `jarmode=tools`·CDS·AOT 기동 단축을 대조할 때 |
| G1·G3 진입·부하 | [networking/03-01](../../../08_cloud/docs/kubernetes/networking/03-01.Ingress·Istio·Gateway%20API%20전환.md) · [gitops/01-07](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) | `KIngress`/`net-gateway-api`·Envoy Gateway `HTTPRoute` 배경과 k6 버스트 부하 계측을 볼 때 |
| G2 백오프·DLQ·멱등 | [error-handling/01-04](../../../04_messaging/docs/error-handling/01-04.Backoff%20전략%20비교와%20선택.md) · [02-01](../../../04_messaging/docs/error-handling/02-01.Poison%20Message%20처리%20—%20DLT%20흡수의%20한계와%20격리%20큐.md) · [02-02](../../../04_messaging/docs/error-handling/02-02.Retry%20Storm%20방지%20—%20백오프%20jitter·동시성%20제한·서킷.md) · [consistency/03-04](../../../04_messaging/docs/consistency/03-04.Exactly-once%20의미론과%20Consumer%20Idempotency.md) | 지수 백오프·독성 메시지 격리·재시도 폭풍 차단·At-least-once 소비자 멱등성을 보강할 때 |
| G3 VRAM·폐쇄망 | [llm-serving/01-01](../../../10_AI/docs/llm-serving/01-01.LLM%20서빙·VRAM·폐쇄망%20교체.md) · [architecture/02-03](../../../08_cloud/docs/kubernetes/architecture/02-03.이미지%20pull·폐쇄망%20반입.md) | KV 캐시·Prefill(TTFT)/Decode(TPOT) 기초와 폐쇄망 대용량 가중치 반입 경계를 볼 때 |
| 인접 트랙 경계 | [k8s-autoscale-finops](../k8s-autoscale-finops/goal.md) · [cicd-event-backpressure](../cicd-event-backpressure/goal.md) · [k8s-multicluster-control](../k8s-multicluster-control/goal.md) | HPA/Karpenter/OpenCost, Strimzi KRaft/Outbox, GPU Operator `MIG`+`Time-Slicing`/DCGM 과 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Knative Serving Docs (`v1.24` `Service`·`Revision`·KPA·`Activator`·`SKS`·`config-gc`)
  - Knative Eventing Docs (`v1.24` CloudEvents v1.0·`KafkaBroker`·`KafkaSink`·`DeliverySpec`)
  - Kubernetes Gateway API Inference Extension (`v1.6+` `InferencePool`·EPP·MSP)
  - `llm-d` Architecture Docs (Prefix Cache · P/D Disaggregation)
  - Kubernetes SIG Apps `LeaderWorkerSet` (`v1.1+`) · CNCF ModelPack · CNCF Dragonfly Docs
- **실습 환경·저장소**
  - GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard`, 월 ₩50,000 상한)로 수행한다. 로컬 `kind`(`net-kourier`·경량 Kafka)도 대안으로 쓴다.
  - G3 는 물리 GPU 없이 경량 모의 추론 백엔드(프리픽스 캐시 지연 시뮬레이터 + MSP `/metrics` 노출)로 라우팅·TTFT 차이를 실측한다.
  - `k8s-practice-manifest` `labs/serverless-event/` (구현 예정) — Knative·GAIE 매니페스트
  - `k8s-practice-app` `serverless-event/` (구현 예정) — JVM Cold Start 샘플·멱등 소비자·모의 추론 백엔드
- **제외 범위**
  - 물리 GPU·CUDA·vLLM 상시 클러스터 운영(예산 및 하드웨어 경계 제약)은 제외한다.
  - GPU Operator `MIG`+`Time-Slicing`·DCGM 복합 라벨 충돌은 `k8s-multicluster-control` 소관이다.
  - Strimzi KRaft·Transactional Outbox·Kafka Consumer 배압은 `cicd-event-backpressure` 소관이다.
  - HPA/VPA·Karpenter·OpenCost FinOps 는 `k8s-autoscale-finops` 소관이다. 기본 이벤트/큐 기반 KEDA 확장(`ScaledObject`·`ScaledJob`)도 같다. 이 트랙 G3 는 추론 대기 큐 확장 경계 대조만 다룬다.



## 공부 방식

서버리스와 이벤트 파이프라인은 정상 요청만 보면 Cold Start 타임아웃·인메모리 유실·DLS 폐기·배압 포화를 놓친다. 이를 막으려고 장애 주입 → 경로 계측 → 가드레일 검증 루프를 돈다.

- 예측 먼저: `targetValue`·`EBC`·Panic 진입·`DeliverySpec` 총 대기·배압 상한을 먼저 계산한다.
- 장애 주입·계측: 버스트 드롭, `imc-dispatcher` 종료, 독성 이벤트·DLS 장애, L4 캐시 미스를 재현한다.
- 경계 비교: KPA 대 HPA·KEDA, IMC 대 `KafkaBroker`, L4 대 GAIE+EPP 차이를 표로 남긴다.
- 비용 통제·3분 방어: GCP 월 ₩50,000 상한 안에서 완주 뒤 즉시 `terraform destroy`(로컬 `kind` 는 클러스터 삭제)한다. 단계별 3분 구두 방어와 커리어 발전 메모를 마친다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-serverless-event/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-serverless-event/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
