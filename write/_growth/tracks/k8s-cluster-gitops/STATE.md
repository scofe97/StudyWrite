---
topic: k8s-cluster-gitops
scope: durable
level: 입문
last_verified: 2027-01-02
blocked_count: 1
next_lesson: "G3 축 2 Phase 1~2 — 사이드카 CNI·PSA·426·WebSocket·Server-First 이론·예측 (축 1 막힌 축: ext-authz·Lua 계약)"
updated: 2027-01-02
---

# k8s-cluster-gitops 학습 상태

## 미션 — 왜 이걸 배우는가
4VM(`bastion`·`master`·`worker-1`·`worker-2`, G1 3VM 구축 뒤 확장) 위 `kubeadm` 클러스터·트래픽 3경로(NodePort·Istio·DNS)·GitOps 파이프라인·장애 복구를 직접 검증한다. API 이름 고정·Calico VXLAN·GitOps 권한 분리·HTTP/1.0 `426`·롤링 `502`·RWO Multi-Attach 질문에 실측 근거로 3분 안에 답한다.

- **G1**: GCP 3VM `kubeadm`·`containerd`·Calico VXLAN·HAProxy(`:80`/`:8404`)·`bind9` Split DNS 구축·경로 검증.
- **G2**: 2-Repo 이관·`Secret` 선주입·무중단 교체(롤링 `502`)·RWO Multi-Attach·`StatefulSet` 깨뜨리기 검증.
- **G3**: Istio 카나리·`ext-authz`·Gateway API(`HTTPRoute`), 프로토콜·`pilot.cni.enabled`·`426` 장애 재현 및 3경로 대조.
- **G4**: Jenkins(`Kaniko`)→Image Updater→Argo CD App-of-Apps, Helm 검증·롤백 E2E·재부팅·`etcd` 복구 통과.

세부 목표와 완료 후기 자리는 [goal.md](goal.md) 에 둔다.



## 트랙 로드맵과 일정
> 2026-12-22 시작, 4주(28d, 2027-01-19 마감) 계획. 세부 정본은 [goal.md](goal.md) 에 둔다.

| 단계 | 기간 | 목표 기한 | 핵심 범위·마일스톤 |
|---|---|---|---|
| **G1** | 12-22 ~ 12-29 | 2026-12-29 | 3VM `kubeadm`·`containerd`·Calico VXLAN·HAProxy(`:80`/`:8404`)·`bind9` Split DNS 구축 및 경로 검증 |
| **G2** | 12-30 ~ 01-05 | 2027-01-05 | 2-Repo 이관·`Secret` 선주입, 무중단 교체·롤링 `502`, RWO Multi-Attach·`StatefulSet` 검증 |
| **G3** | 01-06 ~ 01-12 | 2027-01-12 | Istio 카나리·`ext-authz`·Gateway API, 프로토콜·`pilot.cni.enabled`·`426` 재현 및 3경로 대조 |
| **G4** | 01-13 ~ 01-19 | 2027-01-19 | Jenkins(`Kaniko`)→Image Updater→Argo CD, Helm 검증·롤백 E2E·`sync-wave`·재부팅·`etcd` 복구 |

공통 공부 흐름: 예측 먼저 → 구축·관측 → 깨뜨리기 실험 → 증상 역색인 → 사흘 뒤 블라인드 드릴 → 3분 구두 방어·시나리오 메모.

- GCP `k8s-cluster` 4VM(`worker_count=2`, `pd-standard`, `enable_airgap=false`) 위 1모듈 직렬 구축한다. 월 ₩50,000 상한 내 정지를 유지하고 완료 뒤 `security-pki-mtls`(`enable_airgap=true`)로 이어 쓴다.
- 실전 코드는 `k8s-practice-app`(앱·CI)과 `k8s-practice-manifest`(플랫폼·GitOps·인프라·Helm) 2-Repo 로 나눈다(`runners-lab` 은 보조 참조).



## 현재 난이도 레벨
2027-01-02 지연 검증 2문항 중 1막힘으로 `입문` 유지(문항 1 부분 막힘, 문항 2 핵심 독립 통과, 고확신 오답 없음). 용어 선풀이·도식·1단계 보폭을 유지한다.



## 막힌 지점
- 지연 검증(2027-01-02, 1일 경과, `03-03`·`01-02`·`01-01` 2문항 중 1막힘, `입문` 유지, 고확신 오답 없음). 문항 1은 부분 막힘이고 문항 2는 핵심 통과다(상세 [STATE-history-g3.md](STATE-history-g3.md)).
- 오늘 막힌 축(2027-01-02): `03-02`·`03-01`·`13-02` — `ext-authz`·Lua 계약(`INSERT_BEFORE`·허용 목록·공식 API), `istiod` 병합 전개, `Accepted`/`ResolvedRefs`.
- 이력: G1 [STATE-history.md](STATE-history.md), G2 [STATE-history-g2.md](STATE-history-g2.md), G3 [STATE-history-g3.md](STATE-history-g3.md). 이월: `01-01` 9절(`security-pki-mtls`), Cilium.



## 증상 역색인
- **`docker ps`·`ctr containers ls`가 비거나 `crictl ps -a`에 `pause`가 안 보임** → `02-01` 1~4절. `dockershim` 제거, `ctr` 기본 `default` 대 `k8s.io`, `pods` 대 `ps -a` 분리 관측.
- **재부팅 직후 노드 `NotReady`·`kubelet` 거부, 또는 `crictl` `no such file`** → `01-01` 3·8절·`02-01` 6절. `swap` 영구 해제, `disabled_plugins`, 런타임 먼저 기동.
- **디스크 여유 있는데 `No space left`, 또는 `/var/log` 100%인데 축출 미동작** → `01-01` 7절. `inode` 고갈(`df -i`), `/var/log` 분리 사각지대, `evictionHard` 0 초기화.
- **같은 노드 Pod·VM SSH 는 되는데 타 노드 Pod 만 타임아웃** → `networking/02-01` 1~4절. 포트 보안(`CrossSubnet` 생략 포함), `vxlanMode: Always` 또는 `allowed-address-pairs`.
- **작은 요청은 정상인데 큰 응답·TLS 만 멈춤, 또는 로그에 노드 IP 만 찍힘** → `networking/02-01` 5절·`11-02`. VXLAN 50B MTU 미조정(초기 Pod 롤링 재시작), `Cluster` SNAT 대 `Local`.
- **사내 DNS 복구 뒤에도 `NXDOMAIN` 고착, 또는 Pod 에서만 사내 이름 간헐 실패** → `network/02-01` §3~§4. `zz-` 드롭인 빈 `DNS=` 초기화, CoreDNS 스텁 도메인 분리.
- **배포 중 `502`·30초 뒤 `Exit 137`** → `06-03`·`02-02`. `preStop` 예산, PID 1 셸, `137` 3갈래.
- **RWO `ContainerCreating`·`Events: <none>`** → `01-02`·`03-03`. `VolumeAttachment` 대조, `scale rs 0`.
- **`StatefulSet` 부팅 고착·PVC `SyncError`** → `16-01`·`01-01`. `Parallel`·`publishNotReadyAddresses`, PVC 불변.
- **Delegate 범위 밖 무시·`ext-authz` 헤더 위조/누락** → `istio/03-01`·`03-02`. `istiod` 부분집합 제외, `INSERT_BEFORE`·`includeRequestHeadersInCheck`.
- **`HTTPRoute` `apply` 통과 뒤 `HTTP 500`** → `13-02`. `status.parents[]` `Accepted: True`·`ResolvedRefs: False` 대조.



## 미해결 질문
(아직 없음)



## 다음 레슨 후보 + 고른 이유
VM 고정비를 줄이려 이론·예측을 먼저 끝내고 VM(G1 3VM→G2 4VM 확장) 구축·깨뜨리기로 넘어간다.

1. **G1 완료 (2026-12-28)**: 정본 8편 이론·지연 검증 2/2, 3VM 실측·3분 방어를 마쳤다([STATE-history.md](STATE-history.md)).
2. **G2 완료 (2027-01-01)**: 정본 8편 이론·Step 1~5 실측·지연 검증·3분 방어·시나리오 메모를 마쳤다([STATE-history-g2.md](STATE-history-g2.md)).
3. **진행 중 · G3 축 2 Phase 1~2**: G3 축 1(카나리·Delegate·`ext-authz`·Gateway API) 이론·대조를 마쳤다([STATE-history-g3.md](STATE-history-g3.md)). 다음은 축 2(사이드카 CNI·PSA·`426`·WebSocket·Server-First) 이론·예측이다.



## 지금 다루지 않는 것
- 폐쇄망 PKI·mTLS — `security-pki-mtls` 소유 · 다시 볼 조건: G4 완료 뒤 `enable_airgap=true` 전환 시
- LGTM·OTel/Tempo·SLI/SLO — `observability-slo` 소유 · 다시 볼 조건: 관측·알림·SLO 트랙 착수 시
- Cilium eBPF/Hubble·Argo Rollouts/k6·FinOps — `k8s-ops-advanced` 소유 · 다시 볼 조건: 운영 심화·부하·비용 트랙 착수 시
- `_digest/` 전량 — 정본(`docs/`·`book/`) 우선, 로드맵 제외 · 다시 볼 조건: 정본 밖 외부 요약 대조 시



## 볼 자료 (셋 이내)
1. Kubernetes 공식 문서(`kubeadm`·`PodSecurity`·`StatefulSet`·Gateway API)·Calico·Istio·Argo CD 공식 문서 — 1차 · 지금: 원전 대조
2. G3 필수 정본 10편(Istio 5편·Gateway API 2편·프록시 2편·PSA 1편, 세부 링크는 [goal.md](goal.md)) — 2차 · 다음 열람
3. `k8s-practice-app`(`aeb8711`) · `k8s-practice-manifest`(`4dbdb8c`) — 1차 코드 · G3 사전 산출물 push 완료



## 물어볼 곳
- Kubernetes Discuss (`https://discuss.kubernetes.io/`)



## 코칭 기록 (선택)
- 2026-12-22 · 조언 · gate_overdue · 20d(lml ch06) · 학습자 답(그대로 감)
- 2026-12-23 · 해소 · oversized_state · 축 1 상세 로그 STATE-history.md 분리
- 2026-12-24 · 같은 범위 · G1 축 2 Phase 1
- 2026-12-29 · 같은 범위 · G2 Phase 3 실측
- 2027-01-01 · 조언 · gate_overdue · 3건(lml ch06 30d·cks ch02 1d·cks ch03 1d) · 학습자 답(답 없음)
- 2027-01-01 · 조언 · unverified_states · 28개 · 학습자 답(답 없음)
- 2027-01-02 · 조언 · gate_overdue · 2건(lml ch06 31d·cks ch02 2d) · 학습자 답(답 없음)
