---
topic: cicd-jenkins-upgrade
scope: durable
level: 기본
last_verified: null
blocked_count: null
next_lesson: "G2 잔여(문항 2-3 07-05 master.key · 07-06 데이터 이관) 및 G4(현장 차이 대조 · 3분 구두 방어)"
updated: 2026-12-30
---

# cicd-jenkins-upgrade 학습 상태

## 미션 — 왜 이걸 배우는가
업그레이드 흐름(사전 점검 → 백업 → 단계별 업그레이드 → 확인 → 롤백·데이터 이관)의 각 단계가 왜 그 자리에 있고 빼면 무엇이 깨지는지를 설명한다. 설정·목표의 정본은 [goal.md](goal.md) 다.

## 이어가는 법
`/learning-session cicd-jenkins-upgrade 이어서`. 진행 방식은 흐름 중심이다. 단계마다 Jenkins 를 먼저 보고 GitLab 두 경로(`17.8.5` → `18.10.8`·`19.7.0`)를 나란히 대조한다. GitLab 트랙 정본은 [cicd-gitlab-upgrade](../cicd-gitlab-upgrade/goal.md) 다. SSH 에이전트·JNLP/WebSocket 에이전트는 둘 다 쓰는 상태로 가정한다(학습 가정이며 실측은 WebSocket+Java 21 연결 확인 후 종료 유지).

G1 Phase 1~2는 2026-12-28 완료했다(사전 점검·4대 파괴 축·JVM 분리·`ref/plugins`, 판정 표 이견 없음). G2 Phase 1 `07-04 §4` 롤백 경계도 자력 도출을 통과했고, 문항 2-3은 보류 중이다.

G3를 2026-12-30 완료했다(2026-12-28 비운영 검증 클러스터 Stage 1~5 리허설 + 2026-12-30 `rev 13` 잔여 읽기 확인 및 오프라인 반입 번들·Linux `x86_64` Corretto 실측 마감).
- 전환·보정: `2.580.3-jdk21` 43초 기동, `03-verify` 8/8 PASS.
  Jenkins URL(`<jenkinsUrl>`) `:2443→:443` 수정·배포(`rev 10→11`)를 `config-reload` 핫 리로드로 반영(`401` 없음)해 경고를 해소했다.
- 에이전트·연동: SSH 에이전트 Java 21 자동 재연결, JNLP/WebSocket 에이전트 연결 성공(`Use WebSocket` 숨김 확인, 후속 종료 유지).
  플랫폼 연동 API 8종 8/8 PASS, `2.580.3` 빌드 SUCCESS(`2.58s`).
- Stage 5 R2 롤백: 43초 만에 `2.462.3` 복귀(`SEVERE 0`, 플러그인 `140/140`, SSH 에이전트 Java 21 유지).
  `users/` 해시 폴더 변경으로 `UserIdMigrator` 중복 분할 확인.
- 최종 재전환·마감(2026-12-30): 컨트롤러 완화 옵션 제거 후 `rev 13` `2.580.3-jdk21` 33초 전환(`deployed`, `plugins.bak-20261223`·Cold 스냅샷 2개·빌드용 `JAVA_TOOL_OPTIONS` 보존).
  순수 읽기 확인으로 `rev 13` `03-verify` 8/8 PASS를 마쳤다.
  6~8항목: 플러그인 149개 일치·비활성 0건, JCasC `excludeClientIPFromCrumb` 0건, 기동·기동 후 `SEVERE`·로딩 오류 0건.
  컨트롤러 `/proc/<PID>/cmdline` 완화 옵션은 0건(`jcmd` 미사용)이다.
  SSH 에이전트는 `online`(`Remoting 3386`, `ESTABLISHED` 소켓 유지)을 확인했다.
  오프라인 반입 번들 `SHA256SUMS` 154건을 검증했다(`baked.tar` 블롭 15개·플러그인 149개 일치·스크립트 2종 `bash -n`).
  Linux `x86_64` Corretto `21.0.13.1.2` `java -version`·`keytool`(`cacerts` 151→152 임포트) 실측도 통과했다.

## 현재 난이도 레벨
기본

## 막힌 지점
- 문항 1(사전 점검, Agent 쪽) · 첫 예측: 태그만으로는 안 된다, VM 의 Agent 는 그대로라 호환이 안 맞는다 → 전제를 받고 "Java 버전" 도출(`도움받음`).
- 문항 1-순서 · 첫 예측: "구 Controller 2.462.3 + Java 21 Agent 는 모두 끊긴다", "Controller 먼저" — 판정 `잘못 알던 인과`(두 쪽 Java 가 같아야만 통신한다고 봄). `도움받음`.
- 오늘 막힌 축(2026-12-23): 07-04 「Java 선전환 분리 원칙」 — 구 LTS 코어도 Java 21 Agent 를 지원해 Agent 를 먼저 올릴 수 있다. 한 번에 바꾸면 실패 원인을 좁히기 어렵다(좁힌 질문 뒤 자답).
- 문항 1-2b(JCasC `excludeClientIPFromCrumb` · `deprecated: warn`) · 첫 예측: "`deprecated: warn` 을 켜면 그냥 넘어갈 것" — 판정 `잘못 알던 인과`(토론 후 자력 도출 + 한 줄 설명 통과).
- 문항 1-3(`ref/plugins` 복사 규칙 · `overwritePluginsFromImage`) · 첫 예측: "재시도(재기동)하면 정상 적용될 것" — 판정 `잘못 알던 인과`(`도움받음` → 다른 장면 재질문 단독 통과).
- 문항 1-4(Agent JVM vs 빌드 JVM 분리 · Java4Shell 완화 옵션 2겹) · 첫 예측: "서로 달라도 되지 않나(분리 가능)" — 판정 `일치`(`JavaPath`·완화 옵션 분리까지 자력 통과).
- 오늘 막힌 축(2026-12-28): `@Deprecated` 잔존 vs 코드 완전 삭제(`unknown`) 구분, `copy_reference_file()` 무오류 `SKIPPED` 조건 및 `installPlugins: []` 시 `overwritePluginsFromImage` 미실행(재질문에서 자력 해소).
- 문항 2-1(`07-04 §4` R1/R2/R3) · 첫 예측: R1 불가 + Agent Java 21 무관(`일치`).
  R2 vs R3 비교는 전제 1회 뒤 자력 도출(`users/` 분할·`legacyIds` 재생성 vs 이후 빌드 유실).
- 문항 2-2(`07-04 §4` 롤백 창·`forward-fix`) · 첫 예측: 3일 치 데이터 유실(`일치`).
  `forward-fix` 해결은 전제 1회 뒤 자력 도출 통과. 문항 2-3(`07-05` `master.key`)은 곁질문 2회로 보류.
- 실습 발견(2026-12-28, Stage 2): OpenStack Cinder CSI(`force-create: "false"`)는 `in-use` 온라인 `VolumeSnapshot`을 `400`으로 거부한다.
  `replicas=0` 정지 후 Cold 스냅샷이 필요하다.
- 실습 발견(2026-12-28, Stage 4~5): `helm history` `APP VERSION`은 차트 고정 시 `values` 태그 변경을 미반영한다.
  롤백 전 `helm get values --revision` 대조가 필수다. `2.580.3` UI는 `Use WebSocket`을 숨기나 노드 페이지가 `-webSocket` 명령을 생성한다.
- 실습 발견(2026-12-28, Stage 5): R2 롤백(43초) 시 `2.580.3` 해시 `users/` 때문에 `2.462.3` 기동 중 `UserIdMigrator`가 돌며 관리자 폴더가 둘로 분할됐다(완전 원복은 R3 필요).

## 다음 레슨 후보 + 고른 이유
- G2 잔여: 문항 2-3(`07-05` `master.key` 분리 보관) 재개 후 `07-06` 데이터 이관 — G2 Phase 1 자력 도출 흐름을 이어간다.
- G4: 비운영 검증 클러스터 리허설·현장 차이 대조 및 3분 구두 방어.

## 볼 자료 (셋 이내)
- [07-04 버전 업그레이드 경로·롤백 전략](../../../07_devops/docs/jenkins/07-04.버전%20업그레이드%20경로·롤백%20전략.md) — 2차 · 지금
- [07-05 백업·복원](../../../07_devops/docs/jenkins/07-05.백업·복원.md) — 2차 · 나중
- [GitLab 04-01 버전 업그레이드 경로·롤백 전략](../../../07_devops/docs/gitlab/04-01.버전%20업그레이드%20경로·롤백%20전략.md) — 2차 · 나중: Jenkins 뒤 대조
