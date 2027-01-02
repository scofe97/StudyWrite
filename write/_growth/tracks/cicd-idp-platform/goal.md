# IDP·셀프서비스 플랫폼

> [상위 방향](../../goal.md)(본질 기반 적용)을 Backstage 포털·Crossplane 셀프서비스 인프라·Golden Path 자동화에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-idp-platform/` 으로 이동



## 최종 목표

- IDP 5대 Plane 에서 Backstage 포털의 위치를 가른다. 사전 빌드 컨테이너 배포, Split DNS, Istio `Gateway`, 최소 권한 `ClusterRole` 경계를 설명한다.
- Crossplane `AppInfra` `XRD`·`Composition` 으로 GCP(GCS·GSA)와 인클러스터 PVC DB·`Secret` 을 구현한다. 자체 `SharedInformer` 동적 프로비저너와 선언형 조정 루프 경계를 비교한다.
- Backstage Scaffolder 로 앱·매니페스트 PR, `conftest`, Argo CD `ApplicationSet` 까지 E2E 를 구축한다. 수작업 티켓 대비 온보딩 단계 수와 첫 `200 OK` 리드 타임을 계측한다.
- Golden Path 탈출구(Escape Hatch)와 보안 하한선(PR `conftest`, `privileged` 는 PSA 이중 차단)을 검증한다. Crossplane `Synced=False`·`finalizer` 교착과 `IAP` 전용 폴링·PR 상태 감지 기반 Preview 환경 자동 회수를 진단한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+4d) | - | 연속 착수는 선행 트랙 완주 시 `destroy` 를 유예하고 `auto-stop` 으로 유지·인계한 경우에만 적용한다. 이때 GCP `k8s-cluster` 를 일반망(`enable_airgap=false`)으로 복귀시키고 임시 리소스를 정리해 이어받는다. 휴지기 `destroy` 뒤 단독 착수하면 `terraform apply` 와 `k8s-practice-manifest` 부트스트랩(`scripts/`·App-of-Apps)을 재적용한다. 이어서 사설 루트/중간 CA 재발급(또는 보관 키 복원)과 Harbor 재구축·내부 Helm OCI 차트 재발행까지 복원한 뒤 Backstage 를 배포한다. 부트스트랩 시 App-of-Apps 앞 `sync-wave` 로 `ServiceMonitor` CRD 를 선행 설치한다. 설치에는 `prometheus-operator-crds` 차트를 쓴다. 그래야 `observability-slo` 미수행 상태에서도 G3 PR 이 동기화 실패 없이 배포된다. Node.js 빌드는 VM 메모리 스파이크를 막으려 CI 나 로컬에서 이미지로 미리 굽고 워커에는 런타임 컨테이너만 올린다. `bastion` `bind9`(`backstage.*.internal`)과 Istio `Gateway` 로 노출하고 GitHub App 을 연동한다. `demo-app`·`pixel-town`·`multicluster-catalog` 와 인프라를 `catalog-info.yaml`(`Domain`·`System`·`Component`·`API`·`Resource`) 소유권 그래프로 등록한다. `secrets` 를 뺀 읽기 전용 `ClusterRole` 로 K8s 플러그인 상태 조회와 Permission Framework 차단 경계를 검증한다. |
| **G2** | 2주차 전반 (+9d) | - | Crossplane 에 Provider 전용 최소 권한 GSA 자격증명 `Secret` 을 연결한다. 노드 VM SA 는 `compute` 스코프에 한정돼 있어 자격증명을 분리한다. 이어서 `AppInfra` `XRD`·`Composition` 을 구현한다. 단일 XR 선언으로 GCS 버킷(`uniformBucketLevelAccess`)과 전용 GSA IAM 바인딩(고정비 `$0`)을 프로비저닝한다. Crossplane v2 XRD 는 `spec.scope: Cluster` 로 두어 격리 `Namespace` 까지 합성한다. 같은 XR 로 `Namespace` `PodSecurity` 와 `pd-standard` PVC 기반 DB 를 묶는다. 접속 `Secret` 까지 동시 수렴(`READY=True`)함을 실측한다. GCP IAM 권한 누락 시 `Synced=False` 백오프와 삭제 시 고아 버킷·`finalizer` 교착을 직접 재현해 복구한다. `k8s-multicluster-control` G1 자체 `SharedInformer` 동적 프로비저너와 선언형 Crossplane 조정 루프의 제어 경계를 비교 검증한다. |
| **G3** | 2주차 후반~3주차 전반 (+15d) | - | Backstage Software Template(Scaffolder) 실행 한 번으로 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app) 에 앱 스켈레톤, Reusable CI, `catalog-info.yaml` 을 생성한다. 이어 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest) 의 `apps/<신규>/` 에 표준 Helm 차트(Harbor OCI 버전 핀), `AppInfra` XR, `NetworkPolicy`, `ServiceMonitor` PR 을 자동 생성한다. `helm diff` 와 OPA/`conftest` PR 게이트를 통과·병합한 뒤 Argo CD `ApplicationSet`(Git Directory Generator) 자동 감지와 GCP 배포까지 Golden Path E2E 를 완주한다. 수작업 티켓 흐름 대비 온보딩 단계 수와 첫 `200 OK` 리드 타임을 정량 계측한다. 배포 가시성은 CI 동기 호출 대신 EventBridge→Lambda 비동기 소비와 배포 키 선점·순서 검사로 격리해 단일 Slack 메시지 갱신 경합과 알림 장애 전파를 차단한다. |
| **G4** | 3주차 (+21d) | - | Golden Path 탈출구(Escape Hatch) 경계 실험으로 타임아웃·환경변수 override 같은 허용 설정의 통과를 확인한다. `privileged` 파드는 PR `conftest` 와 클러스터 PSA 이중 관문에서 차단한다. 퍼블릭 GCS 버킷·`latest` 태그·필수 라벨 누락은 PR `conftest` 게이트에서 차단한다(Admission 강제는 Kyverno·`ValidatingAdmissionPolicy` 역할). 공인 인바운드 미개방(`IAP` 전용) 경계를 유지한 채 임시 Preview 환경 PR 종료를 포착한다. Argo Events(`Calendar`/GitHub API 폴링 또는 내부 웹훅 릴레이)와 Argo CD `ApplicationSet` PR Generator 상태 감지를 쓴다. PR 종료 시 Argo Events `Sensor` 가 Preview 환경 정리 `Workflow` DAG(`onExit` 후처리 포함)를 제출한다. DAG 는 매니페스트 정리·Argo CD Prune·Crossplane XR·임시 네임스페이스를 자동 회수한다. `ttlStrategy` 는 완료된 `Workflow` 객체만 정리하도록 역할을 가른다. Argo Workflows 운영 함정으로 `activeDeadlineSeconds` 와 짧은 `retryStrategy.backoff.maxDuration` 병용 시 재시도 중 `opts.executionDeadline` 이 덮어써져 `exit status 143` 으로 조기 종료되는 현상을 재현·교정한다. IDP 설계와 제어 경계를 3분 구두 방어로 마감한다. 후속 연속 트랙이 있으면 `auto-stop` 상태로 인계한다. 휴지기에는 먼저 Argo CD 루트(App-of-Apps·`ApplicationSet`) 수준에서 `selfHeal`·자동 동기화를 중지한다. 개별 하위 `Application` 수정은 되돌려지므로 루트에서 재생성을 막는다. 그다음 Crossplane XR(버킷·GSA)과 동적 PVC 를 삭제한다. GCE 디스크·외부 클라우드 리소스 잔존 `0`건을 확인한 뒤 `terraform destroy` 해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · Backstage 카탈로그·노출·권한 경계 (G1)**
  - [platform/01-01](../../../07_devops/docs/platform/01-01.DevOps·SRE·플랫폼%20엔지니어링.md) — DevOps·SRE·플랫폼 엔지니어링 층위와 포털 경계
  - [platform/01-02](../../../07_devops/docs/platform/01-02.IDP·셀프서비스·Golden%20Path.md) — Platform as a Product·IDP 5대 Plane·Golden Path 설계
  - [network/02-01](../../../02_os/docs/network/02-01.bind9·Split%20DNS.md) — `bastion` `bind9` 내부 영역과 Split DNS 노출
  - [istio/03-02](../../../08_cloud/docs/istio/03-02.Gateway·TLS%20종료·ext-authz.md) — Istio `Gateway` 노출과 앞단 인증 경계
  - [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — `secrets` 제외 읽기 전용 `ClusterRole`·워크로드 신원
  - `07_devops/docs/platform/02-01` (작성 예정) — Backstage 카탈로그·GitHub App·권한 경계
- **2단계 · Crossplane 복합 API·GCP 수렴·교착 복구 (G2)**
  - [iac/03-01](../../../07_devops/docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md) — Crossplane `XRD`·`Composition`·드리프트 복구와 Terraform 경계
  - [kubernetes/architecture/03-01](../../../08_cloud/docs/kubernetes/architecture/03-01.컨트롤%20루프·SSA·Kubebuilder%20Operator%20패턴.md) — 선언형 조정 루프·`finalizer`·`observedGeneration` 수렴 원리
  - [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) — `pd-standard` PVC 바인딩·삭제 지연·볼륨 상태 진단
  - [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) — 외부 시크릿(ESO)·DB 접속 `Secret` 전달 경계
- **3단계 · Scaffolder Golden Path·PR 게이트·ApplicationSet (G3)**
  - [platform/01-03](../../../07_devops/docs/platform/01-03.플랫폼%20성과%20지표·MVP.md) — 온보딩 리드 타임·채택률 지표와 TVP 단계 진화
  - [platform/01-04](../../../07_devops/docs/platform/01-04.Toil%20측정·상한·자동화%20기준.md) — 수작업 티켓 Toil 측정과 셀프서비스 자동화 기준
  - [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) — GitHub Actions OIDC·CI/GitOps 자격증명 통합
  - [helm/01-04](../../../07_devops/docs/helm/01-04.Helm%20values%20스키마·Diff%20검증.md) — `values.schema.json` 과 PR `helm diff` 게이트
  - [governance/OPA·conftest](../../../07_devops/docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) — OPA/`conftest` PR 정책 게이트와 예외 운영
  - [kubernetes/networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md) — 표준 `NetworkPolicy` 기본 격리 내장
  - [argocd-up-and-running/04-01](../../../07_devops/book/argocd-up-and-running/04-01.Application%20관리하기%20—%20소스·대상·Helm·Kustomize%20와%20삭제·finalizer.md) — Argo CD 선언 동기화·Prune·삭제 `finalizer`
  - `07_devops/docs/platform/02-02` (작성 예정) — Backstage Scaffolder 템플릿·Golden Path 운영
- **4단계 · Escape Hatch 이중 차단·PR 종료·TTL 회수 (G4)**
  - [security/02-01](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity·securityContext·PSA.md) — PSA `baseline`·`restricted` 클러스터 보안 하한선 강제
  - [platform/03-01](../../../07_devops/docs/platform/03-01.API·Event%20기반%20운영%20자동화%20패턴.md) — Webhook 서명·멱등 실행·EventBridge→Lambda 배포 알림 격리·안전장치
  - [platform/03-02](../../../07_devops/docs/platform/03-02.Argo%20Events·Argo%20Workflows.md) — `EventSource`·`Sensor`·DAG·`onExit` 정리와 `maxDuration` override(`exit 143`)

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 환경 승격·Kargo | [gitops/02-01](../../../07_devops/docs/gitops/02-01.환경%20승격과%20Kargo%20—%20저장소%20구조와%20승격의%20역할%20나눔.md) · [gitops/02-02](../../../07_devops/docs/gitops/02-02.Kargo%20Warehouse·Freight·Stage%20—%20소스%20감시에서%20승격%20검증까지.md) | Golden Path 이후 다환경 이미지 digest 승격을 Kargo 로 확장할 때 |
| 불변 digest·Admission | [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) · [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) | `latest` 차단 이후 digest 승격과 Kyverno Admission 정책을 대조할 때 |
| 멀티클러스터·Watch 대조 | [kubernetes/api/04-01](../../../08_cloud/docs/kubernetes/api/04-01.List-Watch·Informer·resourceVersion과%20410%20Gone.md) · [k8s-multicluster-control](../k8s-multicluster-control/goal.md) | 자체 `SharedInformer` 동적 프로비저너와 Crossplane 조정 루프 경계를 비교할 때 |
| 선행 기반 트랙 | [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) · [security-pki-mtls](../security-pki-mtls/goal.md) · [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) | 인계·재적용할 GCP `k8s-cluster`, Harbor OCI 차트·ESO·PSA, Reusable CI·`conftest` 설정을 대조할 때 |
| 관측 확장 연계 | [observability-slo](../observability-slo/goal.md) · [opentelemetry/01-01](../../../06_observability/docs/opentelemetry/01-01.OTel%20Operator%20자동계측·Collector%20샘플링.md) | Golden Path `ServiceMonitor`·OTel 계측을 차기 관측 트랙으로 인계할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - CNCF Platforms White Paper (TAG App Delivery) · Spotify Golden Paths
  - Backstage Docs (Software Catalog·Scaffolder·K8s Plugin·Permission Framework)
  - Crossplane Docs (`XRD`·`Composition`·Functions·Upbound GCP Provider·`finalizer`)
  - Argo CD `ApplicationSet` (Git Directory Generator) · Argo Events · Argo Workflows Docs
  - Open Policy Agent (Rego) · `conftest` · Kubernetes Pod Security Admission(PSA) Docs
- **실습 환경·저장소**
  - 선행 기반: 단기 1·2의 Argo CD·Istio·Split DNS·Harbor OCI·ESO·PSA 를 쓴다. 중기 1의 Reusable CI·`conftest` 도 쓴다.
  - 클러스터 인계: 연속 착수는 선행 트랙이 `destroy` 를 유예하고 `auto-stop` 으로 유지·인계한 경우다. 이때 일반망(`enable_airgap=false`)으로 돌리고 임시 리소스를 지워 이어받는다. 단독 착수면 `terraform apply` 와 `k8s-practice-manifest` 부트스트랩(`scripts/`·App-of-Apps)을 재적용한다. 사설 루트/중간 CA 재발급(또는 보관 키 복원)과 Harbor 재구축·내부 Helm OCI 차트 재발행도 함께 복원한다.
  - GCP 사양: `bastion` `e2-small`·`master` `e2-medium`·`worker` `e2-standard-4`(Spot)다. `worker_count` 는 가변이다. `pd-standard`·`enable_pd_csi_iam=true` 와 일일 자동 정지 타이머로 월 ₩50,000 상한을 지킨다.
  - 빌드·정리 가드: Backstage Node.js 빌드는 VM 메모리 스파이크를 막으려 CI 나 로컬에서 이미지로 구워 올린다. 워커에는 런타임 컨테이너만 배포한다. 완주 뒤 연속 트랙이 있으면 `auto-stop` 으로 인계한다. 휴지기에는 먼저 Argo CD 루트(App-of-Apps·`ApplicationSet`) 수준에서 `selfHeal`·자동 동기화를 중지한다. 개별 하위 `Application` 수정은 되돌려지므로 루트에서 재생성을 막는다. 이어서 Crossplane XR(버킷·GSA)과 동적 PVC 를 삭제한다. GCE 디스크·외부 클라우드 리소스 잔존 `0`건을 확인한 뒤 `terraform destroy` 해 고정비 `$0` 으로 복귀한다.
  - `k8s-practice-app` `idp-portal/` (구현 예정) — Backstage 이미지·Scaffolder 템플릿·카탈로그
  - `k8s-practice-manifest` `platform/backstage/` (구현 예정) — 포털·`ApplicationSet`·Argo Events
  - `k8s-practice-manifest` `platform/crossplane/` (구현 예정) — `AppInfra` XRD·Composition·GCP
- **제외 범위**
  - Cloud SQL 같은 시간당 과금 관리형 DB 상시 생성은 제외한다. 대신 고정비 `$0` GCS 버킷·GSA IAM 과 인클러스터 `pd-standard` PVC DB 로 검증한다.
  - 대규모 멀티 테넌트 상용 IDP SaaS 와 Backstage 커스텀 프론트엔드 플러그인 대량 개발은 제외한다.
  - 다환경 Kargo 자동 승격 파이프라인과 전사 TechDocs 문서 포털 운영은 이 트랙 범위에서 제외한다.



## 공부 방식

포털 화면만 띄우고 뒤쪽 프로비저닝·정책·회수 자동화를 비우면 셀프서비스가 막혀 카탈로그가 방치된다. 이를 막으려고 인계·재적용으로 복원한 GCP `k8s-cluster` 에서 단계마다 깨뜨리기·정량 계측 루프를 돈다.

- 예측 먼저: `ClusterRole` 거부, `Synced=False` 백오프, `finalizer` 교착과 이중 차단 결과를 실행 전에 적는다.
- E2E·비용 통제: Backstage 는 CI 나 로컬에서 사전 빌드해 배포한다. 고정비 `$0` GCS·GSA 와 `pd-standard` PVC 로 월 ₩50,000 상한을 지킨다.
- 깨뜨리기 실증: 권한 누락, 고아 버킷 교착, 보안 위반 PR 을 직접 일으킨다. `IAP` 전용 폴링·PR 상태 감지로 Preview 종료 연쇄 회수까지 실행해 로그를 남긴다.
- 정량 계측·3분 방어: 수작업 티켓 대비 온보딩 단계 수와 첫 `200 OK` 리드 타임을 잰다. `SharedInformer` 대 Crossplane 경계와 Escape Hatch SLA 를 3분 안에 설명한다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-idp-platform/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-idp-platform/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
