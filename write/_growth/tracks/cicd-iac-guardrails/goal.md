# IaC·공급망 CI/CD·가드레일

> [상위 방향](../../goal.md)을 DevOps·SRE·인프라 역량 강화 중기 1순위인 IaC·공급망 CI/CD·실행 계층 가드레일에 적용한다. [security-pki-mtls](../security-pki-mtls/goal.md) 완주 뒤 Terraform·AWS 소규모 실증·GitHub Actions·공급망 보안·AI-Ops 가드레일 공백을 메운다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-iac-guardrails/` 으로 이동



## 최종 목표

- Terraform 계층 모듈·Remote State 잠금·드리프트 감지를 GCP 와 소규모 AWS 환경에서 직접 검증한다.
- ForceNew·In-Place 경계, Blast Radius 분리, State 평문 비밀 방어 기준을 3분 안에 말로 설명한다.
- GitHub Actions Reusable Workflows(OIDC)와 원격 캐시 벤치마크를 `k8s-practice-app`(앱 CI)과 `k8s-practice-manifest`(플랫폼·인프라)에서 E2E 로 증명한다.
- Trivy·Syft SBOM·Cosign 공급망 보안 게이트로 이미지 취약점·서명 검증을 자동화한다.
- 읽기 전용 RBAC·`fail-closed` 훅·OPA/`conftest` 실행 계층 물리 차단을 구현하고 차단율·오차단율을 계측한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | GCP 실습 인프라 모듈을 네트워크·컴퓨트 계층으로 분리한다. GCS Remote State 잠금, `terraform plan -detailed-exitcode` 드리프트 감지, `metadata_startup_script` 대 `metadata` ForceNew 경계를 실측하고 검증 직후 `destroy` 한다. Ansible Playbook(Role·변수·멱등성)과 Kubespray 온프렘 HA(`Master 3 · Worker N, etcd 3 멤버`) 구조를 대조해 프로비저닝(Terraform)·구성 관리(Ansible)·선언형 동기화(Helm·Argo CD) 3층 책임 경계를 정리한다. Packer 불변 이미지(Build-time)와 런타임 allowlist 주입 경계도 함께 대조한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 후반 (+8d) | - | AWS 소규모 Terraform PoC(VPC·서브넷·SG/NACL·최소 권한 IAM·S3 네이티브 잠금 `use_lockfile = true`)를 당일 `plan → apply → 드리프트 확인 → destroy` 로 1회 실측한다. Terraform `ephemeral` 리소스와 write-only 속성(`_wo`·`_wo_version`)으로 State 내 평문 비밀 제거를 검증한다. Packer 불변 Golden Image 와 CodeDeploy·Parameter Store allowlist 런타임 주입 경계를 정리하고, 비운영 NAT 게이트웨이·VPC Endpoint 고정비 점검 기준을 함께 확인한다. GCP 와 1:1 매핑을 정리하고 경력 기재 제외 및 학습·PoC 방어선을 명시한다. 3분 구두 방어와 이력서 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 (+15d) | - | GitHub Actions Reusable Workflows(`workflow_call`·OIDC)와 Git SHA/digest 불변 태그 파이프라인을 구축한다. BuildKit 레지스트리 캐시 `mode=min` 대 `mode=max` 와 Gradle Remote Build Cache 콜드/웜 p50·p95·적중률을 정량 벤치마크한다. Gradle `SNAPSHOT` 내부 공용 라이브러리 변경 미반영 시 `dependencyInsight` 역추적과 `cacheChangingModulesFor`·`--refresh-dependencies` 캐시 갱신 경계를 확인한다. 빌더 삭제·재생성(`docker buildx rm`·동적 Pod) 시 로컬 캐시가 사라지는 것을 확인하고 원격 캐시 `mode=min`·`mode=max` 의 재빌드 적중률을 대조한다. 고정 빌더명 동시 빌드 Race Condition 을 재현한 뒤 `disableConcurrentBuilds()`·실행별 고유 빌더명·Kubernetes Pod 빌더 3안을 비교 검증한다. 이때 `disableConcurrentBuilds()` 는 같은 job(멀티브랜치는 브랜치별 job)의 동시 실행만 막는 경계를 함께 확인한다. 프론트엔드 `Dockerfile` 의존성 파일(`package.json`·`yarn.lock`) 선분리 대 `COPY . .` 캐시 무효화도 비교 실측한다. 모놀리식 멀티모듈 저장소를 `git-filter-repo` 로 커밋 이력 무손실 마이크로서비스 저장소로 분리한다. 분리한 저장소는 내부 아티팩트 저장소 의존성과 오프라인 컨테이너 이미지 번들로 전환해 공급망 흐름을 검증한다. Trivy CVE/Misconfig·Syft SBOM·Cosign 서명 검증 공급망 게이트를 연동한다. 취약점 발견 → 베이스 이미지 `digest` 교체 → 재빌드·재배포 → 재검사를 한 번 완주한다. 서비스 유형별 `Jenkinsfile` 의 중복을 버전 고정 Shared Library 로 묶고, 컨트롤러 설정은 JCasC, 빌드는 동적 Pod 로 재현해 GitHub Actions 재사용 워크플로와 비교한다. Jenkins 동적 Kubernetes `PodTemplate` 에이전트 운영 시 JNLP5 WebSocket/TCP 연결 단절로 남는 고아(Orphan) 빌드 Pod 자동 회수(GC)·동시 빌드 파드 상한(`containerCap`)·빌드 전용 네임스페이스 최소 권한 RBAC 격리를 검증한다. 선언형 정본(JCasC + Projected Secret) 대 UI 수동 변경 충돌 실험도 수행한다. UI 에서 관리자 비밀번호·설정을 수동 변경한 뒤 무관한 파드 템플릿 변경(`kubectl set env` 등)으로 재기동해 선언 대상만 덮어써지는 설정 회귀를 재현한다. `kubectl get pvc`(`Bound`)·파드 `spec.volumes` 마운트·`stat` mtime 대조로 `emptyDir` 유실 가설을 기각한 뒤 단일 정본 소유권을 정립한다. 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 (+21d) | - | AI 운영 에이전트 결정적 하네스 6축과 CI 파이프라인 실행 계층 물리 차단 PoC 를 구현한다. 읽기 전용 `ServiceAccount` RBAC(Secret 제외)와 상태 갱신 원자 롤백 단위 테스트를 검증한다. 허용 경로 밖 파일 쓰기·비허용 서브에이전트 호출·자체 셸 렉서(상태 머신 기반 정적 명령 검사) 기반 파괴 명령을 차단하고 상태 불일치·미확정 구문 시 `fail-closed` exit 2 로 막는 `PreToolUse` 훅과 검증 게이트 미실행 종료를 막는 `Stop` 라이프사이클 훅을 구현해 단위 테스트로 검증한다. 서드파티 플러그인·MCP 서버의 자동 실행 진입점·숨은 유니코드·이미지 메타데이터·심볼릭 링크 탈출을 검사하는 정적 보안 감사기(정규식 미탐 한계 포함)를 검증한다. `pre-commit` 종료코드와 통과 문구 이중 검증 관문 및 정적·행동 회귀 평가(Eval·반복 분산 한계 포함)를 검증한다. 호출 수×평균 컨텍스트 크기 계측을 근거로 제어 평면(판정 줄 읽기·임계 교대·실행 전 handoff 정적 검사) 대 실행 평면 격리 구조를 정리한다. 결정적 훅 가드레일과 AI Native 4원칙·완료 검증 루브릭 기반 자기 교정 루프(탐색·실행·검증·목표 재정렬 및 사람 개입 경계)를 대조한다. 무인 헤드리스 LLM 배치에서 도구 전면 `deny`·2단계 최소 권한 분리·`--json-schema` 고정·외부 전송 전 `fail-closed` 유출 필터·미신뢰 데이터 프롬프트 주입 방어를 검증한다. Alertmanager·메신저 장애 알림 페이로드를 받아 읽기 전용 클러스터 증거 수집 → 원인 가설 분기 → 런북·보고서 초안 생성까지 자동화한다. 이때 변경·파괴 명령은 실행 계층에서 `fail-closed` 로 차단하는 AI 보조 장애 대응 워크플로우를 검증한다. OPA/`conftest` CI Policy-as-Code로 외부 이미지·`latest`·취약 설정 차단율과 오차단율을 계측한다. 차단 정책 세트에 RWO 볼륨 마운트 워크로드의 `strategy.type: Recreate` 또는 `RollingUpdate`(`maxSurge: 0`) 및 `CronJob` 의 `concurrencyPolicy: Forbid`·`spec.jobTemplate.spec.activeDeadlineSeconds` 규칙을 추가한다. Helm values JVM 옵션 병합 시 values 재정의로 기본 힙 옵션이 빠지는 것을 탐지하는 규칙도 넣어 함께 검증한다. 3분 구두 방어와 시나리오 발전 메모를 마친다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · GCP Terraform 계층 모듈·Remote State·드리프트 (G1)**
  - [iac/01-01](../../../07_devops/docs/iac/01-01.Terraform%20State·Module·비밀%20관리.md) — Terraform State 잠금·계층 모듈·비밀 방어
  - [iac/01-02](../../../07_devops/docs/iac/01-02.Atlantis·IaC%20PR%20GitOps와%20드리프트%20제어.md) — IaC PR GitOps 흐름과 드리프트 제어
  - [iac/02-01](../../../07_devops/docs/iac/02-01.Ansible%20아키텍처·Inventory·멱등성.md) — Ansible Agentless 구조·Inventory·변수 우선순위·멱등성
  - [iac/02-02](../../../07_devops/docs/iac/02-02.Ansible%20Role·Vault·대규모%20운영%20패턴.md) — Ansible Role·Vault 기밀 관리·대규모 운영 패턴
  - [fdsd/02-01](../../../07_devops/book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md) — IaC 설계 원칙과 상태 관리 기초
  - [fdsd/06-01](../../../07_devops/book/fdsd_fundamentals-devops/06-01.How%20to%20Work%20with%20Multiple%20Teams%20and%20Environments.md) — 환경 분리와 Blast Radius 경계
- **2단계 · AWS 소규모 Terraform PoC·GCP 1:1 매핑 (G2)**
  - [networking-and-kubernetes/06-01](../../../08_cloud/book/networking-and-kubernetes/06-01.AWS%20네트워킹과%20EKS%20—%20VPC%20부품으로%20조립하는%20클러스터.md) — AWS VPC·서브넷·SG/NACL 5가지 차이
  - [public-cloud/04-01.AWS 비용 최적화](../../../08_cloud/docs/public-cloud/04-01.AWS%20비용%20최적화·태깅.md) — 태깅·단일 PoC 비용 통제·비운영 NAT/VPC Endpoint 고정비 점검 기준
  - [iac/04-01](../../../07_devops/docs/iac/04-01.Packer%20불변%20이미지·CodeDeploy%20런타임%20주입.md) — Packer 불변 Golden Image 와 CodeDeploy·Parameter Store allowlist 런타임 주입 경계
  - [public-cloud/02-02.GCP IAP·AWS SSM](../../../08_cloud/docs/public-cloud/02-02.GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) — GCP·AWS 접근 제어 1:1 대조
  - [fdsd/08-01](../../../07_devops/book/fdsd_fundamentals-devops/08-01.How%20to%20Secure%20Communication%20and%20Storage.md) — 최소 권한 IAM·전송/저장 보안
- **3단계 · GitHub Actions OIDC·원격 캐시·공급망 게이트·Jenkins 표준화 (G3)**
  - [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) — OIDC 단기 토큰과 CI/CD 자격증명 통합
  - [artifact/container/01-05](../../../07_devops/docs/artifact/container/01-05.빌드%20캐시·원격%20레지스트리·PV%20관리.md) — BuildKit 원격 레지스트리 캐시(`mode=min`/`max`)
  - [artifact/container/03-01](../../../07_devops/docs/artifact/container/03-01.이미지%20구조·digest.md) — 불변 digest 와 레이어 구조
  - [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) — 같은 digest 기반 환경 승격
  - [gradle/04-02](../../../07_devops/docs/gradle/04-02.Build%20Cache%20심화.md) — Gradle Remote Build Cache 적중 조건·계측
  - [cmd/image/trivy](../../../07_devops/docs/cmd/image/trivy.md) — Trivy CVE·Misconfig 스캔 참조 시트
  - [cmd/image/cosign](../../../07_devops/docs/cmd/image/cosign.md) — Cosign 서명·검증 참조 시트
  - [fdsd/05-01](../../../07_devops/book/fdsd_fundamentals-devops/05-01.How%20to%20Set%20Up%20CI%20CD.md) — CI/CD 파이프라인 구성 원칙
  - [jenkins/05-02](../../../07_devops/docs/jenkins/05-02.Shared%20Library.md) — 공통 파이프라인 분리(`vars/`·`src/`·`resources/`), 버전 고정, Trusted/Sandbox 경계
  - [jenkins/07-01](../../../07_devops/docs/jenkins/07-01.K8s%20위%20Jenkins·동적%20Pod.md) — Helm 차트와 JCasC 경계, 동적 Pod 생성·연결 흐름, 캐시 볼륨·Agent 격리
  - [jenkins/02-04](../../../07_devops/docs/jenkins/02-04.podRetention·Garbage%20Collection.md) — 고아 빌드 Pod 회수(GC)·`containerCap`·빌드 NS 최소 권한 RBAC
  - [jenkins/07-02](../../../07_devops/docs/jenkins/07-02.설정을%20코드로%20관리하는%20JCasC.md) — 전역 설정의 YAML 코드화, reload·재기동 재적용, 외부 Secret 치환과 엄격 모드
- **4단계 · 실행 계층 물리 차단·Policy-as-Code 가드레일 (G4)**
  - [governance/OPA·conftest](../../../07_devops/docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) — OPA/`conftest` CI 정책 게이트
  - [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) — 취약점 위험도 판정과 차단 기준
  - [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — 읽기 전용 `ServiceAccount` RBAC 최소 권한
  - [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) — Admission 단계 정책 강제 비교
  - [claude-code/04-01](../../../10_AI/docs/claude-code/04-01.Hooks.md) — `PreToolUse` `fail-closed` 훅 실행 경계
  - [claude-code/04-02](../../../10_AI/docs/claude-code/04-02.Plugins.md) — 플러그인 매니페스트·유통·보안 격리
  - [claude-code/05-02](../../../10_AI/docs/claude-code/05-02.Planning%20Mode·Extended%20Thinking·Auto%20Mode·Permission%20Modes·Sandboxing.md) — 권한 모드·자동 분류기·OS 샌드박스 격리
  - [claude-code/05-03](../../../10_AI/docs/claude-code/05-03.Background%20Tasks·Monitor·Scheduled%20Tasks·Headless%20Mode.md) — 백그라운드 작업·모니터·무인 헤드리스 실행
  - [claude-code/05-04](../../../10_AI/docs/claude-code/05-04.Session%20Management·Git%20Worktrees·Agent%20Teams·Remote%20Control.md) — 세션 분기·Git 워크트리 격리·세션 간 통신
  - [herdr/02-02](../../../10_AI/docs/herdr/02-02.세션%20세%20층%20—%20메인·저장소·작업%20운영%20규칙.md) — 제어·저장소·작업 3층 분리와 보고 규약
  - [agent-harness/01-02](../../../10_AI/docs/agent-harness/01-02.AI%20Native%20인프라%20탐색·자기%20교정%20루프.md) — AI Native 4원칙·완료 검증 루브릭·자기 교정 루프와 사람 개입 경계 대조

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1~2단계 보조 | [iac/03-01](../../../07_devops/docs/iac/03-01.Crossplane%20아키텍처·Composition·Terraform%20비교.md) · [cicd-patterns/10-01](../../../07_devops/book/cicd_cicd-patterns/10-01.Deployment%20Strategies%20Creational%20CICD%20with%20Cloud%20Providers.md) · [public-cloud/02-01.AWS VPC·Transit Gateway·PrivateLink](../../../08_cloud/docs/public-cloud/02-01.AWS%20VPC·Transit%20Gateway·PrivateLink.md) · [public-cloud/04-02.K8s FinOps](../../../08_cloud/docs/public-cloud/04-02.K8s%20FinOps·OpenCost·Right-sizing.md) | Terraform 대 Crossplane 비교, 클라우드별 IaC 패턴, 멀티 VPC·하이브리드 연결, 비용 산정 기준을 대조할 때 |
| 3단계 CI 패턴·Jenkins | [jenkins/06-01](../../../07_devops/docs/jenkins/06-01.인증·인가와%20시크릿.md) · [jenkins/06-02](../../../07_devops/docs/jenkins/06-02.빌드%20격리·공격%20표면.md) · [cicd-patterns/05-01](../../../07_devops/book/cicd_cicd-patterns/05-01.Exploring%20Structural%20CICD%20Design%20Patterns.md) · [cicd-patterns/13-01](../../../07_devops/book/cicd_cicd-patterns/13-01.Exploring%20Anti-Patterns%20for%20CICD%20Design%20Pattern%20Deployments.md) | Jenkins 인증·시크릿·빌드 격리, GitHub Actions Reusable Workflows 와 CI/CD 패턴·안티패턴을 비교할 때 |
| 3단계 캐시·공급망·시크릿 | [cmd/image/buildkit](../../../07_devops/docs/cmd/image/buildkit.md) · [cmd/image/buildx](../../../07_devops/docs/cmd/image/buildx.md) · [gradle/02-03](../../../07_devops/docs/gradle/02-03.의존성%20해석과%20버전%20관리.md) · [gradle/03-01](../../../07_devops/docs/gradle/03-01.저장소와%20캐시.md) · [artifact/container/03-03](../../../07_devops/docs/artifact/container/03-03.레지스트리%20통신·오프라인%20반입.md) · [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) · [secrets/01-03](../../../07_devops/docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) · [git/03-01](../../../07_devops/docs/git/03-01.pre-commit·Gitleaks·CI%20시크릿%20탐지.md) · [cks-study-guide/06-01](../../../08_cloud/book/cks-study-guide/06-01.이미지%20작게%20만들고%20미리%20검사하기%20—%20베이스%20이미지·멀티%20스테이지·Hadolint·Kubesec.md) · [cks-study-guide/06-02](../../../08_cloud/book/cks-study-guide/06-02.믿을%20수%20있는%20이미지만%20들이기%20—%20서명·digest·레지스트리%20허용%20목록·Trivy.md) | BuildKit/Buildx 플래그, Gradle 의존성 해석·`SNAPSHOT` 캐시, 오프라인 이미지 번들, 시크릿 회전·탐지, 이미지 서명·허용 목록, 멀티 스테이지·Hadolint·Kubesec 을 보강할 때 |
| 4단계 GitOps·거버넌스 | [gitops/01-02](../../../07_devops/docs/gitops/01-02.Argo%20CD·Argo%20Rollouts%20—%20동기화·점진적%20배포의%20역할%20나눔.md) · [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) · [gitops/02-01](../../../07_devops/docs/gitops/02-01.환경%20승격과%20Kargo%20—%20저장소%20구조와%20승격의%20역할%20나눔.md) · [argocd/06-02](../../../07_devops/book/argocd-up-and-running/06-02.SSO%20연결과%20RBAC%20—%20Dex·직접%20OIDC·역할과%20정책.md) · [argocd/09-02](../../../07_devops/book/argocd-up-and-running/09-02.SSH%20인증과%20배포%20신뢰%20—%20자격%20증명%20템플릿·GPG%20서명%20검증·Sync%20Impersonation.md) · [governance/변경 관리](../../../07_devops/docs/governance/변경%20관리.md) · [incident-management/02-01](../../../06_observability/docs/incident-management/02-01.메트릭·로그%20상관%20분석과%20AI%20보조%20RCA.md) · [cicd-patterns/11-01](../../../07_devops/book/cicd_cicd-patterns/11-01.Auditing%20and%20Assessment%20of%20Design%20Patterns.md) | GitOps 동기화·롤백·RBAC·서명 검증, AI 보조 RCA, 변경 관리 감사 기준을 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - HashiCorp Terraform Docs(State Locking·`gcs`/`s3` `use_lockfile`·Lifecycle/ForceNew)
  - Google Cloud Terraform Provider · AWS Terraform Provider Docs
  - GitHub Actions Docs(Reusable Workflows `workflow_call`·OIDC Federation)
  - Docker BuildKit Cache Spec · Gradle Build Cache User Manual
  - Aqua Trivy · Anchore Syft(SPDX/CycloneDX SBOM) · Sigstore Cosign Docs
  - Open Policy Agent(Rego) · `conftest` · Kubernetes RBAC Docs
- **실습 코드 저장소**
  - 앱 CI·빌드 캐시 워크플로우는 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app)에서 관리한다. Terraform 모듈(`infra/`)·공급망 게이트·OPA(`platform/`·`scripts/`)·가드레일 훅 PoC(`labs/`)는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)에 둔다.
- **제외 범위**
  - 대규모 AWS 상용 EKS·멀티 어카운트 구축
  - CSAP/ISMS-P 공식 심사 대응
  - 상용 유료 CSPM 도구
  - 분산 빌드 실행 엔진의 백엔드 구현(대기열 정원·DB 락·재시도 상태 머신)은 다루지 않는다.



## 공부 방식

읽고 끝내지 않는다. DevOps·SRE 핵심 공백 해소와 면접 추가 질문 공세 방어를 위해 아래 5단 흐름과 비용·저장소 원칙을 지킨다.

- 예측 먼저 → 구축·관측 → 깨뜨리기 실험 → 증상 역색인 → 사흘 뒤 블라인드 드릴
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모
- 실습 환경·비용: GCP 1모듈 직렬(`apply→완주→destroy`, `pd-standard`, 월 ₩50,000 상한)로 고정비를 최소화한다. AWS 소규모 PoC 는 당일 `apply→검증→destroy` 로 끝낸다.
- 포트폴리오 관리: 실전 수행 코드와 워크플로우는 `k8s-practice-app`(앱 소스·CI)과 `k8s-practice-manifest`(`infra/`, `platform/`, `labs/`, `scripts/`)로 나눠 관리한다. `write/` 에는 개념·검증 기록만 둔다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-iac-guardrails/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-iac-guardrails/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
