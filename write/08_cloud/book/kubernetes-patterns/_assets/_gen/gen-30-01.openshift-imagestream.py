# 타입 스펙: type-architecture
# 30-01 OpenShift ImageStream — BuildConfig와 imageChange 트리거 자동 연계
# 본문: 1차 BuildConfig(S2I)가 빌드해 ImageStreamTag에 등록하면 imageChange
#   트리거가 2차 BuildConfig(chained build) 또는 DeploymentConfig/어노테이션
#   Deployment의 자동 롤아웃을 기동한다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 516

d = D(W, H, "KUBERNETES PATTERNS · 30-01",
      "OpenShift ImageStream과 트리거 자동 연계",
      "1차 BuildConfig 빌드 후 ImageStreamTag 갱신이 imageChange 트리거를 통해 2차 연쇄 빌드와 슬림 ImageStreamTag를 거쳐 Deployment 또는 DeploymentConfig 롤아웃으로 이어지는 구조",
      lead="시작: 커밋·베이스 갱신 → 1 빌드 → 2 등록 → 3 이벤트 → 4a 연쇄·슬림 태그 → 4b 롤아웃")

# ── 좌표 상수 ────────────────────────────────────────────────────────────────
ROW1_Y, BOX1_H = 104, 76
ROW2_Y, BOX2_H = 232, 76
ROW3_Y, BOX3_H = 346, 100

BC_X, BC_W = 24, 216
BLD_X, BLD_W = 328, 256
IS_X, IS_W = 672, 264

CH_X, CH_W = BC_X, BC_W
TRIG_X, TRIG_W = BLD_X, BLD_W
SLIM_X, SLIM_Y, SLIM_W, SLIM_H = BC_X, ROW3_Y + 12, BC_W, 76
ZONE_X, ZONE_W = 420, 516

# ── 화살표 (노드보다 먼저 그려 z-order 유지) ──────────────────────────────────
# 1. 1차 BuildConfig → Build 실행
d.arrow([(BC_X + BC_W + 2, ROW1_Y + BOX1_H // 2), (BLD_X - 2, ROW1_Y + BOX1_H // 2)], OK, "ok", 1.4)
d.t((BC_X + BC_W + BLD_X) // 2, ROW1_Y + BOX1_H // 2 - 10, "1 빌드 기동", 13, OK, KR, "middle")

# 2. Build 실행 → 1차 ImageStreamTag
d.arrow([(BLD_X + BLD_W + 2, ROW1_Y + BOX1_H // 2), (IS_X - 2, ROW1_Y + BOX1_H // 2)], OK, "ok", 1.4)
d.t((BLD_X + BLD_W + IS_X) // 2, ROW1_Y + BOX1_H // 2 - 10, "2 등록", 13, OK, KR, "middle")

# 3. 1차 ImageStreamTag → imageChange 트리거 (직교 경로)
MID_Y = 208
d.arrow([
    (IS_X + 64, ROW1_Y + BOX1_H + 2),
    (IS_X + 64, MID_Y),
    (TRIG_X + TRIG_W // 2, MID_Y),
    (TRIG_X + TRIG_W // 2, ROW2_Y - 2),
], ACC, "acc", 1.5)
d.t(596, MID_Y - 8, "3 태그 변경 이벤트", 13, ACC, KR, "middle", 600)

# 4a. imageChange 트리거 → 2차 BuildConfig (chained build)
d.arrow([(TRIG_X - 2, ROW2_Y + BOX2_H // 2), (CH_X + CH_W + 2, ROW2_Y + BOX2_H // 2)], WARN, "warn", 1.4)
d.t((CH_X + CH_W + TRIG_X) // 2, ROW2_Y + BOX2_H // 2 - 10, "4a 연쇄 빌드", 13, WARN, KR, "middle")

# 2차 BuildConfig → 슬림 ImageStreamTag
d.arrow([(CH_X + CH_W // 2, ROW2_Y + BOX2_H + 2), (SLIM_X + SLIM_W // 2, SLIM_Y - 2)], OK, "ok", 1.4)
d.t(CH_X + CH_W // 2 + 12, (ROW2_Y + BOX2_H + SLIM_Y) // 2 + 4, "슬림 태그 등록", 13, OK, KR, "start")

# 4b (chained). 슬림 ImageStreamTag → 배포 대상 존
d.arrow([(SLIM_X + SLIM_W + 2, SLIM_Y + SLIM_H // 2), (ZONE_X - 2, SLIM_Y + SLIM_H // 2)], INFO, "info", 1.4)
d.t((SLIM_X + SLIM_W + ZONE_X) // 2, SLIM_Y + SLIM_H // 2 - 10, "4b 롤아웃 (chained)", 13, INFO, KR, "middle")

# 4b (단일 빌드). imageChange 트리거 → 배포 대상 존
SINGLE_X = 524
d.arrow([(SINGLE_X, ROW2_Y + BOX2_H + 2), (SINGLE_X, ROW3_Y - 2)], INFO, "info", 1.3, dash="4 3")
d.t(SINGLE_X + 10, (ROW2_Y + BOX2_H + ROW3_Y) // 2 + 4, "4b (단일 빌드)", 13, INFO, KR, "start")

# 외부 참조: 1차 ImageStreamTag → 배포 대상 존 (단일 빌드 시 새 이미지 참조)
REF_X = IS_X + 152
d.arrow([(REF_X, ROW1_Y + BOX1_H + 2), (REF_X, ROW3_Y - 2)], MUTED, "ar", 1.2, dash="4 3")
d.t(REF_X - 10, (ROW1_Y + BOX1_H + ROW3_Y) // 2 + 4, "단일 새 이미지 참조", 13, MUTED, KR, "end")

# ── 1행 노드 (빌드 설정 · 실행 · 등록) ───────────────────────────────────────
d.tone(BC_X, ROW1_Y, BC_W, BOX1_H, OK, 6, "10", 1.1)
d.t(BC_X + BC_W // 2, ROW1_Y + 22, "1차 BuildConfig", 14, OK, KR, "middle", 600)
d.t(BC_X + BC_W // 2, ROW1_Y + 44, "S2I · Docker 빌드 명세", 13, INK, KR, "middle")
d.t(BC_X + BC_W // 2, ROW1_Y + 64, "시작: 커밋 · 베이스 갱신", 13, MUTED, KR, "middle")

d.tone(BLD_X, ROW1_Y, BLD_W, BOX1_H, OK, 6, "10", 1.1)
d.t(BLD_X + BLD_W // 2, ROW1_Y + 22, "Build 실행 (S2I · Buildah)", 14, OK, KR, "middle", 600)
d.t(BLD_X + BLD_W // 2, ROW1_Y + 44, "S2I: assemble · run", 13, INK, KR, "middle")
d.t(BLD_X + BLD_W // 2, ROW1_Y + 64, "클러스터 내부 이미지 생성", 13, MUTED, KR, "middle")

d.tone(IS_X, ROW1_Y, IS_W, BOX1_H, OK, 6, "10", 1.1)
d.t(IS_X + IS_W // 2, ROW1_Y + 22, "1차 ImageStreamTag", 14, OK, KR, "middle", 600)
d.t(IS_X + IS_W // 2, ROW1_Y + 44, "내부 레지스트리 등록", 13, INK, KR, "middle")
d.t(IS_X + IS_W // 2, ROW1_Y + 64, "변경 이벤트 자동 발행", 13, MUTED, KR, "middle")

# ── 2행 노드 (트리거 분기 · 2차 빌드) ───────────────────────────────────────
d.tone(TRIG_X, ROW2_Y, TRIG_W, BOX2_H, ACC, 6, "16", 1.4)
d.t(TRIG_X + TRIG_W // 2, ROW2_Y + 22, "imageChange 트리거", 14, ACC, KR, "middle", 600)
d.t(TRIG_X + TRIG_W // 2, ROW2_Y + 44, "ImageStreamTag 변경 감지", 13, INK, KR, "middle")
d.t(TRIG_X + TRIG_W // 2, ROW2_Y + 64, "후속 빌드 · 롤아웃 기동", 13, ACC, KR, "middle")

d.tone(CH_X, ROW2_Y, CH_W, BOX2_H, WARN, 6, "10", 1.1)
d.t(CH_X + CH_W // 2, ROW2_Y + 22, "2차 BuildConfig", 14, WARN, KR, "middle", 600)
d.t(CH_X + CH_W // 2, ROW2_Y + 44, "chained · 1차 JAR 복사", 13, INK, KR, "middle")
d.t(CH_X + CH_W // 2, ROW2_Y + 64, "빌드 도구 제거", 13, MUTED, KR, "middle")

# ── 3행 노드 (슬림 ImageStreamTag · 배포 대상 존) ────────────────────────────
d.tone(SLIM_X, SLIM_Y, SLIM_W, SLIM_H, OK, 6, "10", 1.1)
d.t(SLIM_X + SLIM_W // 2, SLIM_Y + 22, "슬림 ImageStreamTag", 14, OK, KR, "middle", 600)
d.t(SLIM_X + SLIM_W // 2, SLIM_Y + 44, "2차 빌드 산출물 등록", 13, INK, KR, "middle")
d.t(SLIM_X + SLIM_W // 2, SLIM_Y + 64, "imageChange 재발행", 13, MUTED, KR, "middle")

d.box(ZONE_X, ROW3_Y, ZONE_W, BOX3_H, PAPER2, RULE, 1.0, 6)
d.t(ZONE_X + 16, ROW3_Y + 22, "배포 대상 (imageChange 수신)", 13, MUTED, KR, "start", 600)

DEP_Y, DEP_H = ROW3_Y + 32, 56
D1_X, D1_W = ZONE_X + 16, 236
D2_X, D2_W = D1_X + D1_W + 16, 232

d.tone(D1_X, DEP_Y, D1_W, DEP_H, INFO, 6, "12", 1.2)
d.t(D1_X + D1_W // 2, DEP_Y + 22, "Deployment (권장)", 13, INFO, KR, "middle", 600)
d.t(D1_X + D1_W // 2, DEP_Y + 44, "image.openshift.io/triggers", 11, MUTED, MONO, "middle")

d.box(D2_X, DEP_Y, D2_W, DEP_H, PAPER, RULE, 0.9, 6)
d.t(D2_X + D2_W // 2, DEP_Y + 22, "DeploymentConfig (deprecated)", 13, MUTED, KR, "middle", 600)
d.t(D2_X + D2_W // 2, DEP_Y + 44, "내장 triggers · OCP 4.14+", 12, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 466
d.legend(LEG_Y, [
    ("빌드 · ImageStream", OK),
    ("트리거 허브", ACC),
    ("연쇄 빌드 (2차)", WARN),
    ("권장 배포 롤아웃", INFO),
])

d.save("30-01.openshift-imagestream.svg")
print("ok gen-30-01.openshift-imagestream")
