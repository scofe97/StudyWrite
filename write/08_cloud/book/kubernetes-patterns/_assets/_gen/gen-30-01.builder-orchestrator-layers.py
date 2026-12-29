# 타입 스펙: type-architecture
# 30-01 두 계층 — 빌드 오케스트레이터·GitOps CD와 컨테이너 이미지 빌더 구조
# 본문: 상위 CI·특화 오케스트레이터가 하위 이미지 빌더를 호출·조율하고,
#   GitOps CD(Argo CD·Flux)는 이미지를 직접 빌드하지 않고 선언된 배포만 동기화한다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 444

d = D(W, H, "KUBERNETES PATTERNS · 30-01",
      "빌드 오케스트레이터 · GitOps CD · 이미지 빌더 계층",
      "상위 CI 오케스트레이터가 하위 빌더를 호출하고 Git 저장소 매니페스트를 갱신하며 GitOps CD는 선언을 동기화하는 아키텍처",
      lead="CI 오케스트레이터는 빌더 호출과 Git 갱신을, GitOps CD는 Git 선언 동기화(pull)만 전담합니다")

# ── L2 좌측: 빌드 오케스트레이터 (FOCAL) ──────────────────────────────────────
ORCH_X, ORCH_Y, ORCH_W, ORCH_H = 24, 92, 432, 116
d.tone(ORCH_X, ORCH_Y, ORCH_W, ORCH_H, ACC, 6, "10", 1.4)
d.t(ORCH_X + 16, ORCH_Y + 24, "L2 빌드 오케스트레이터 (파이프라인 조율)", 14, ACC, KR, "start", 600)

# 매개 노드: Git 저장소 (push / pull 분리)
GIT_X, GIT_Y, GIT_W, GIT_H = 528, 108, 120, 84
d.box(GIT_X, GIT_Y, GIT_W, GIT_H, PAPER2, RULE, 1.0, 6)
d.t(GIT_X + GIT_W // 2, GIT_Y + 36, "Git 저장소", 13, INK, KR, "middle", 600)
d.t(GIT_X + GIT_W // 2, GIT_Y + 60, "매니페스트", 13, MUTED, KR, "middle")

# L2 우측: GitOps CD (배포 동기화 전용)
CD_X, CD_Y, CD_W, CD_H = 720, 92, 216, 116
d.tone(CD_X, CD_Y, CD_W, CD_H, INFO, 6, "0E", 1.1)
d.t(CD_X + 16, CD_Y + 24, "GitOps CD (빌드 미수행)", 14, INFO, KR, "start", 600)

# ── L1 하단: 컨테이너 이미지 빌더 영역 ───────────────────────────────────────
L1_X, L1_Y, L1_W, L1_H = 24, 256, 912, 128
d.box(L1_X, L1_Y, L1_W, L1_H, PAPER2, RULE, 1.0, 6)
d.t(L1_X + 16, L1_Y + 24, "L1 컨테이너 이미지 빌더", 14, INK, KR, "start", 600)
d.t(L1_X + L1_W - 16, L1_Y + 24, "OCI 이미지 생성 · rootless 빌드", 13, MUTED, KR, "end")

# ── 연결 화살표 (존 뒤, 내부 카드 앞) ────────────────────────────────────────
# L2 오케스트레이터 → Git 저장소 (push 갱신)
d.arrow([(ORCH_X + ORCH_W + 2, ORCH_Y + 58), (GIT_X - 2, ORCH_Y + 58)], INFO, "info", 1.3)
d.t((ORCH_X + ORCH_W + GIT_X) // 2, ORCH_Y + 46, "push 갱신", 13, INFO, KR, "middle")

# GitOps CD → Git 저장소 (pull 동기화)
d.arrow([(CD_X - 2, ORCH_Y + 58), (GIT_X + GIT_W + 2, ORCH_Y + 58)], INFO, "info", 1.3, dash="4 3")
d.t((GIT_X + GIT_W + CD_X) // 2, ORCH_Y + 46, "pull 동기화", 13, INFO, KR, "middle")

# L2 오케스트레이터 → L1 빌더 (호출·조율)
CALL_X = ORCH_X + ORCH_W // 2
d.arrow([(CALL_X, ORCH_Y + ORCH_H + 2), (CALL_X, L1_Y - 2)], ACC, "acc", 1.5)
d.t(CALL_X + 14, (ORCH_Y + ORCH_H + L1_Y) // 2 + 5, "호출 · 조율 (이미지 빌드 위임)", 13, ACC, KR, "start", 600)

# ── L2 내부 카드 ─────────────────────────────────────────────────────────────
SUB_Y, SUB_H = ORCH_Y + 38, 66
d.box(ORCH_X + 16, SUB_Y, 192, SUB_H, PAPER, RULE, 0.9, 4)
d.t(ORCH_X + 16 + 96, SUB_Y + 26, "범용 CI 파이프라인", 13, INK, KR, "middle", 600)
d.t(ORCH_X + 16 + 96, SUB_Y + 48, "Tekton (CRD 기반)", 13, MUTED, KR, "middle")

d.box(ORCH_X + 224, SUB_Y, 192, SUB_H, PAPER, RULE, 0.9, 4)
d.t(ORCH_X + 224 + 96, SUB_Y + 26, "특화 오케스트레이터", 13, INK, KR, "middle", 600)
d.t(ORCH_X + 224 + 96, SUB_Y + 48, "OpenShift · kbld · Job", 13, MUTED, KR, "middle")

d.box(CD_X + 16, SUB_Y, 184, SUB_H, PAPER, RULE, 0.9, 4)
d.t(CD_X + 16 + 92, SUB_Y + 26, "Argo CD · Flux", 13, INK, KR, "middle", 600)
d.t(CD_X + 16 + 92, SUB_Y + 48, "선언 배포 동기화", 13, MUTED, KR, "middle")

# ── L1 내부 빌더 3분류 카드 ──────────────────────────────────────────────────
COL_GAP = 16
COL_W = 282
COL_Y = L1_Y + 38
COL_H = 76
C1_X = L1_X + 16
C2_X = C1_X + COL_W + COL_GAP
C3_X = C2_X + COL_W + COL_GAP

# 1. Dockerfile 기반
d.tone(C1_X, COL_Y, COL_W, COL_H, OK, 4, "0A", 0.9)
d.t(C1_X + COL_W // 2, COL_Y + 22, "Dockerfile 기반 빌더", 13, OK, KR, "middle", 600)
d.t(C1_X + COL_W // 2, COL_Y + 44, "BuildKit · Buildah · Podman", 13, INK, KR, "middle")
d.t(C1_X + COL_W // 2, COL_Y + 64, "Kaniko (UID 0 · 아카이브)", 13, WARN, KR, "middle")

# 2. 다언어 빌더
d.tone(C2_X, COL_Y, COL_W, COL_H, OK, 4, "0A", 0.9)
d.t(C2_X + COL_W // 2, COL_Y + 22, "다언어 소스 빌더", 13, OK, KR, "middle", 600)
d.t(C2_X + COL_W // 2, COL_Y + 44, "Buildpacks (pack · kpack)", 13, INK, KR, "middle")
d.t(C2_X + COL_W // 2, COL_Y + 64, "OpenShift S2I", 13, MUTED, KR, "middle")

# 3. 특화 빌더
d.tone(C3_X, COL_Y, COL_W, COL_H, OK, 4, "0A", 0.9)
d.t(C3_X + COL_W // 2, COL_Y + 22, "특화 빌더 (RUN 없는 rootless)", 13, OK, KR, "middle", 600)
d.t(C3_X + COL_W // 2, COL_Y + 44, "Jib (Java) · ko (Go)", 13, INK, KR, "middle")
d.t(C3_X + COL_W // 2, COL_Y + 64, "Apko (apk 패키지)", 13, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = L1_Y + L1_H + 16
d.legend(LEG_Y, [
    ("빌드 오케스트레이터", ACC),
    ("GitOps CD · Git", INFO),
    ("이미지 빌더", OK),
    ("UID 0 · 아카이브 주의", WARN),
])

d.save("30-01.builder-orchestrator-layers.svg")
print("ok gen-30-01.builder-orchestrator-layers")
