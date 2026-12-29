---
topic: k8s-multicluster-control
scope: durable
level: 기본
last_verified: null
blocked_count: null
next_lesson: "G1 첫 레슨 — List-Watch·SharedInformer·observedGeneration 수렴 판정 및 Redis Lua 원자 리스·수신단 멱등성 설계"
updated: 2026-12-29
---

# k8s-multicluster-control 학습 상태

## 미션 — 왜 이걸 배우는가
멀티클러스터 API 제어·CAPI/Velero 오프클러스터 DR·온프레미스 HA 3계층·이기종 차트·GPU 스케줄링을 실측으로 체화한다. 단일 클러스터 가정에서 깨지는 재연결·복원 RPO/RTO·VIP 절체·SCC/RWO·GPU 라벨 충돌 질문에 실증 근거로 답한다.

- **G1 (`2027-01-04`)**: `List-Watch`·`SharedInformer`·Flux `HelmRelease` 수렴(`observedGeneration`)·Redis Lua 원자 리스·수신단 `Idempotency-Key`/Outbox 멱등성.
- **G2 (`2027-01-11`)**: CAPI 선언형 수명주기·Velero `snapshotMoveData` + MinIO S3 DR(RPO/RTO)·호스트 HA Fencing 대 `MachineHealthCheck` 경합 차단.
- **G3 (`2027-01-18`)**: `keepalived` VIP→HAProxy→API 서버 3계층 + `kube-proxy` IPVS 분리·3멤버 `stacked` `etcd` 장애 주입·Vanilla 대 OpenShift 단일 Helm 차트·`Kustomize` overlay 비교.
- **G4 (`2027-01-25`)**: GPU Operator `Standard`/`MIG` 배타·`MIG`+`Time-Slicing` 중첩·DRA 방향성·모의 DCGM 복합 라벨(`UUID`·`GPU_I_ID`·`GPU_I_PROFILE`) 집계.

세부 목표·일정·학습 자료와 완료 후기 정본은 [goal.md](goal.md) 에 둔다.

## 현재 난이도 레벨
기본 — 트랙 착수 직후 미평가(`last_verified: null`) 상태다. G1 첫 지연 검증 결과에 따라 다음 난이도를 보정한다.

## 막힌 지점
(아직 없음 — 2026-12-29 착수. 첫 레슨 뒤 막힌 축을 기록한다.)

## 미해결 질문
- `observedGeneration == null` 인 초기 리소스 상태에서 Flux `HelmRelease` 수렴 판정이 거짓 성공으로 흐르지 않게 fail-closed 게이트를 어떻게 둘 것인가?
- CAPI `MachineHealthCheck` 의 `unhealthyConditions.timeout` 과 호스트 HA(STONITH/Masakari) 대피 시간의 안전한 마진 비율을 어떻게 잡을 것인가?
- 3멤버 `stacked` `etcd` 환경에서 1노드 강제 종료 시 `keepalived` VIP 절체와 API 서버 재연결이 겹치는 구간의 클라이언트 오류 패턴은 무엇인가?
- 동일 물리 GPU `UUID` 에서 `Standard`→`MIG` 전환 시 점유 워크로드 `drain` 누락이 MIG Manager 재구성에 미치는 실패 양상은 무엇인가?

## 다음 레슨 후보 + 고른 이유
- **G1 첫 레슨 — `List-Watch`·`SharedInformer`·`observedGeneration` 수렴 판정 및 Redis Lua 원자 리스·수신단 멱등성 설계**: 멀티클러스터 제어 계층의 일관성(`410 Gone` 재동기화·단조 버전·중복 콜백 차단)이 뒤따르는 CAPI·Velero·HA 제어 흐름의 바닥이기 때문이다.

## 지금 다루지 않는 것
- 상시 물리 GPU 클러스터 구동과 대규모 분산 학습(NCCL·InfiniBand RDMA) 튜닝 — 고비용·로드맵 제외 · 다시 볼 조건: 물리 GPU 노드 장기 확보 시
- 상용 OpenShift·멀티 클라우드 매니지드(EKS/GKE/AKS) 상시 동시 운영 — 비용·미션 범위 밖 · 다시 볼 조건: 매니지드 멀티클라우드 실전 검증 필요 시
- 폐쇄망 PKI·Istio `STRICT` mTLS 및 LGTM/SLO 경보 파이프라인 구축 — 각각 `security-pki-mtls`·`observability-slo` 소유 · 다시 볼 조건: 해당 선행 트랙 착수·연계 시

## 볼 자료 (셋 이내)
- [kubernetes/api/04-01](../../../08_cloud/docs/kubernetes/api/04-01.List-Watch·Informer·resourceVersion과%20410%20Gone.md) — 2차 · 지금: G1 `List-Watch`·`SharedInformer`·`410 Gone` 재연결 정본
- [gitops/03-01](../../../07_devops/docs/gitops/03-01.Flux%20v2·Argo%20CD%20비교·Flagger.md) — 2차 · 지금: G1 Flux `HelmRelease` 조정 루프와 Argo CD 경계 비교
- [consistency/03-04](../../../04_messaging/docs/consistency/03-04.Exactly-once%20의미론과%20Consumer%20Idempotency.md) — 2차 · 지금: G1 수신단 멱등성·중복 콜백 차단 원리

## 물어볼 곳
- Kubernetes Discuss (`https://discuss.kubernetes.io/`) 및 CNCF Slack `#flux`·`#cluster-api`·`#velero`
