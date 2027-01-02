# 불변 공급망·Kargo 환경 승격

> [상위 방향](../../goal.md)(변하지 않는 근본)을 불변 컨테이너 패키징·공급망 서명·Kargo 환경 승격·Harbor·Helm CRD 운영에 적용한 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-supplychain-promote/` 으로 이동



## 최종 목표

- Fat JAR 재전송과 OS CVE 전수 재빌드 병목을 설명한다. `Golden Dockerfile`·`Jib`·CNB(`pack rebase`) 패치 경계를 수치로 비교한다.
- Git 4중 시크릿 차단과 단일 빌드 `digest` Cosign 서명·SBOM·SLSA 를 구현한다. Kyverno CEL 어드미션으로 미서명·변조 배포를 막는다.
- Kargo `Warehouse`·`Freight`·`Stage` 승격에 PostSync Smoke 를 잇는다. k6 Open-loop 게이트(`exit 99`)로 회귀 릴리스의 `prod` 전파를 막는다.
- Harbor 프로젝트 격리·CVE Allowlist 대체 함정·4계층 GC 경계와 Helm CRD 분리 관리를 진단해 스토리지 고갈과 CR 전소를 예방한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | `dev→stg→prod` 마다 `docker build` 를 반복해 환경별 바이너리가 갈라지는 문제를 재현한다. 바닥 OS(`glibc`·`openssl`) CVE 패치 때 전 앱을 재빌드하는 병목도 확인한다. 동일 Spring Boot 샘플 앱에 `Golden Dockerfile`(`jarmode=tools` 4계층 추출·격리 프로파일 CDS `.jsa`·비root `USER 10001:10001`), `Jib`(무데몬 5계층·`EPOCH` 결정론적 digest·`container.user`), CNB(`pack build`·`pack rebase --publish` L1 `Run Image` 교체) 3경로를 구축한다. 백엔드 `ConfigMap`·`Secret` 과 프론트엔드 `config.js`·nginx `envsubst` 런타임 주입으로 환경 결합을 끊는다. `pack rebase` 는 L1 OS CVE 만 해소하고 L2 JRE·L3 앱 라이브러리(`BOOT-INF/lib`) CVE 는 재빌드가 필요함을 경계 표로 대조한다. 초기 빌드·코드 변경 증분 빌드·OS CVE 패치 리드타임과 전송 레이어 크기, 초기 기동 Cold Start 를 정량 비교한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | 개발자 실수로 시크릿이 커밋·푸시되고 태그 덮어쓰기나 미서명 이미지가 클러스터로 유입되는 공급망 사고를 재현한다. 로컬 `pre-commit`+Gitleaks(`.gitleaks.toml` `[extend] useDefault = true`·규칙별 `condition = "AND"` allowlist), 서버 Push Protection(크기·최초 푸시 우회 한계 점검), CI PR 변경 커밋 스캔(`fetch-depth: 0`·`--baseline-path`·TruffleHog `--fail --fail-on-scan-errors`)과 스케줄 전체 스캔, 유출 대응 Runbook(1순위 즉시 폐기·감사 로그 점검 → 필요 시 `git-filter-repo --sensitive-data-removal`) 4중 방어선을 구축한다. 단일 빌드 `digest`(`repo:tag@sha256:...`)에 `cosign sign`·`cosign attest` 로 서명·SBOM·SLSA Provenance 를 부착하고 `cosign tree` 로 확인한다. 클러스터 입구에 Kyverno CEL `ValidatingPolicy`(레지스트리·digest 고정 강제)와 `ImageValidatingPolicy`(Cosign 서명·증명 검증)를 `Audit`→`Warn`→`Deny` 순으로 전환한다. 이때 `kube-system`·`kyverno` `namespaceSelector` 제외와 Admission 3복제본으로 웹훅 교착을 방어하고 `kyverno apply` CI 사전 검증을 연결한다. 시크릿 커밋·푸시 4중 차단율 `100%` 와 태그 변조·미서명 이미지 Admission 자동 차단율 `100%`(정상 서명 파드 오차단 `0%`)를 실측한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G3** | 3주차 전반 (+16d) | - | Argo CD 가 `Synced`·`Healthy` 를 띄워도 API 계약 결함이나 동시 부하 성능 회귀가 숨은 릴리스가 `prod` 까지 승격되는 사고를 재현한다. Kargo `Warehouse`(이미지 `SemVer`·설정 Git 구독)→`Freight`(이미지 digest+설정 커밋 묶음)→`Stage`(`dev→stg→prod`, 환경별 렌더 브랜치·`argocd-update`·`kargo.akuity.io/authorized-stage`) 자동 승격 파이프라인을 구축한다. `dev`·`stg` 에 Argo CD `PostSync` 스모크 `Job`(`BeforeHookCreation`, `ttlSecondsAfterFinished` 금지, 자동 롤백 부재 확인)과 Kargo `Stage` `spec.verification` `AnalysisTemplate`(`job` Provider)을 연결한다. k6 Open-loop(`ramping-arrival-rate`·`SharedArray` 파라미터화·`thresholds` 에 `http_req_duration` p95·p99·`http_req_failed`·`checks: ['rate>0.99']`·`dropped_iterations`·`abortOnFail`·`delayAbortEval` 선언)을 붙여 위반 시 `exit 99`(`ThresholdsHaveFailed`)로 `status.verifiedIn` 기록을 막는다. `check()` 단독 `exit 0` 조용한 통과 함정과 `-o experimental-prometheus-rw` `--tag testid` 상관 분석도 검증한다. 의도적 API 오류와 지연·성능 회귀 릴리스의 `prod` 승격 자동 차단율 `100%`, 전 환경 동일 `@sha256` digest `100%` 보장(`skopeo copy --all --preserve-digests`·Harbor Replication 포함), PR 승격 검토 단계에 CI `helm template` 기반 병합 전 `desired-vs-desired` 배포 diff 코멘트를 붙인다. Argo CD `live-vs-desired` 경계를 가르고 다층 `values` deep-merge 출처 추적(provenance 주석)도 검증한다. 수동 PR 복사 대비 승격 리드타임 단축을 실증한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 후반 (+21d) | - | Harbor 프로젝트 전용 CVE Allowlist 전환 뒤 시스템 예외 미상속·삭제 누수로 `412` 장애가 나는 상황을 재현한다. 캐시 태그 덮어쓰기로 PV 가 고갈되는 현상과 `templates/` CRD 가 `helm uninstall` 시 CR 을 전소시키는 사고도 함께 재현한다. Harbor Private 프로젝트·쿼터·RBAC 5종·Project Robot Account 2종 분리(CI `Push+Pull` 대 K8s `Pull` 전용)·`auto_scan`+`prevent_vul`(`412`)을 구성한다. `reuse_sys_cve_allowlist = false` 대체 함정과 목록 전체 `ExpiresAt` 만료 절벽을 실측한다. 릴리스 태그(`v*`·`sha-*`)에 Tag Immutability 를 걸고 Tag Retention(`OR` 결합·`DRY RUN`), GC 2시간 유예(`delete_untagged` 시간 조건 없음), REST API v2.0 선택 정리(`a%252Fb` 이중 인코딩·`q=tags=nil`·`"delete_untagged":false`·`"dry_run":true`→`du`·`df` 실회수 확인)로 운영 digest `MANIFEST_UNKNOWN` 없이 PV 를 회수한다. Harbor GC·kubelet Image GC·`docker system prune`·BuildKit `gcpolicy` 4계층 경계를 검증한다. 이어 Helm `crds/` 업그레이드 무시, `templates/` 삭제 시 CR 전소, `helm.sh/resource-policy: keep` 재설치 소유권 충돌을 재현한다. `kubectl apply --server-side`+`helm upgrade --skip-crds`(또는 Argo CD `ServerSideApply=true`·`sync-wave: "-1"`) 분리 관리와 CRD `v1alpha1→v1` 4단계 전환(`status.storedVersions` 패치)으로 `CR 손실 0건` 을 확인한다. 전 구간 3분 구두 방어와 커리어 시나리오 발전 메모를 마친 뒤 실습 리소스를 정리해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 불변 패키징·단일 빌드 digest 설계 (G1)**
  - [artifact/container/02-02](../../../07_devops/docs/artifact/container/02-02.Cloud%20Native%20Buildpacks·Jib·Golden%20Dockerfile.md) — CNB `pack rebase`·Jib 5계층·Golden Dockerfile 비교
  - [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) — Build Once·런타임 설정 분리·Cosign·불변 태그 사슬
- **2단계 · Git 4중 시크릿 차단·서명·Admission 강제 (G2)**
  - [git/03-01](../../../07_devops/docs/git/03-01.pre-commit·Gitleaks·CI%20시크릿%20탐지.md) — `pre-commit`·Gitleaks·Push Protection·CI·유출 Runbook
  - [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) — Admission 파이프라인·Kyverno CEL 정책·웹훅 교착 방어
- **3단계 · Kargo 다환경 승격·PostSync Smoke·k6 성능 게이트 (G3)**
  - [gitops/02-01](../../../07_devops/docs/gitops/02-01.환경%20승격과%20Kargo%20—%20저장소%20구조와%20승격의%20역할%20나눔.md) — Argo CD 동기화와 승격 역할 분리·렌더 브랜치 구조
  - [gitops/02-02](../../../07_devops/docs/gitops/02-02.Kargo%20Warehouse·Freight·Stage%20—%20소스%20감시에서%20승격%20검증까지.md) — `Warehouse`·`Freight`·`Stage`·`verifiedIn` 검증
  - [gitops/01-06](../../../07_devops/docs/gitops/01-06.배포%20후%20검증·smoke·E2E%20게이트.md) — `PostSync`·Rollouts·Kargo 게이트·데이터 격리·Flaky 방어
  - [gitops/01-07](../../../07_devops/docs/gitops/01-07.k6%20부하%20테스트·성능%20회귀%20게이트.md) — k6 Open-loop·`Thresholds` `exit 99`·Prometheus 연계
- **4단계 · Harbor 격리·4계층 GC·Helm CRD 생명주기 (G4)**
  - [artifact/registry/01-03](../../../07_devops/docs/artifact/registry/01-03.Harbor%20프로젝트%20격리와%20접근%20제어.md) — Harbor 격리·Robot 2종 분리·`412` 차단·Allowlist 함정
  - [artifact/registry/01-04](../../../07_devops/docs/artifact/registry/01-04.레지스트리%20보관%20정책·가비지%20컬렉션.md) — Tag Retention·2시간 유예·GC API v2.0·4계층 GC 경계
  - [helm/04-01](../../../07_devops/docs/helm/04-01.Helm%20CRD%20생명주기%20관리.md) — `crds/` 제약·CR 전소·분리 4대 패턴·`storedVersions` 전환

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 컨테이너 구조·원격 캐시 | [artifact/container/01-05](../../../07_devops/docs/artifact/container/01-05.빌드%20캐시·원격%20레지스트리·PV%20관리.md) · [artifact/container/03-01](../../../07_devops/docs/artifact/container/03-01.이미지%20구조·digest.md) | BuildKit 원격 캐시·빌더 `gcpolicy` 나 OCI index·manifest·layer 해시 사슬을 깊게 확인할 때 |
| 서명·스캔·레지스트리 복제 | [cmd/image/cosign](../../../07_devops/docs/cmd/image/cosign.md) · [cmd/image/trivy](../../../07_devops/docs/cmd/image/trivy.md) · [artifact/registry/01-01](../../../07_devops/docs/artifact/registry/01-01.레지스트리%20복제·프록시%20캐시.md) | `cosign sign`/`attest`/`tree` 명령, Trivy 옵션, Harbor Replication 서명 동반 복제를 대조할 때 |
| GitOps 롤백·Sync Wave | [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) · [gitops/01-05](../../../07_devops/docs/gitops/01-05.배포%20순서·Sync%20Wave·Health%20경계.md) | `PostSync` 실패 뒤 Git 롤백 절차나 CRD·앱 Sync Wave 적용 순서를 확인할 때 |
| Helm 보안·차트 서명·편입 | [helm/04-02](../../../07_devops/docs/helm/04-02.Helm%20보안·시크릿·차트%20서명.md) · [helm/04-03](../../../07_devops/docs/helm/04-03.Helm%20리소스%20편입·마이그레이션.md) | Helm `values` 평문 시크릿 차단·OCI 차트 서명이나 기존 CRD·리소스 소유권 편입을 다룰 때 |
| 인접 트랙 경계 | [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) · [k8s-ops-advanced](../k8s-ops-advanced/goal.md) · [security-pki-mtls](../security-pki-mtls/goal.md) · [cicd-idp-platform](../cicd-idp-platform/goal.md) | OIDC·AI 하네스, Argo Rollouts 카나리, 폐쇄망 Harbor 초기 구축, Backstage·Crossplane 과의 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Cloud Native Buildpacks Spec(0.15)·`pack` CLI · Jib Docs
  - Spring Boot Container Images(`jarmode=tools`·CDS·AOT)
  - OCI Image·Distribution Spec(v1.1.1) · Sigstore Cosign · SLSA(v1.2)
  - Gitleaks · TruffleHog · GitHub·GitLab Push Protection Docs
  - Kubernetes Dynamic Admission · Kyverno(`policies.kyverno.io/v1`)
  - Akuity Kargo Docs · Argo CD Sync Waves · Grafana k6(`Thresholds`)
  - Harbor Docs(RBAC·Allowlist·Retention·GC API v2.0) · Helm CRD Docs
- **실습 환경·저장소**
  - 선행 기반: GCP `k8s-cluster`(3VM, `pd-standard`, 월 ₩50,000 상한)와 Argo CD·Harbor 를 쓴다.
  - 정리 절차: 휴지기에는 Argo CD 루트 동기화를 멈추고 PVC 삭제 뒤 `terraform destroy` 한다.
  - 앱 3경로·훅·k6 스크립트는 `k8s-practice-app`(`supplychain/`, 구현 예정)에 둔다.
  - 승격·정책·Harbor·CRD 랩은 `k8s-practice-manifest`(`labs/supplychain-promote/`, 구현 예정)에 둔다.
- **제외 범위**
  - GitHub Actions OIDC·Terraform·Ansible 비교·AI 에이전트 하네스는 [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) 소관이다.
  - Argo Rollouts 카나리 트래픽 분할과 자동 롤백은 [k8s-ops-advanced](../k8s-ops-advanced/goal.md) 소관이다.
  - 폐쇄망 Harbor 초기 구축과 사설 2계층 CA·Istio mTLS 는 [security-pki-mtls](../security-pki-mtls/goal.md) 소관이다.
  - Backstage 포털·Crossplane Golden Path 셀프서비스는 [cicd-idp-platform](../cicd-idp-platform/goal.md) 소관이다.



## 공부 방식

정상 빌드·배포 경로만 따라 치면 재빌드 폭탄과 미서명 배포, CRD 전소 사고를 실전에서 못 막는다. 이를 막으려고 사고 재현 → 가드레일 구축 → 정량 실측 → 3분 방어 루프를 돈다.

- 예측 먼저: `pack rebase` 범위와 Kyverno 교착 조건을 실행 전 적는다. k6 `check()` 함정과 Harbor Allowlist 분기도 자답한다.
- 깨뜨리기 실증: 시크릿 푸시, 미서명 배포, 지연 릴리스 승격을 직접 일으킨다. `templates/` CRD 삭제까지 재현해 차단 로그를 남긴다.
- 정량 대조: 3경로 패치 리드타임과 Admission 차단율 `100%` 를 표로 남긴다. `prod` 회귀 차단율 `100%` 와 `CR 손실 0건` 도 기록한다.
- 구두 방어·비용 마감: 단계별 3분 구두 방어와 커리어 시나리오 발전 메모를 기록한다. 사흘 뒤 블라인드 드릴로 복기하고 휴지기에는 즉시 `terraform destroy` 해 고정비 `$0` 을 지킨다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-supplychain-promote/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-supplychain-promote/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
