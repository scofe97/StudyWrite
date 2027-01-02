# IaC PR 거버넌스·자격 회전

> [상위 방향](../../goal.md)(변하지 않는 근본)을 Atlantis IaC PR 거버넌스·무중단 자격 회전·감사 증적·접근 권한 검토에 적용한 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-governance-ops/` 으로 이동



## 최종 목표

- 로컬 `terraform apply` 충돌·파괴를 막는 Atlantis PR Lock 과 `repos.yaml` 잠금을 설명한다. OPA/`conftest` 위험 게이트와 변경 관리 연계를 짚는다.
- DB·SSH·`root` 자격증명의 공존 창(`Dual-Valid`) 5단계 무중단 회전과 폐기 관문을 자동화한다.
- 접근·변경·백업복구 3대 감사 증적의 불변 적재·`AU-5` 누락 경보·`SHA256SUMS` 제출 패키징을 구축해 수작업 증적 Toil 을 줄인다.
- 4단계 접근 권한 정기 검토와 CVE 5단계 도달성·KEV 위험도 판정으로 오차단과 무분별한 비인간 계정(NHI) 회수 장애를 진단·예방한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | 동시 로컬 `terraform apply` 충돌, 리뷰 없는 리소스 파괴(`replace`·`destroy`)와 `0.0.0.0/0` 퍼블릭 개방, PR 브랜치 `atlantis.yaml` 변조 사고를 재현한다. Atlantis PR 기반 IaC GitOps 를 구성해 디렉토리·워크스페이스 Lock(경합 PR 선점 차단, Terraform State Locking 과 층위 분리)과 머지 전 저장 plan 적용을 구현한다. 서버 측 `repos.yaml` 에 `apply_requirements`(`approved`·`mergeable`·`undiverged`·`policies_passed`), `allow_custom_workflows: false`, `--allow-fork-prs=false`, Webhook 시크릿, Plan-only 대 Apply IAM 분리를 고정한다. OPA Rego v1(`opa test`·`conftest verify`)과 `conftest` 로 `terraform show -json` 플랜을 검사해 파괴 변경·퍼블릭 개방을 막는다. RFC 3339 만료일 예외(`time.now_ns() < time.parse_rfc3339_ns(...)`, `rules := [""]` 금지)와 `CODEOWNERS`(마지막 일치 우선)·단일 상시 관문 잡(`paths` 영구 대기·`neutral` 통과 방지)·브랜치 보호(`dismiss_stale_reviews`·`require_last_push_approval`·`enforce_admins`)로 Standard·Normal·Emergency 변경 분기와 직무 분리(SoD)를 묶는다. 스케줄 `terraform plan -detailed-exitcode`(`set +e` 로 `0`·`1`·`2` 분기·`-refresh-only` 대조, 크론 자동 `apply` 금지) 드리프트 감지를 구축한다. 2인 승인 대기 마찰을 줄이려 1인 승인과 자동 보상 통제를 쓸 때의 트레이드오프도 정리한다. 자가 승인 감사 표시·배포 직전 `plan` 요약 변경 시 재승인·다중 환경 순차 적용 부분 실패 보존 조건을 짚는다. 고위험 PR 자동 차단율 `100%`, 정상 PR 오차단율 `0%`, 경합 PR 충돌 차단율 `100%` 를 실측한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | 보안 점검 대응으로 DB 비밀번호·SSH 키를 직접 덮어쓸 때 커넥션 풀 유휴 연결(`HikariCP` `maxLifetime`) 지연 재연결 실패와 누락 배치 재시도 잠금(MySQL `FAILED_LOGIN_ATTEMPTS`·`PASSWORD_LOCK_TIME` 설정 시 `ERROR 3957`)이 연쇄 발생하는 장애를 재현한다. 공존 창(`Dual-Valid Window`) 5단계 무중단 일괄 회전 절차를 자동화한다. `T0`~`T1` 전 소비처(앱·배치·익스포터·백업·CI 시크릿) 목록화와 공존 가능성 분류 뒤 `T2` 에서 신규 자격을 선추가한다. DB 는 이중 계정(`app_svc_a→app_svc_b`, PostgreSQL `NOLOGIN` 그룹 역할 `app_rw`+`REASSIGN OWNED`+`SET role`)과 MySQL `RETAIN CURRENT PASSWORD` Dual Password 를 비교한다. 이어 앱·시크릿 롤링 반영(또는 `HikariConfigMXBean.setPassword`+`softEvictConnections`)과 배치 1회 검증을 실행한다. SSH 는 새 공개키 선추가 뒤 `-F none -o ControlPath=none -o IdentitiesOnly=yes` 단독 검증과 `AuthorizedKeysFile`(`.ssh/authorized_keys2`)·`sshd -T -C`·`AuthorizedKeysCommand`·`RevokedKeys`(`test -r`·`ssh-keygen -Q`) 누락 경로를 점검한다. 공존 불가인 리눅스 `root` 비밀번호는 예비 세션 유지 뒤 `umask 077` `0600` 해시 `chpasswd -e` 와 비root 셸 `su -` 로 검증한다. `T3` 에서 `performance_schema`·`pg_stat_activity`(`log_connections = on`)·`sshd` 지문 로그로 구 자격 0건을 확인하고 가역 잠금(`ACCOUNT LOCK`·`NOLOGIN`, `VALID UNTIL` 한계 구분) 관찰과 롤백을 검증한다. `T4` 에서 구 자격을 비가역 폐기(`DROP USER`·`DROP ROLE`·`DISCARD OLD PASSWORD`·구 키 삭제)하고 회귀를 확인한다. 부하 요청 중 5단계 회전 전 구간 인증 실패 `0건` 과 폐기 뒤 구 자격 거절률 `100%` 를 실측한다. 3분 구두 방어와 커리어 시나리오 발전 메모를 마친다. |
| **G3** | 2주차 후반 (+14d) | - | 감사 직전 수작업 화면 캡처의 기간 공백·편집 의심, 미사용 기간만으로 비인간 계정(NHI)을 지워 배치가 멈추는 장애, 버전 문자열만 보고 CVE 전수 패치하다 Breaking Hardening 회귀가 나는 사고를 재현한다. 접근(`AU-3`·`AU-9`)·변경(`CM-3`·`AC-5` SoD)·백업복구 검증(`CP-9(2)`·`CP-4`, 파일 목록 대신 실제 복원 RTO·RPO·무결성 출력) 3대 감사 증적을 RFC 3339 UTC(`Z`) 메타데이터와 함께 불변 저장소에 자동 적재한다. 적재 전 자격증명 제거, `AU-5` 수집 실패 경보(0건 감시·원천 대조), 제출 시 UTC 반열린 구간 `[start, end)`·모집단+표본·사본 PII 마스킹·`SHA256SUMS`(`sha256sum -c --strict`+미등재 파일 `diff`·별도 채널 해시 기록)를 구현한다. 이어 4단계 접근 권한 정기 검토 파이프라인을 구축한다. 1단계 동일 시각 스냅샷(HR 명부·K8s RBAC·AWS `GenerateServiceLastAccessedDetails` `ACTION_LEVEL`+CloudTrail 대조·PostgreSQL 재귀 `pg_auth_members`), 2단계 고아·90일 미사용·상시 특권 탐지, 3단계 SoD·고무도장 방지 재승인, 4단계 퇴사자 즉시 회수·NHI 선 비활성화 관찰 기간(최장 배치 주기 이상)·`REVOKE` 감사 로그 마감(자격증명 회전 `IA-5` 와 경계 비교)을 검증한다. 함께 CVE 5단계 영향 판정표(원리·Shaded JAR `ServerInfo` 실측·도달성·CVSS+EPSS+CISA KEV·패치 뒤 경계 입력 검증과 OpenVEX·임시 완화·기한부 예외 4경로)를 구현한다. 수작업 대비 증적 수집·권한 검토·CVE 선별 소요 시간(Toil) 단축률, `sha256sum -c` 통과율 `100%`, NHI 오회수 `0건` 을 실측한다. 전 구간 3분 구두 방어와 커리어 시나리오 발전 메모를 마친 뒤 실습 리소스를 정리해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·대조가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · Atlantis IaC PR GitOps·OPA/`conftest` 게이트·변경 관리 (G1)**
  - [iac/01-02](../../../07_devops/docs/iac/01-02.Atlantis·IaC%20PR%20GitOps와%20드리프트%20제어.md) — Atlantis PR Lock·`repos.yaml` 잠금·드리프트 제어
  - [governance/OPA·conftest](../../../07_devops/docs/governance/OPA·conftest·PR%20위험%20등급%20게이트.md) — OPA Rego v1·`conftest`·`CODEOWNERS`·만료 예외
  - [governance/변경 관리](../../../07_devops/docs/governance/변경%20관리.md) — ITIL 4 3유형·5단계 수명주기·SoD·GitOps 자동 증적
- **2단계 · 운영 자격증명 공존 창 무중단 일괄 회전 (G2)**
  - [secrets/02-01](../../../07_devops/docs/secrets/02-01.운영%20자격증명%20일괄%20교체%20절차.md) — DB 이중 계정·Dual Password·SSH·`root` 회전과 롤백 경계
- **3단계 · 3대 감사 증적·접근 권한 정기 검토·CVE 위험도 판정 (G3)**
  - [governance/감사 증적](../../../07_devops/docs/governance/감사%20증적.md) — 3대 증적 자동 적재·WORM·`AU-5` 경보·`SHA256SUMS` 검증
  - [governance/접근 권한 정기 검토](../../../07_devops/docs/governance/접근%20권한%20정기%20검토.md) — 4단계 정기 검토·조회 제약·NHI 관찰 회수·회전 경계
  - [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) — CVE 5단계 도달성·CVSS·EPSS·KEV·Breaking Hardening

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| Terraform State·비밀 방어 | [iac/01-01](../../../07_devops/docs/iac/01-01.Terraform%20State·Module·비밀%20관리.md) | Atlantis Lock 아래 계층인 원격 State Locking 과 계층 모듈·`ephemeral` 비밀 방어를 대조할 때 |
| CI 토큰·암호화 키 수명주기 | [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) · [secrets/01-03](../../../07_devops/docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) | 일반 CI OIDC 단기 토큰, CI·GitOps 토큰 교체, DEK·KEK 봉투 암호화 키 회전을 대조할 때 |
| Toil 정량 계측·자동화 기준 | [platform/01-04](../../../07_devops/docs/platform/01-04.Toil%20측정·상한·자동화%20기준.md) | 수작업 증적·권한 검토 Toil 측정 지표와 자동화 투자 우선순위를 정량 정리할 때 |
| 감사 로그 WORM 파이프라인 | [audit/01-01](../../../06_observability/docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) | 4대 감사 로그 수집·정규화, 객체 잠금 Compliance WORM, 다이제스트 서명 검증을 보강할 때 |
| SSH·해시 CLI 시트 | [ssh-keygen](../../../02_os/docs/cmd/ssh/ssh-keygen·ssh-copy-id·ssh-agent.md) · [sshd](../../../02_os/docs/cmd/ssh/sshd·sshd_config.md) · [sha256sum](../../../02_os/docs/cmd/file/sha256sum·cmp.md) | SSH KRL(`-Q`), `sshd -T -C` 경로 조회, `SHA256SUMS` `-c --strict` 옵션을 대조할 때 |
| 인접 트랙 경계 | [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) · [security-k8s-audit](../security-k8s-audit/goal.md) · [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) · [cicd-supplychain-promote](../cicd-supplychain-promote/goal.md) | Terraform·Ansible 비교·AI 하네스, `etcd` 키 회전·침해 헌팅, OpenBao 동적 시크릿, 공급망 승격과의 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Atlantis Docs(Locking·Requirements·Policy Checking·`repos.yaml`·Security)
  - HashiCorp Terraform `plan -detailed-exitcode` · Open Policy Agent(Rego v1)
  - Conftest Docs(`verify`·`exceptions`) · GitHub(`CODEOWNERS`·Checks API)
  - MySQL 8.4 Password Management · PostgreSQL 17 Role Management
  - OpenSSH `sshd_config(5)` · `chpasswd(8)` · HikariCP MXBean
  - NIST SP 800-53 Rev. 5(`AC`·`AU`·`CM`·`CP`·`IA`) · NIST SP 800-63B-4
  - ISO/IEC 27001:2022 · DORA · ITIL 4 Change Enablement
  - FIRST CVSS·EPSS · CISA KEV · OpenVEX Spec
- **실습 환경·저장소**
  - GCP 단일 모듈(`apply→완주→destroy`, `pd-standard`, 월 ₩50,000 상한)로 실습한다.
  - 로컬 컨테이너 DB·SSH 격리 랩을 병행하고 완주 직후 클라우드를 `destroy` 한다.
  - Atlantis·Rego·회전·증적·검토 랩은 `k8s-practice-manifest`(`labs/governance-ops/`, 구현 예정)에 둔다.
- **제외 범위**
  - Terraform·Ansible 기본 모듈 비교, AWS 소규모 PoC, AI 에이전트 하네스는 [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) 소관이다.
  - K8s `etcd` `EncryptionConfiguration`·SA 키 회전·침해 헌팅은 [security-k8s-audit](../security-k8s-audit/goal.md) 소관이다.
  - OpenBao·Vault Raft HA 기반 동적 DB 시크릿 임대와 PKI 엔진은 [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) 소관이다.



## 공부 방식

거버넌스와 보안 운영을 체크리스트 문서로만 두면 급한 장애나 배포 때 우회돼 사고와 감사 반려로 되돌아온다. 이를 막으려고 사고 재현 → 자동 관문 구축 → 정량 실측 → 3분 방어 루프를 돈다.

- 예측 먼저: `atlantis.yaml` 변조 경로와 `paths` 필수 체크 대기를 실행 전 적는다. `VALID UNTIL` 한계와 Dual Password 판정 한계도 자답한다.
- 깨뜨리기 실증: 경합·고위험 PR 투입과 회전 중 연속 부하 주입을 실행한다. NHI 조기 삭제와 `SHA256SUMS` 미등재 파일 변조도 직접 검증한다.
- 정량 대조: 고위험 PR 차단율 `100%`·오차단율 `0%` 와 회전 인증 실패 `0건` 을 남긴다. Toil 단축률과 `sha256sum -c` `100%` 도 표로 적는다.
- 구두 방어·비용 마감: 단계별 3분 구두 방어와 커리어 시나리오 발전 메모를 기록한다. 사흘 뒤 블라인드 드릴로 복기하고 휴지기에는 즉시 `terraform destroy` 해 고정비 `$0` 을 지킨다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-governance-ops/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-governance-ops/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
