# 학습 목표

리포트가 방향을 견줄 때 쓰는 글이다. 방향이 바뀌면 이 파일을 직접 고친다.

2026-11-19 에 적은 말(그대로):

> 나는 OS와 같은 근본지식에 집중하려한다 코드 언어는 굉장히 메타가 빠르고, 신버전이 나오고 학습할게 항상 생긴다 영원한 불변은 없지만 나는 최대한 변하지 않고 많이 쓰는걸 학습하려하고, 단순 A=B가 아닌 본질을 통해 새로운 배움을 빠르게 하고싶은걸 목표로한다.

## 트랙 관리 안내

- 활성 트랙 목표: `write/_growth/tracks/<트랙>/goal.md`
- 진행 상태 정본: `write/_growth/tracks/<트랙>/STATE.md`
- 완료 트랙 (후기 포함): `write/_growth/tracks/completed/`
- 중단·보류 트랙: `write/_growth/tracks/archive/`
- 트랙 폴더 이름 규칙: `<카테고리>-<핵심주제>` 형식(소문자 `kebab-case`, 최대 3단어)을 쓴다. 앞 단어는 고정 카테고리(`k8s`·`security`·`cicd`·`observability`·`network`·`os`)를 쓴다. 뒤 단어는 VM 수·도구 나열·`day2` 대신 트랙의 역할·주제명을 쓴다.
- 트랙 구분: 주축인 정규 7트랙 계단 로드맵 외에, 당장 업무에 쓰는 단기 주제는 **업무 주도 보조 트랙**으로 따로 둔다.
- 비공개 트랙(면접·커리어 등): 별도 비공개 저장소 영역에서 동일 4단계 수명주기로 분리 관리한다(공개 주간 리포트 집계 제외).



## DevOps·SRE·인프라 역량 강화 7트랙 계단 로드맵

- **목표 (2026-12-22)**: DevOps·SRE·인프라 핵심 기술역량을 강화한다. 단기 1~2순위를 먼저 완주하되 단기 3순위 CKS 트랙을 병행하고 여유 시 중기·장기 트랙으로 계단식 확장한다.
- **실행 원칙**: 한 번에 1트랙씩 직렬 완주하고 사흘 뒤 블라인드 드릴로 교차 복습한다. 단, 단기 3순위 `k8s-security-cks` 는 단기 1~2순위 진행 중 조금씩 병행한다.
- **실습·비용 원칙**: GCP 중심으로 1모듈씩 `apply→완주→destroy` 를 지키고 `pd-standard` 를 기본으로 쓴다. 월 ₩50,000 상한 안에서 고정비를 최소화한다.
- **산출물 관리 (2-Repo 분리)**: 실전 코드는 두 저장소로 나눠 관리한다(`runners-lab` 은 보조 참조). 앱 소스·CI 는 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app) 에 둔다. 플랫폼·GitOps·인프라·내부 Helm·랩 통합은 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`infra/`, `bootstrap/`, `charts/`, `apps/`, `platform/`, `labs/`, `scripts/`)에 둔다.
- **내부 Helm 차트 2단계 진화**: 1단계(`k8s-cluster-gitops`)는 `k8s-practice-manifest/charts/` 인라인 차트와 `values.schema.json` 으로 시작한다. 2단계(`security-pki-mtls`)는 Harbor 구축 후 `helm package` 로 OCI(`oci://…/charts/<name>:<semver>`)에 발행한다. 차트 원본(`charts/`)은 `k8s-practice-manifest` 에 보관하되, `apps/` 배포 참조만 Harbor OCI 버전 핀과 환경별 `values.yaml` 로 바꾼다.

| 단계 | 순위 | 트랙 | 예상 기간 | 핵심 범위 |
|---|---|---|---|---|
| 단기 | 1순위 | [`k8s-cluster-gitops`](tracks/k8s-cluster-gitops/goal.md) | 3~4주 | `kubeadm` 3VM · Istio · GitOps/CI·CD · 장애시험 |
| 단기 | 2순위 | [`security-pki-mtls`](tracks/security-pki-mtls/goal.md) | 2~3주 | 폐쇄망 2계층 CA · Harbor · `cert-manager` · Istio `STRICT` mTLS · 시크릿 외부화 |
| 단기 | 3순위 | [`k8s-security-cks`](tracks/k8s-security-cks/goal.md) | 4~5주 | CNCF CKS 6도메인 · NetworkPolicy·CIS·RBAC · AppArmor·`seccomp`·PSA · 공급망·Falco·감사 로그(단기 1~2순위 병행) |
| 중기 | 1순위 | [`cicd-iac-guardrails`](tracks/cicd-iac-guardrails/goal.md) | 3주 | Terraform·Ansible 비교 · AWS 소규모 PoC · GitHub Actions · 공급망 · AI 에이전트 결정적 하네스·가드레일 |
| 중기 | 2순위 | [`observability-slo`](tracks/observability-slo/goal.md) | 3주 | LGTM · OTel/Tempo 분산 추적 · SLI/SLO Burn-Rate · `promtool` · QoS |
| 중기 | 3순위 | [`network-linux-debug`](tracks/network-linux-debug/goal.md) | 우선 2주 + 심화 4주 | 신규 서버 ACL(G1 독립 드릴 가능) · K8s/Calico/DNS · 18랩 |
| 장기 | 1순위 | [`k8s-ops-advanced`](tracks/k8s-ops-advanced/goal.md) | 4~5주 | Cilium eBPF/Hubble · Argo Rollouts/k6 · 업그레이드/PVC 롤백 · FinOps OpenCost |

- **보류 중**: [`os-virtualization`](tracks/archive/os-virtualization/goal.md) — `03-03` Phase 2 G1 완료 후 `tracks/archive/` 로 이동했다.



## 업무 주도 보조 트랙

- **성격 (2026-12-23)**: 당장 업무에서 쓰는 미들웨어 업그레이드·롤백·이관 주제를 1~2주 단위로 묶는다.
- **운영 원칙**: 기존 정규 7트랙의 순서와 범위는 건드리지 않는다. 필요한 시점에 설치 환경 실습으로 짧게 완주한다.

| 트랙 | 예상 기간 | 핵심 범위 |
|---|---|---|
| [`cicd-jenkins-upgrade`](tracks/cicd-jenkins-upgrade/goal.md) | 1~2주 | Jenkins `2.462.3` → `2.580.3` 업그레이드 4축 · 백업·R2/R3 롤백 · 데이터 이관 · 설치 환경 리허설 |
| [`cicd-gitlab-upgrade`](tracks/cicd-gitlab-upgrade/goal.md) | 2주 | GitLab `17.8.5` → `18.10.8`(연습 목표) 연습 · `19.7.0` 경로 참고 · 필수 정지점(`17.8.7`) · 백업 3요소 · 롤백 복원 · 데이터 이관 |
| [`security-k8s-audit`](tracks/security-k8s-audit/goal.md) | 2주 | K8s 5대 영역 읽기 전용 전수 감사 · `etcd` mTLS/`EncryptionConfiguration` 무중단 키 회전 · Audit/런타임 침해 헌팅 · 무삭제 파드 격리·증거 보존 |



## 심화·포트폴리오 보조 트랙

- **성격 (2026-12-27)**: 정규 7트랙 밖 시각화·이벤트 배압·멀티클러스터 제어·DR·GPU 스케줄링을 심화 검증한다. IDP 셀프서비스·제로트러스트 복원력도 함께 다룬다.
- **운영 원칙**: 정규 7트랙과 업무 주도 보조 트랙의 순서와 범위는 건드리지 않는다. 선행 기반이 갖춰진 시점에 트랙별로 독립 착수한다.

| 트랙 | 예상 기간 | 핵심 범위 |
|---|---|---|
| [`k8s-pixel-town`](tracks/k8s-pixel-town/goal.md) | 3주 | 2.5D 아이소메트릭 도트 Asset-as-Code CI(Lua 템플릿·순수 Python 파서) · Go SharedInformer 실시간 클러스터/VXLAN 투영 · 격리 Namespace 카오스 장애 훈련 |
| [`cicd-event-backpressure`](tracks/cicd-event-backpressure/goal.md) | 3주 | Strimzi KRaft·Local PV I/O 격리 · 정원(`Quota`) `SKIP LOCKED` 큐·Consumer 배압 · Transactional Outbox·Avro·DLQ·타임아웃/커넥션 풀 복원력 |
| [`k8s-multicluster-control`](tracks/k8s-multicluster-control/goal.md) | 4주 | `List-Watch`/Informer·Flux `HelmRelease`·Redis 리스/멱등성 · CAPI·Velero `snapshotMoveData` DR·호스트 HA · 온프레미스 HA 3계층/`stacked etcd`·이기종 차트 · `MIG`+`Time-Slicing` 중첩·DCGM 복합 라벨 |
| [`cicd-idp-platform`](tracks/cicd-idp-platform/goal.md) | 3주 | Backstage 카탈로그·Scaffolder · Crossplane GCP(GCS·GSA)+PVC DB 복합 API · Golden Path PR(`conftest`·Argo CD `ApplicationSet`) · Escape Hatch·`IAP` 전용 PR 폴링 감지·TTL 회수 |
| [`k8s-resilience-mesh`](tracks/k8s-resilience-mesh/goal.md) | 3주 | OpenBao·Vault Raft HA·동적 DB 시크릿·PKI→Istio CA · L7 `AuthorizationPolicy`(`dry-run`)·`Sidecar` xDS·리비전 카나리 · k6 Open-loop 포화 곡선·Chaos Mesh GameDay · Go `controller-runtime`(`envtest`) Operator·진단/복구 CLI |



## 실무 시나리오 보조 트랙

- **성격 (2026-12-30)**: 최근 보강된 OS·네트워크·K8s·DevOps 정본을 실무 장애 재현·진단·복구로 묶는다. 정량 성과 검증을 더해 커리어·포트폴리오 근거로 삼는 미착수 백로그다.
- **운영 원칙**: 기존 정규 7트랙, 업무 주도 보조 트랙, 심화·포트폴리오 보조 트랙의 순서와 범위는 건드리지 않는다. 착수 시점에는 1차 우선순위 4트랙을 먼저 고른다. OS·네트워크는 `os-kernel-perf`·`network-edge-gateway` 다. K8s·공급망은 `k8s-autoscale-finops`·`cicd-supplychain-promote` 다. 나머지는 필요에 따라 선별 착수한다.

| 구분 | 트랙 | 예상 기간 | 핵심 범위 |
|---|---|---|---|
| 1차 우선 | [`os-kernel-perf`](tracks/os-kernel-perf/goal.md) | 3주 | Open-loop 꼬리 지연·cgroup v2 CFS 스로틀링·PSI·`Exit 137` 3원인·OverlayFS·`bpftrace`·Pyroscope RCA |
| 1차 우선 | [`network-edge-gateway`](tracks/network-edge-gateway/goal.md) | 3주 | L7 프록시 Keepalive/버퍼 `502`·Rate Limit `429`·OAuth2/OIDC·Smuggling·Gateway API 무중단 전환·관측·CDN 오리진 보호 |
| 1차 우선 | [`k8s-autoscale-finops`](tracks/k8s-autoscale-finops/goal.md) | 3주 | HPA 플래핑·JVM 메모리 고착·Argo CD 충돌 해소·KEDA Scale-to-Zero·Karpenter Consolidation/PDB·OpenCost 적정화 |
| 1차 우선 | [`cicd-supplychain-promote`](tracks/cicd-supplychain-promote/goal.md) | 3주 | `Dockerfile`/`Jib`/CNB `pack rebase`·불변 `digest`/Kyverno 서명 강제·Kargo 다환경 승격·PostSync/k6 회귀 게이트·Harbor GC/CRD 보호 |
| 백로그 | [`cicd-governance-ops`](tracks/cicd-governance-ops/goal.md) | 2주 | Atlantis PR Lock·`conftest` 위험 등급 게이트·DB/SSH 공존 창 무중단 일괄 회전·3대 감사 증적·권한 정기 검토 자동화 |
| 백로그 | [`k8s-controlplane-dr`](tracks/k8s-controlplane-dr/goal.md) | 3주 | `static pod`/웹훅 교착 복구·APF 좌석 격리·`etcd` `fdatasync` 지연 분리·CoreDNS 전면 `REFUSED`·API Deprecation 업그레이드 게이트 |
| 백로그 | [`os-storage-incident`](tracks/os-storage-incident/goal.md) | 2주 | 가짜 여유 용량 `ENOSPC` 6경로·LVM 온라인 확장·LUKS2 키 회전·`fstab`/`crypttab`/드롭인 부팅 방어·NFSv4·`chrony` 시계 동기화 |
| 백로그 | [`k8s-storage-migration`](tracks/k8s-storage-migration/goal.md) | 2주 | 불변 PV 제약 하 CSI 무손실 교체·롤백·`VolumeSnapshot` 크래시·앱 정합성·`VolumeAttachment` Detach 정체·Velero `iowait` 제어 |
| 백로그 | [`os-virt-netpath`](tracks/os-virt-netpath/goal.md) | 2주 | VM 라이브 마이그레이션 `dirty rate`/노드 lease·`etcd` 경계·OVS/VXLAN `tcpdump` 사각지대·gVisor/Kata `RuntimeClass` 오버헤드 |
| 백로그 | [`k8s-serverless-event`](tracks/k8s-serverless-event/goal.md) | 2주 | Knative Serving 불변 Revision·KPA Panic 윈도·JVM Cold Start·`KafkaBroker`/DLQ 전달 보장·(선택) GAIE 추론 라우팅 경계 |
| 백로그 | [`network-egress-ztna`](tracks/network-egress-ztna/goal.md) | 2주 | Squid·Dante 아웃바운드 허용 목록·SSH `ProxyJump`/ZTNA 역방향 터널·내부 도메인 CT 비노출 ACME `DNS-01`·Netfilter 심화 |
| 백로그 | [`cicd-stage-immutable`](tracks/cicd-stage-immutable/goal.md) | 3주 | 레거시 드리프트 4분류·Packer Golden Image·CodeDeploy allowlist 롤백·Stage 내부 DNS Proxy·EventBridge 알림 격리·AI 자기 교정 루프 |
