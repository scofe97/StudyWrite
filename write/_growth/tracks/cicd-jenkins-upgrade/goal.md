# Jenkins 업그레이드·롤백

> [상위 방향](../../goal.md)(본질 기반 적용)을 Jenkins K8s·Helm·PVC 메이저 업그레이드와 롤백·이관에 적용하는 업무 주도 보조 트랙이다.

## 일정

- **계획 기간**: 2026-12-23 ~ 2027-01-05 (14d)
- **실제 진행**: 2026-12-23 ~ 진행 중 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-jenkins-upgrade/` 으로 이동



## 최종 목표

- Jenkins 메이저 업그레이드 흐름(사전 점검 → 백업 → 전환 → 확인 → 롤백·이관)을 끊김 없이 설명한다.
- 업그레이드가 깨는 네 축(Java 하한·플러그인·JCasC 설정·`JENKINS_HOME` 데이터)을 사전에 진단한다.
- 설치 환경에서 `2.462.3` → `2.580.3` 업그레이드와 R2 롤백 연습을 직접 수행한다.
- 기동·플러그인·에이전트·연동 장애를 보고 복원 범위(R2·R3·forward-fix)를 판단해 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 2026-12-25 | - | Jenkins 메이저 업그레이드 흐름과 깨지는 네 축을 자답으로 설명한다. LTS 릴리스·Java 2+2+2 하한과 Agent JVM·빌드 JVM 분리를 비교한다. 분리 플러그인 14종·`requiredCore`·`ref/plugins` 복사 규칙·차트 옵션 함정을 짚는다. JCasC `excludeClientIPFromCrumb` 기동 실패와 `deprecated: warn` 한계, `JENKINS_HOME` 파일 변경을 설명한다. |
| **G2** | 2026-12-28 | - | `quietDown` 선행·스냅샷/tar/values 3중 백업과 `secrets/master.key` 분리 보관을 설명한다. 이미지만 되돌릴 때(R1) `requiredCore` 로딩이 실패하는 이유를 짚는다. `plugins/` 복원(R2)과 `JENKINS_HOME` 전체 복원(R3)의 `legacyIds`·`users/`·이력 차이와 에이전트 Java 21 비롤백 원칙을 비교한다. 전체 이전·JCasC 재구축·부분 이관 분기 기준을 자답으로 판단한다. |
| **G3** | 2027-01-02 | 2026-12-30 | 설치 환경에서 오프라인 반입 번들 체크섬(`SHA256SUMS`)과 내장 JDK 빌드 번호를 사전 판별한다. 사전 점검(`01-check`) 자동 스크립트·백업·JCasC 선삭제·에이전트 Java 21 선전환을 차례로 수행한다. `plugins/` 대피 뒤 `2.580.3-jdk21` 전환을 마치고 사후 검증(`03-verify` 8항목 `VERDICT`) 자동 스크립트로 전환 결과를 판독한다. 이때 플러그인 149개 활성·빌드·외부 포탈 연동·`JCasC` `config-reload` 사이드카의 `401` 여부와 핫 리로드 실제 적용을 함께 확인한다. 시나리오 승격 기준인 기동 경고 수 변화와 외부 API 호출 출처 분리도 실측해 확인한다. 이어서 `plugins/` 복원과 Helm 롤백(R2)을 직접 연습하고 정상 복귀를 관측 로그로 확인한다. **실측 현황(2026-12-30 완료)**: 비운영 검증 클러스터 Stage 1~5 리허설(`2.580.3-jdk21` 43초 전환·`03-verify` 8/8 PASS·`Jenkins URL` `<jenkinsUrl>` `:2443→:443` 포트 생략 수정 `rev 10→11` `config-reload` 핫 리로드 반영 및 역방향 프록시 경고 해소·WebSocket+Java 21 에이전트 연결 및 UI `Use WebSocket` 체크박스 숨김 확인·플랫폼 연동 API 8종 8/8 PASS·빌드 SUCCESS·R2 복원 43초 및 `users/` 중복 분할·`helm history` `APP VERSION` 함정 확인·완화 옵션 제거 `rev 13` 33초 재전환)을 마치고, 최종 읽기 확인(`rev 13` `03-verify` 8/8 PASS·컨트롤러 `/proc/<PID>/cmdline` 완화 옵션 0건·SSH 에이전트 `online` `Remoting 3386`·`ESTABLISHED` 세션 유지)과 오프라인 반입 번들 154건(`baked.tar` 내부 블롭 15개·플러그인 149개 일치) 및 Linux `x86_64` Corretto `21.0.13.1.2` `java`/`keytool` 컨테이너 실측을 통과했다. (현장 EL 계열 구버전 glibc 호환성은 G4 현장 투입 시 `java -version`으로 최종 확인.) |
| **G4** | 2027-01-05 | - | 설치 환경 리허설과 사내 개발 환경·고객사 폐쇄망 현장 차이를 대조한다. 사전 점검 → 백업 → 전환 → 확인 → 롤백·이관 흐름과 Java4Shell 완화 옵션 해제 조건을 3분 안에 구두 방어한다. 사흘 뒤 블라인드 자답을 통과한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본과 실무 사례를 먼저 소화하고 선택 문서는 막히거나 대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 업그레이드 흐름과 4대 파괴 축 (G1)**
  - [jenkins/07-04](../../../07_devops/docs/jenkins/07-04.버전%20업그레이드%20경로·롤백%20전략.md) — LTS 릴리스·Java 하한·코어 파괴 축(JVM·분리 플러그인·JCasC 폐기 속성·`requiredCore`)·플러그인 굽기·배포 실행
  - [jenkins/01-02](../../../07_devops/docs/jenkins/01-02.Agent%20연결·기동과%20JVM%20두%20겹.md) — SSH·inbound Agent 연결 방향과 Agent JVM·빌드 JVM 분리
  - [jenkins/07-02](../../../07_devops/docs/jenkins/07-02.설정을%20코드로%20관리하는%20JCasC.md) — JCasC YAML 매핑·기동 재적용·선언 속성 책임 경계
  - [jenkins/01-01 §4](../../../07_devops/docs/jenkins/01-01.Controller·Agent·Executor%20와%20JENKINS_HOME.md#4-jenkins_home-과-masterkey-백업) — `JENKINS_HOME` 디렉터리 구조와 `master.key` 암호화 계층
- **2단계 · 백업·롤백(R2/R3)·데이터 이관 (G2)**
  - [jenkins/07-04 §4](../../../07_devops/docs/jenkins/07-04.버전%20업그레이드%20경로·롤백%20전략.md#4-롤백-경계와-forward-fix) — 이미지만 되돌리기 불가(`requiredCore`)·복원 범위 3단계·forward-fix 경계
  - [jenkins/07-05](../../../07_devops/docs/jenkins/07-05.백업·복원.md) — `master.key` 분리 보관·`quietDown`·K8s 백업·Cold 복원과 4축 검증
  - [jenkins/07-06](../../../07_devops/docs/jenkins/07-06.데이터%20이관.md) — 전체 이전·JCasC 클린 재구축·부분 이관 분기와 컷오버 점검표
- **3단계 · 설치 환경 리허설·R2 롤백 연습 (G3)**
  - [mirae/12-10 타당성 점검](../../../_company/task/mirae/2026-12-10_cicd_jenkins-core-upgrade-feasibility.md) — `2.462.3`→`2.580.3` 실측·로컬 실험·R1/R2/R3 롤백·Java4Shell 판정(실무 사례)
  - [mirae/12-14 설치 작업계획](../../../_company/task/mirae/2026-12-14_cicd_jenkins-core-upgrade-plan.md) — 설치 환경 단계별 실행·확인 기준(실무 사례)
  - [mirae/12-23 적용 절차서](../../../_company/task/mirae/import/20261223_README.md) — 고객사 폐쇄망 현장용 사전 점검·백업·전환·R2/R3 롤백 절차. 설치 환경에서 달라지는 값은 끝 절(실무 절차서)
- **4단계 · 3분 구두 방어·현장 차이 대조 (G4)**
  - 1~3단계 정본·실무 사례와 설치 환경 리허설 관측 로그를 묶어 블라인드 자답과 3분 구두 방어로 검증한다.

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| K8s·Helm·PVC 경계 | [jenkins/07-01](../../../07_devops/docs/jenkins/07-01.K8s%20위%20Jenkins·동적%20Pod.md) · [helm/01-02](../../../07_devops/docs/helm/01-02.Helm%20릴리스%20운영.md) · [helm/03-04](../../../07_devops/docs/helm/03-04.Helmfile.md) · [storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) | Helm 차트와 JCasC 경계, `helm rollback`·Helmfile 배포, PVC 수명·복구를 보강할 때 |
| 보안·JVM·API 검증 | [jenkins/06-01](../../../07_devops/docs/jenkins/06-01.인증·인가와%20시크릿.md) · [jenkins/08-01](../../../07_devops/docs/jenkins/08-01.REST%20API%20로%20빌드를%20부르고%20추적하기.md) · [jenkins/08-02](../../../07_devops/docs/jenkins/08-02.stage%20상태·로그를%20가져오는%20wfapi.md) · [jvm/01-02](../../../01_language/docs/jvm/01-02.JVM%20옵션을%20배포%20경로마다%20넣는%20법.md) | 자격증명 경계, CSRF crumb·wfapi 연동 확인, JVM 완화 옵션 주입·확인 경로를 점검할 때 |
| 거버넌스·롤백 정책 | [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) · [governance/변경 관리](../../../07_devops/docs/governance/변경%20관리.md) · [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) | 보안 권고 영향 판정, 변경 승인·롤백 트리거·forward-fix 판단을 대조할 때 |
| 관련 주축 트랙 | [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) · [k8s-ops-advanced](../k8s-ops-advanced/goal.md) | Jenkins Shared Library·JCasC·동적 Pod 표준화(`cicd-iac-guardrails` G3)와 K8s `StatefulSet` PVC 롤백 랩(`k8s-ops-advanced` G3)의 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Jenkins LTS Upgrade Guides(`2.479`·`2.516`·`2.528`·`2.555`·`2.580`)
  - Jenkins Java Support Policy(2+2+2) · Security Advisories
  - `jenkins-plugin-manager` · `jenkinsci/docker`(`ref/plugins` 복사 규칙)
  - `jenkinsci/helm-charts` · JCasC Docs · Jenkins Backing-up Docs · K8s `VolumeSnapshot`
- **실습 환경·절차 정본**
  - 설치 환경에서 선행 리허설과 R2 롤백을 직접 수행한다. 사내 개발 환경·고객사 폐쇄망 현장 차이는 실무 사례·절차서로 대조한다.
- **제외 범위**
  - GitLab VM·Docker 다단계 업그레이드와 백업 3요소 복원은 [cicd-gitlab-upgrade](../cicd-gitlab-upgrade/goal.md) 로 분리한다.
  - Shared Library·동적 Pod 표준화는 [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md)(G3)가 맡는다.
  - 범용 K8s Day-2 장애·스토리지 랩은 [k8s-ops-advanced](../k8s-ops-advanced/goal.md)(G3)가 맡는다.
  - 빌드 컨테이너 베이스 이미지 전면 재빌드와 고객사 폐쇄망 현장 직접 실행은 제외한다.



## 공부 방식

읽고 끝내지 않는다. 절차서만 따라 치다 실패 원인과 롤백 경계를 놓치는 문제를 막으려고 아래 반복 흐름을 돈다.

- 예측 먼저: 전환 전 네 축별 실패 지점과 복원 범위(R1·R2·R3)를 자답으로 적는다.
- 설치 환경 실습: 사전 점검 → 백업 → 선전환 → 전환 → 확인 → R2 롤백을 직접 실행한다.
- 증상 역색인: 기동 실패·플러그인 미로딩·에이전트 단절을 원인 축과 정본 절에 역으로 묶는다.
- 사흘 뒤 블라인드 자답과 3분 구두 방어로 절차서 없이 흐름과 판단 근거를 검증한다.



## 진행 상태 정본

- [STATE.md](STATE.md)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-jenkins-upgrade/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·실습·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
