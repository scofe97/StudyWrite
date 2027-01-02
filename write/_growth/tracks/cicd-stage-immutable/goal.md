# 불변 Stage·루프 재구축

> [상위 방향](../../goal.md)(변하지 않는 근본)을 불변 VM 이미지·런타임 주입·Stage 재구축과 AI 자기 교정 루프에 적용한 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-stage-immutable/` 으로 이동



## 최종 목표

- 레거시 VM 설정 드리프트 4분류 기준과 부팅 시 중앙 `rsync` 단일 장애점의 결함을 설명한다. Packer 불변 이미지와 CodeDeploy 런타임 주입 경계를 컨테이너 `digest` 승격과 대조한다.
- Packer HCL2·`matrix` 불변 Golden Image 빌드와 CodeDeploy allowlist 렌더링·자동 롤백을 구현한다. 내부망 전용 DNS Proxy 라우팅과 EventBridge→Lambda 단일 메시지 알림 격리를 실증한다.
- 하드코딩 엔드포인트 타임아웃과 allowlist 누락 롤백을 진단한다. 대량 도메인 Stage 검증 3안(치환·MITM·내부 DNS Proxy) 트레이드오프와 NAT·VPC Endpoint 고정비 병목도 짚는다.
- AI Native 4원칙과 완료 검증 루브릭 기반 자기 교정 루프(탐색·실행·검증·목표 재정렬)를 결정적 훅 가드레일과 결합해 자동화 1사이클을 완주한다. 완주 뒤 전 리소스를 `terraform destroy` 해 고정비 `$0` 으로 복귀한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 (+4d) | - | 모의 드리프트 VM 의 실서버 설정을 덤프해 4분류(이미지 포함·배포 시 주입·기존 흔적·검증 필요)로 가른다. 공용 이미지 내 하드코딩 운영 엔드포인트가 Stage 망에서 타임아웃을 유발하는 결함과 부팅 시 중앙 `rsync` 풀링의 단일 장애점·심볼릭 링크 훼손·롤백 불가 한계를 재현한다. HashiCorp Packer HCL2(`packer`·`source`·`build`·`manifest`)와 GitHub Actions `matrix` 병렬 빌드로 공통 실행 기반만 담은 불변 Golden Image 를 생성한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 (+9d) | - | AWS CodeDeploy(또는 동등 라이프사이클 훅 `BeforeInstall`·`AfterInstall`·`ApplicationStart`·`ValidateService`)와 Parameter Store 계층 경로 기반 allowlist 강제 렌더링을 구현한다. 미등록 키·필수 파라미터 누락 시 배포를 즉시 차단하고 `ValidateService` 실패 시 자동 롤백(`DEPLOYMENT_FAILURE`)이 동작함을 실측한다. VM 불변 AMI + 런타임 allowlist 주입 경계를 컨테이너 `Build Once, Deploy Many`(같은 `digest` 승격) 및 EKS `External Secrets` 주입과 비교 정리한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 (+15d) | - | 이기종 Stage 워크로드(EC2·ECS·EKS/Argo CD)의 Build-time·Runtime·롤백 단위와 GitHub Actions OIDC 무키 인증 경계를 정리한다. 대량 고객 도메인 Stage 검증 3안(도메인 접미사 치환 대 내부 DNS + 동적 사설 CA TLS 재서명 MITM 프록시 대 내부망 전용 DNS Proxy)의 보안·감사·단말 통제·HTTPS 검증 한계를 비교한다. 이어서 내부망 전용 DNS Proxy 로 운영 `Host` 라우팅을 실증한다. 배포 알림을 CI 동기 호출에서 EventBridge→Lambda 비동기 소비와 배포 키 선점·순서 검사 기반 단일 Slack 메시지 갱신으로 격리해 경합·장애 전파 차단을 검증한다. Stage 리소스별 고정비를 계측해 NAT 게이트웨이·VPC Endpoint 비중을 특정하고 정리·평일 스케줄링 절감안을 산출한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G4** | 3주차 (+21d) | - | AI Native 4원칙(AI 탐색·사람 결정, 도메인 분할 병렬 세션, 가설→실측 강제, 목표 고정·반복 검증)과 완료 검증 루브릭 기반 자기 교정 루프(탐색·실행·검증·목표 재정렬)를 결정적 `PreToolUse`·`Stop` 훅과 결합한다. 레거시 설정 분류→IaC 검증→문서 갱신 1사이클을 `git worktree` 격리와 비가역 경계 `STATUS: blocked` 사람 관문 규칙 아래 완주한다. 전체 아키텍처 전환(Build-time/Runtime 분리·내부 DNS Proxy·알림 격리·FinOps·자기 교정 루프)을 3분 안에 구두 방어한다. 완주 직후 실습 클라우드 리소스를 전량 `terraform destroy` 해 고정비 `$0` 복귀를 확인한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 드리프트 4분류·Packer 불변 Golden Image (G1)**
  - [iac/04-01](../../../07_devops/docs/iac/04-01.Packer%20불변%20이미지·CodeDeploy%20런타임%20주입.md) — 레거시 드리프트 4분류·`rsync` SPOF 한계·Packer HCL2·`matrix` 병렬 빌드
  - [fdsd/02-01](../../../07_devops/book/fdsd_fundamentals-devops/02-01.How%20to%20Manage%20Your%20Infrastructure%20as%20Code.md) — 불변 인프라와 IaC 기초 원칙
- **2단계 · CodeDeploy 훅·Parameter Store allowlist·자동 롤백 (G2)**
  - [iac/04-01 §3~4](../../../07_devops/docs/iac/04-01.Packer%20불변%20이미지·CodeDeploy%20런타임%20주입.md#3-codedeploy-훅과-런타임-주입) — CodeDeploy 라이프사이클 훅·Parameter Store allowlist 차단·자동 롤백·이기종 경계
  - [artifact/registry/01-02](../../../07_devops/docs/artifact/registry/01-02.같은%20digest%20로%20환경%20승격.md) — 컨테이너 `Build Once, Deploy Many` 와 VM 불변 이미지 대칭
- **3단계 · 내부 DNS Proxy·EventBridge 알림 격리·Stage FinOps (G3)**
  - [network/02-01](../../../02_os/docs/network/02-01.bind9·Split%20DNS.md#대량-커스텀-도메인-stage-검증) — `bind9` Split DNS 와 대량 커스텀 도메인 Stage 검증 3안 트레이드오프
  - [platform/03-01](../../../07_devops/docs/platform/03-01.API·Event%20기반%20운영%20자동화%20패턴.md#배포-알림-이벤트-분리와-단일-메시지-갱신) — EventBridge→Lambda 배포 알림 격리와 단일 Slack 메시지 갱신
  - [public-cloud/04-01](../../../08_cloud/docs/public-cloud/04-01.AWS%20비용%20최적화·태깅.md) — NAT 게이트웨이·VPC Endpoint 고정비 구조와 비운영 스케줄링
- **4단계 · AI Native 4원칙·자기 교정 루프·결정적 가드레일 (G4)**
  - [agent-harness/01-02](../../../10_AI/docs/agent-harness/01-02.AI%20Native%20인프라%20탐색·자기%20교정%20루프.md) — AI Native 4원칙, 완료 검증 루브릭·자기 교정 루프, 병렬 세션과 사람 관문
  - [agent-harness/01-01](../../../10_AI/docs/agent-harness/01-01.AGENTS.md와%20공유%20훅·결정적%20가드레일%20설계.md) — 계층 지침 `AGENTS.md`·`PreToolUse`/`Stop` 공유 훅·결정적 가드레일

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| IaC·가변 구성 비교 | [iac/01-01](../../../07_devops/docs/iac/01-01.Terraform%20State·Module·비밀%20관리.md) · [iac/02-01](../../../07_devops/docs/iac/02-01.Ansible%20아키텍처·Inventory·멱등성.md) | Packer 불변 이미지와 Terraform 프로비저닝·Ansible 가변 구성의 책임 경계를 대조할 때 |
| CI OIDC·외부 시크릿 | [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) · [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) | 정적 키 없는 GitHub Actions OIDC 인증과 EKS `External Secrets` 주입을 보강할 때 |
| VPC·사설 CA·SSL Bump | [public-cloud/02-01](../../../08_cloud/docs/public-cloud/02-01.AWS%20VPC·Transit%20Gateway·PrivateLink.md) · [network/01-05](../../../02_os/docs/network/01-05.사설%20Root%20CA·신뢰%20저장소%20배포.md) · [proxy/04-01](../../../02_os/docs/proxy/04-01.포워드%20프록시·Squid·SSL%20Bump.md) | VPC Endpoint(Gateway 대 Interface) 구조와 동적 사설 CA TLS 재서명(MITM) 통제 비용을 확인할 때 |
| AI 하네스·워크트리·무인 실행 | [claude-code/05-03](../../../10_AI/docs/claude-code/05-03.Background%20Tasks·Monitor·Scheduled%20Tasks·Headless%20Mode.md) · [claude-code/05-04](../../../10_AI/docs/claude-code/05-04.Session%20Management·Git%20Worktrees·Agent%20Teams·Remote%20Control.md) | 화면 밖 무인 실행 옵션과 `git worktree` 병렬 세션 격리 세부를 확인할 때 |
| 인접 트랙 경계 | [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) · [cicd-supplychain-promote](../cicd-supplychain-promote/goal.md) · [network-egress-ztna](../network-egress-ztna/goal.md) | 정규 중기 1순위 IaC·가드레일, 컨테이너 공급망 승격, 아웃바운드 프록시 트랙과 범위를 가를 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - HashiCorp Packer Docs (HCL2 Templates·`amazon-ebs` Builder·Manifest)
  - AWS CodeDeploy (`hooks`·Auto-Rollback) · Systems Manager Parameter Store Docs
  - AWS EventBridge (Retry Policy·DLQ) · VPC NAT Gateway·VPC Endpoints Pricing
  - GitHub Actions (`strategy.matrix`·OIDC) · Anthropic Engineering (Agents·Harnesses)
- **실습 환경·저장소**
  - AWS 단기 PoC 는 당일 `apply→검증→destroy` 로 끝낸다. 월 ₩50,000 상한과 휴지기 고정비 `$0` 을 지킨다.
  - Packer·훅·DNS Proxy·루브릭 랩은 `k8s-practice-manifest`(`labs/stage-immutable/`, 구현 예정)에 둔다.
- **제외 범위**
  - 상시 가동 멀티 어카운트 AWS Stage 와 상용 RDS/EKS 장기 유지는 제외한다.
  - Terraform 계층 모듈·Ansible 기본 비교와 OPA/`conftest` CI 정책 게이트는 [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) 소관이다.
  - 컨테이너 `Dockerfile`/`Jib`/CNB 빌드와 Kargo 다환경 승격은 [cicd-supplychain-promote](../cicd-supplychain-promote/goal.md) 소관이다.



## 공부 방식

드리프트가 쌓인 레거시 서버를 그대로 복제하면 불확실성과 장애 원인까지 새 환경으로 옮겨 간다. 이를 막으려고 결함 재현 → 경계 분리 → 정량 실측 → 3분 방어 루프를 돈다.

- 예측 먼저: 하드코딩 엔드포인트 타임아웃, allowlist 누락 롤백, 사설 CA MITM 대 내부 DNS Proxy 한계를 실행 전 적는다.
- 깨뜨리기 실증: `rsync` SPOF, `ValidateService` 롤백, Slack 경합, 루브릭 실패 분기를 검증한다.
- 정량 대조: 치환 전후 응답 지연, NAT·VPC Endpoint 월 고정비 절감액, 루브릭 차단·수렴 회차를 표로 남긴다.
- 구두 방어·비용 마감: 단계별 3분 구두 방어와 커리어 시나리오 발전 메모를 기록한다. 사흘 뒤 블라인드 드릴로 복기하고 당일 `terraform destroy` 해 고정비 `$0` 을 지킨다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-stage-immutable/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-stage-immutable/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
