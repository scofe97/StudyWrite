# 타입 스펙: type-data-flow
# 30-01 Build Pod — init container 순차 빌드-배포, digest 전달, Pod 공용 SA 범위
# 본문: git-sync(init 1) → 공유 emptyDir → BuildKit rootless(init 2)가
#   이미지를 push하고 metadata.json(@sha256 digest)을 남겨 주 컨테이너
#   image-update가 Deployment를 패치한다. ServiceAccount는 Pod 전체 공용이다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 552

d = D(W, H, "KUBERNETES PATTERNS · 30-01",
      "Build Pod 순차 실행과 불변 digest 전달",
      "Pod 공용 SA와 2단계 전용 Secret, 공유 emptyDir(/workspace)을 경유하는 BuildKit rootless 빌드와 metadata.json digest 전달 흐름",
      lead="시작: Build Pod 생성 (restartPolicy: Never) → 1 소스 · 2 읽기·빌드 · 3 push · 4 digest · 5 패치")

# ── Build Pod 경계 영역 ──────────────────────────────────────────────────────
POD_X, POD_Y, POD_W, POD_H = 20, 92, 672, 396
d.box(POD_X, POD_Y, POD_W, POD_H, PAPER2, RULE, 1.0, 8)
d.t(POD_X + 16, POD_Y + 22, "Build Pod 경계 (단일 Pod · restartPolicy: Never)", 13, MUTED, KR, "start", 600)

# ── 좌표 상수 ────────────────────────────────────────────────────────────────
SA_X, SA_Y, SA_W, SA_H = 36, 126, 640, 32

ROW1_Y, BOX1_H = 192, 76
G_X, G_W = 72, 164
B_X, B_W = 312, 200
REG_X, REG_W = 736, 204

EMP_X, EMP_Y, EMP_W, EMP_H = 72, 312, 440, 56
SEC_X, SEC_Y, SEC_W, SEC_H = 532, 312, 144, 68

ROW3_Y, BOX3_H = 404, 72
U_X, U_W = B_X, B_W
DEP_X, DEP_W = REG_X, REG_W

G_CX = G_X + G_W // 2
B_CX = B_X + B_W // 2
REG_CX = REG_X + REG_W // 2
SEC_CX = SEC_X + SEC_W // 2

# ── 화살표 (노드보다 먼저 그려 z-order 유지) ──────────────────────────────────
# Pod 공용 SA → 1·2·3단계 전체 공용
d.arrow([(G_CX, SA_Y + SA_H + 2), (G_CX, ROW1_Y - 2)], WARN, "warn", 1.2, dash="4 3")
d.arrow([(B_CX, SA_Y + SA_H + 2), (B_CX, ROW1_Y - 2)], WARN, "warn", 1.2, dash="4 3")
d.arrow([
    (48, SA_Y + SA_H + 2),
    (48, ROW3_Y + BOX3_H // 2),
    (U_X - 2, ROW3_Y + BOX3_H // 2),
], WARN, "warn", 1.2, dash="4 3")
d.t(176, ROW3_Y + BOX3_H // 2 - 12, "SA 공용 (patch 토큰)", 13, WARN, KR, "middle")

# 1. git-sync → 공유 emptyDir (/workspace)
d.arrow([(G_CX, ROW1_Y + BOX1_H + 2), (G_CX, EMP_Y - 2)], OK, "ok", 1.4)
d.t(G_CX - 10, (ROW1_Y + BOX1_H + EMP_Y) // 2 + 4, "1 소스 저장", 13, OK, KR, "end")

# 2. 공유 emptyDir → BuildKit (소스 읽기·빌드)
R2_X = 356
d.arrow([(R2_X, EMP_Y - 2), (R2_X, ROW1_Y + BOX1_H + 2)], OK, "ok", 1.4)
d.t(R2_X - 10, (ROW1_Y + BOX1_H + EMP_Y) // 2 + 4, "2 소스 읽기·빌드", 13, OK, KR, "end")

# 3. BuildKit → 이미지 레지스트리
PUSH_Y = 212
d.arrow([(B_X + B_W + 2, PUSH_Y), (REG_X - 2, PUSH_Y)], INFO, "info", 1.4)
d.t(624, PUSH_Y - 10, "3 push", 13, INFO, KR, "middle")

# Secret (registry-creds) → BuildKit (2단계 전용 마운트)
SEC_JOIN_Y = 248
d.arrow([(SEC_CX, SEC_Y - 2), (SEC_CX, SEC_JOIN_Y), (B_X + B_W + 2, SEC_JOIN_Y)], WARN, "warn", 1.3, dash="4 3")
d.t(558, SEC_JOIN_Y - 8, "config.json", 11, WARN, MONO, "middle")

# 4a. BuildKit → 공유 emptyDir (metadata.json 기록)
M4_X = 468
d.arrow([(M4_X, ROW1_Y + BOX1_H + 2), (M4_X, EMP_Y - 2)], ACC, "acc", 1.4)
d.t(M4_X + 10, (ROW1_Y + BOX1_H + EMP_Y) // 2 + 4, "4 metadata.json", 13, ACC, KR, "start", 600)

# 4b. 공유 emptyDir → image-update (digest 읽기)
d.arrow([(B_CX, EMP_Y + EMP_H + 2), (B_CX, ROW3_Y - 2)], ACC, "acc", 1.4)
d.t(B_CX + 10, (EMP_Y + EMP_H + ROW3_Y) // 2 + 4, "4 digest 읽기", 13, ACC, KR, "start", 600)

# 5. image-update → 대상 Deployment
d.arrow([(U_X + U_W + 2, ROW3_Y + BOX3_H // 2), (DEP_X - 2, ROW3_Y + BOX3_H // 2)], INFO, "info", 1.4)
d.t(624, ROW3_Y + BOX3_H // 2 - 10, "5 patch", 13, INFO, KR, "middle")

# 외부 참조: 이미지 레지스트리 → 대상 Deployment
d.arrow([(REG_CX, ROW1_Y + BOX1_H + 2), (REG_CX, ROW3_Y - 2)], MUTED, "ar", 1.3, dash="4 3")
d.t(REG_CX - 12, (ROW1_Y + BOX1_H + ROW3_Y) // 2 + 4, "digest pull", 13, MUTED, KR, "end")

# ── 상단 공용 SA 바 ──────────────────────────────────────────────────────────
d.tone(SA_X, SA_Y, SA_W, SA_H, WARN, 4, "0C", 1.0)
d.t(SA_X + SA_W // 2, SA_Y + 21, "Pod 공용 ServiceAccount: build-pod (1~3단계 전체 공용 · patch 권한 노출)", 13, WARN, KR, "middle", 600)

# ── 1행 노드 ─────────────────────────────────────────────────────────────────
# 1단계: git-sync (init 1)
d.tone(G_X, ROW1_Y, G_W, BOX1_H, OK, 6, "10", 1.1)
d.t(G_CX, ROW1_Y + 22, "1단계: git-sync", 14, OK, KR, "middle", 600)
d.t(G_CX, ROW1_Y + 44, "원격 소스 동기화", 13, INK, KR, "middle")
d.t(G_CX, ROW1_Y + 64, "init container (1)", 11, MUTED, MONO, "middle")

# 2단계: BuildKit rootless (init 2) — FOCAL
d.tone(B_X, ROW1_Y, B_W, BOX1_H, ACC, 6, "16", 1.4)
d.t(B_CX, ROW1_Y + 22, "2단계: BuildKit", 14, ACC, KR, "middle", 600)
d.t(B_CX, ROW1_Y + 44, "rootless init (2) · UID 1000", 13, INK, KR, "middle", 500)
d.t(B_CX, ROW1_Y + 64, "buildctl-daemonless.sh", 11, ACC, MONO, "middle")

# 이미지 레지스트리 (외부)
d.tone(REG_X, ROW1_Y, REG_W, BOX1_H, INFO, 6, "0E", 1.1)
d.t(REG_CX, ROW1_Y + 22, "이미지 레지스트리", 14, INFO, KR, "middle", 600)
d.t(REG_CX, ROW1_Y + 44, "app@sha256:… 저장", 13, INK, KR, "middle")
d.t(REG_CX, ROW1_Y + 64, "registry.example.com", 11, MUTED, MONO, "middle")

# ── 2행 노드 (공유 볼륨 · 2단계 전용 Secret) ────────────────────────────────
d.box(EMP_X, EMP_Y, EMP_W, EMP_H, PAPER, RULE, 1.0, 6)
d.t(EMP_X + EMP_W // 2, EMP_Y + 24, "공유 emptyDir (/workspace)", 13, INK, KR, "middle", 600)
d.t(EMP_X + EMP_W // 2, EMP_Y + 44, "소스 · metadata.json 인계 경유지", 13, MUTED, KR, "middle")

d.tone(SEC_X, SEC_Y, SEC_W, SEC_H, WARN, 6, "0C", 1.0)
d.t(SEC_CX, SEC_Y + 22, "Secret (2단계)", 13, WARN, KR, "middle", 600)
d.t(SEC_CX, SEC_Y + 42, "registry-creds", 11, INK, MONO, "middle")
d.t(SEC_CX, SEC_Y + 58, "DOCKER_CONFIG", 11, MUTED, MONO, "middle")

# ── 3행 노드 ─────────────────────────────────────────────────────────────────
# 3단계: image-update (주 컨테이너)
d.tone(U_X, ROW3_Y, U_W, BOX3_H, OK, 6, "10", 1.1)
d.t(B_CX, ROW3_Y + 22, "3단계: image-update", 14, OK, KR, "middle", 600)
d.t(B_CX, ROW3_Y + 44, "주 컨테이너 · patch 실행", 13, INK, KR, "middle")
d.t(B_CX, ROW3_Y + 64, "@sha256 digest 적용", 13, MUTED, KR, "middle")

# 대상 Deployment (외부)
d.tone(DEP_X, ROW3_Y, DEP_W, BOX3_H, INFO, 6, "0E", 1.1)
d.t(REG_CX, ROW3_Y + 22, "대상 Deployment", 14, INFO, KR, "middle", 600)
d.t(REG_CX, ROW3_Y + 44, "불변 digest 필드 갱신", 13, INK, KR, "middle")
d.t(REG_CX, ROW3_Y + 64, "새 Pod 롤아웃 시작", 13, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 504
d.legend(LEG_Y, [
    ("Pod 컨테이너", OK),
    ("빌더 · digest 인계", ACC),
    ("레지스트리 · 배포", INFO),
    ("공용 SA · 전용 Secret", WARN),
])

d.save("30-01.build-pod-flow.svg")
print("ok gen-30-01.build-pod-flow")
