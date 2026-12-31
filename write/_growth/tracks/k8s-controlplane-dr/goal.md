# K8s 컨트롤 플레인 비상 복구

> [상위 방향](../../goal.md)(변하지 않는 근본)을 K8s 컨트롤 플레인 비상 복구·APF·CoreDNS·API 전환에 적용하는 실무 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-controlplane-dr/` 으로 이동



## 최종 목표

- `static pod`·`mirror pod` 와 APF 셔플 샤딩 원리를 설명한다. CoreDNS `plugin.cfg`, API Hub 변환, Deprecation 규칙도 설명한다.
- GCP `k8s-cluster` 3VM 에서 컨트롤 플레인 4대 P0 장애를 주입하고 안전 복구 절차와 CI 차단 게이트를 구축한다.
- `kubectl` 먹통, `10초` TLS 타임아웃, `etcd` `fdatasync` 지연, DNS `REFUSED` 폭주를 계층별로 분리 진단한다.
- 유형별 복구 시간(RTO), API p99 보호율, DNS 실패율 `0%`, 차단 API `0건` 실측 근거로 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **static pod·웹훅 비상 복구**: GCP `k8s-cluster` 3VM 에서 두 가지 P0 장애로 `kubectl` 먹통을 주입한다. 첫째는 `kube-apiserver` 정적 매니페스트 YAML 문법 오류와 플래그 오타다. 둘째는 `kube-system` 제외가 빠진 `ValidatingWebhookConfiguration`(`failurePolicy: Fail`) 부트스트랩 재귀 교착이다. 노드 SSH 뒤 `systemctl status kubelet containerd`·`crictl ps -a`·`crictl logs`·`journalctl -u kubelet` 으로 문법 오류(파드 소멸)와 플래그 오류(`CrashLoopBackOff`)를 가른다. `/etc/kubernetes/backup/` 외부 백업과 로그 선보존 뒤 `/etc/kubernetes/manifests/` 4단계 안전 복구(`20s` 주기 대기)를 리허설한다. 웹훅 교착은 `namespaceSelector` 누락을 확인하고 비상 격리 해제로 API 경로를 연다. `--event-ttl=1h` 와 `1분` 로그 GC 유실 가드레일을 점검한다. 유형별 RTO 와 `/readyz`·`Lease` `renewTime` 정상화 시각을 실측한다. 3분 구두 방어와 커리어 발전 메모를 마친다. |
| **G2** | 2주차 전반 (+10d) | - | **APF 좌석 격리와 etcd 지연 분리**: 오작동 `ServiceAccount` 의 대량 `LIST` 폭주와 앞단 HAProxy `maxconn` 포화를 주입한다. `10초` TLS 핸드셰이크 타임아웃과 `429` 거절이 함께 터지는 장애를 재현한다. VIP 경유 대 마스터 `:6443` 직결(`curl --noproxy '*'`)과 HAProxy `show stat`(`scur`·`slim`·`qcur`)으로 앞단 포화를 분리한다. 비면제 계정의 `X-Kubernetes-PF-*-UID` 와 `/debug/api_priority_and_fairness/dump_*` 로 폭주 흐름을 특정한다. 전용 `FlowSchema` 와 `PriorityLevelConfiguration` 좌석 격리를 적용해 핵심 컨트롤러 API 성공률과 p99 지연 보호 효과를 전후 실측한다. 디스크 I/O 경합을 주입해 `etcd_disk_wal_fsync_duration_seconds` p99(정상 `10ms` 미만)와 `fio --fdatasync=1` 실측을 피어 RTT(정상 평균 `100ms` 이하)와 분리 진단한다. 관리·스토리지·서비스 3평면 망 바인딩(`--bind-address`·`--node-ip`)과 구+신 SAN 선반영 기반 API 서버 주소 변경·롤백을 검증한다. 전후 지표 실측과 3분 구두 방어·커리어 발전 메모를 마친다. |
| **G3** | 3주차 전반 (+16d) | - | **CoreDNS 누수·증폭 연쇄 복구**: 비FQDN 외부 조회(`ndots:5`·`A`·`AAAA` 병렬 증폭)와 `.cluster.local` 이 빠진 `.svc.` 누수를 주입한다. CoreDNS `forward` Pod별 `max_concurrent 1000` 포화로 전체 외부 DNS 가 `REFUSED` 로 마비되는 연쇄 장애를 재현한다. `systemd-resolved`(`127.0.0.53`) 상속에 따른 `loop` `CrashLoopBackOff` 도 함께 재현한다. `dnsutils` `dig` 분리 질의, `errors` 로그, Pod별 `:9153/metrics`(`coredns_forward_max_concurrent_rejects_total`)로 원인을 특정한다. `plugin.cfg` 고정 순서에 맞춰 `rewrite name suffix .svc .svc.cluster.local answer auto` 긴급 완화와 `dig` `QUESTION`·`ANSWER` 일치를 검증한다. `log svc` 로 누수 Pod 를 찾아 FQDN·`ndots`·`cache` 를 교정하고 전 노드 `KubeletConfiguration` `resolvConf` 로 루프를 막는다. DNS 실패율 `0%` 와 질의 수·지연 단축을 실측하고 3분 구두 방어·커리어 발전 메모를 마친다. |
| **G4** | 3주차 후반 (+21d) | - | **API Deprecation·CRD 무사고 게이트**: 마이너 업그레이드 직전 제거 예정 내장 API(매니페스트·Helm v3 릴리스 Secret·동적 클라이언트)와 다중 버전 CRD 를 시드로 둔다. 정적 매니페스트 스캔에 더해 `kubectl apply --dry-run=server --warnings-as-errors`(HTTP `Warning: 299`), Prometheus `apiserver_requested_deprecated_apis`·`apiserver_request_total` 조인, Audit Log `k8s.io/deprecated` 동적 신호 3종으로 호출을 전수 탐지한다. `--runtime-config=<group>/<version>=false` 사전 차단 리허설과 `kubectl convert`·`helm mapkubeapis` 이관을 실행한다. CRD 는 신버전 `storage: true` → 호출 증분 `0` 확인·`served: false` → 기존 CR 전수 재기록 → `--subresource=status` `storedVersions` 정리까지 4단계를 완주한다. 업그레이드 차단 API `0건` CI 게이트와 3분 구두 방어·커리어 발전 메모를 마친다. 완료 직후 GCP 3VM 모듈을 `terraform destroy` 해 고정비 `$0` 에 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · static pod 비상 복구와 웹훅 교착 해소 (G1)**
  - [operations/03-04](../../../08_cloud/docs/kubernetes/operations/03-04.static%20pod%20컨트롤%20플레인%20장애%20진단과%20복구.md) — `static pod`·`mirror pod` 감시 구조, 4단계 안전 복구, `--event-ttl`·로그 GC 보존
  - [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) — Admission 파이프라인, `failurePolicy: Fail` 부트스트랩 교착과 `namespaceSelector` 제외
- **2단계 · API 서버 폭주(APF)와 etcd 지연·망 분리 (G2)**
  - [operations/03-05](../../../08_cloud/docs/kubernetes/operations/03-05.API%20서버%20무응답%20진단·APF.md) — `10초` TLS 타임아웃 구간 분리, HAProxy `maxconn` 포화, APF 좌석 격리와 덤프 판독
  - [operations/02-01](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) — `etcd` `wal_fsync`·피어 RTT 기준값과 `fio` 실측
  - [networking/02-02](../../../08_cloud/docs/kubernetes/networking/02-02.클러스터%20망%20분리와%20API%20서버%20주소%20변경.md) — 3평면 망 바인딩, 구+신 SAN 선반영 API 주소 변경과 롤백
- **3단계 · CoreDNS 누수·ndots 증폭과 루프 방지 (G3)**
  - [networking/05-01](../../../08_cloud/docs/kubernetes/networking/05-01.CoreDNS%20운영과%20DNS%20디버깅.md) — `plugin.cfg`, `.svc.` 누수 `REFUSED`, `rewrite`·`ndots:5`·`loop` 진단
- **4단계 · API Deprecation·CRD 스토리지 마이그레이션 (G4)**
  - [api/05-01](../../../08_cloud/docs/kubernetes/api/05-01.API%20그룹과%20버전%20수명주기·Deprecation%20정책.md) — Hub 변환, Rule #4a·#4b, 동적 3신호, `helm mapkubeapis`·CRD 정리
  - `k8s-practice-manifest`(`labs/`·`scripts/`, 구현 예정) — 장애 주입·APF·DNS·CI 리허설

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| API HA·헬스 점검 | [operations/01-05](../../../08_cloud/docs/kubernetes/operations/01-05.API%20서버%20HA·로드밸런서.md) · [api/03-01](../../../08_cloud/docs/kubernetes/api/03-01.API%20서버%20헬스%20엔드포인트.md) | LB 단절 시 주체별 영향과 `/livez`·`/readyz?verbose` 실패 항목 판독을 보강할 때 |
| 업그레이드·스냅샷 | [operations/02-02](../../../08_cloud/docs/kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) | API 주소 변경 전 `etcd` 스냅샷 백업과 다중 멤버 복구 절차를 대조할 때 |
| 멀티클러스터·호스팅 | [operations/04-01](../../../08_cloud/docs/kubernetes/operations/04-01.멀티%20클러스터%20관리·Rancher·K9s·프록시%20접근과%20GitOps%20전환.md) · [operations/05-01](../../../08_cloud/docs/kubernetes/operations/05-01.관리형%20K8s%20대%20자체%20운영%20선택%20기준.md) | 제어 평면 접근 경계와 자체 운영 대 관리형 컨트롤 플레인 책임 분담을 대조할 때 |
| 롤아웃·재기동 경계 | [workloads/01-01](../../../08_cloud/docs/kubernetes/workloads/01-01.파드%20템플릿%20변경·재기동.md) | CoreDNS ConfigMap 변경 뒤 `rollout restart` 와 템플릿 갱신 조건을 점검할 때 |
| 인접 장애 사례 | [아무도 안 죽었는데 다 죽은 클러스터](../../../troubleshooting/08_cloud/2026-09-09_아무도%20안%20죽었는데%20다%20죽은%20클러스터.md) · [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_업그레이드%202분%20뒤%20멈춘%20클러스터.md) | 컨트롤 플레인·업그레이드 먹통 사례를 블라인드 드릴로 점검할 때 |
| 인접 K8s 트랙 | [k8s-ops-advanced](../k8s-ops-advanced/goal.md) · [security-k8s-audit](../security-k8s-audit/goal.md) · [k8s-multicluster-control](../k8s-multicluster-control/goal.md) | Day-2 업그레이드·보안 감사·멀티클러스터 HA 트랙과의 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes Static Pods · `kubeadm` Implementation Details
  - Kubernetes API Priority and Fairness (`flowcontrol.apiserver.k8s.io/v1`)
  - Kubernetes Admission Webhooks Good Practices · API Deprecation Policy
  - Kubernetes CRD Versioning · `StorageVersionMigration` · `helm-mapkubeapis`
  - `etcd` v3.5·v3.6 Operations Guide (Metrics · Tuning · Hardware · `fio` WAL)
  - CoreDNS v1.15.0 Docs (`plugin.cfg` · `forward` · `rewrite` · `loop` · `cache`)
  - HAProxy 2.8 Configuration Manual (`maxconn` · `show stat`)
- **실습 환경·저장소**
  - 단기 트랙과 같은 GCP `k8s-cluster` 3VM 단일 기준을 쓴다. `pd-standard` 로 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 를 지키고 완료 즉시 고정비 `$0` 에 복귀한다.
  - 실습 매니페스트와 장애 주입 스크립트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`labs/`·`scripts/`)에 둔다.
- **제외 범위**
  - 일반 `kubeadm` 마이너 업그레이드·`etcd NOSPACE`·`NotReady` 300s·Galera 복구는 [k8s-ops-advanced](../k8s-ops-advanced/goal.md) 소관이다.
  - `etcd` `EncryptionConfiguration` 키 회전과 침해 헌팅·무삭제 격리는 [security-k8s-audit](../security-k8s-audit/goal.md) 소관이다.
  - CAPI·멀티클러스터 제어와 온프레미스 HA 3계층 구축은 [k8s-multicluster-control](../k8s-multicluster-control/goal.md) 소관이다.
  - 사내 운영 클러스터 직접 조작과 `_digest/` 전량은 제외한다.



## 공부 방식

읽고 끝내지 않는다. `kubectl` 먹통이나 연쇄 장애 앞에서 엉뚱한 프로세스를 재시작해 단서를 지우는 실수를 막으려고 아래 다섯 단계를 반복한다.

- 예측 먼저: 장애 주입 전 `kubectl`·노드 `crictl`·`/readyz`·메트릭에서 어떤 신호가 뜰지 먼저 적는다.
- P0 장애 주입·계층 분리: GCP 3VM 에 시드를 심고 앞단 LB·APF·뒷단 `etcd`·DNS·API 버전 계층을 명령으로 분리한다.
- 안전 복구·가드레일 구축: 외부 백업·로그 보존 뒤 복구하고, APF 격리·`rewrite` 회수·Deprecation CI 게이트로 재발을 막는다.
- 정량 실측·증상 역색인: 유형별 RTO, p99 보호율, DNS 실패율 `0%`, 차단 API `0건` 을 기록하고 증상과 정본 절을 묶는다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 복구 순서·트레이드오프·실측 수치를 검증한다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-controlplane-dr/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-controlplane-dr/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
