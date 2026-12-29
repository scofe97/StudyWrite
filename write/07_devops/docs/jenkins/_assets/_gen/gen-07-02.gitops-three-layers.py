# 타입 스펙: type-layers
# 07-02 §4 GitOps 3계층(L1~L3) 순서 의존성과 파이프라인 경계(L4)
"""07-02 GitOps 3계층 의존성과 파이프라인 경계 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-02.gitops-three-layers.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, ACC, OK, INFO, KR, MONO

W, H = 960, 520
d = D(
    W,
    H,
    "JENKINS · GITOPS LAYER DEPENDENCY",
    "GitOps 3계층(L1~L3)과 파이프라인 경계(L4)",
    "인프라(L1), 바이너리·플러그인(L2), JCasC 전역 설정(L3)의 3계층 순서 의존성과 JCasC 범위 밖 파이프라인 경계(L4)",
    lead="L1~L3 가 순서대로 쌓이며 L2·L3 는 같은 Git 커밋으로 묶고, L4 파이프라인은 JCasC 범위 밖에 둡니다",
)

# ── Left-margin dependency arrow (12px muted ORDER, no rotate transform) ─────
d.arrow([(44, 432), (44, 128)], MUTED, "ar", 1.4)
d.t(44, 114, "ORDER", 12, MUTED, MONO, "middle", 600)

# ── Layer stack (L4 above dashed boundary, L3~L1 below) ──────────────────────
LX, LW, LH = 96, 736, 64

layers = [
    ("L4", 104, "CI/CD 파이프라인 로직", "Jenkinsfile · 저장소별 SCM (JCasC 범위 밖)", OK, False),
    ("L3", 216, "전역 시스템 설정 (JCasC)", "jenkins.yaml · 설치된 플러그인 Descriptor 매핑", ACC, True),
    ("L2", 296, "바이너리 · 플러그인", "Helm Chart · plugins.txt (installPlugins)", INFO, False),
    ("L1", 376, "인프라 · 영속 볼륨", "Terraform · VM · 네트워크 · PVC (빌드 이력)", MUTED, False),
]

# Split dashed boundary line between L4 and L3 (clean gap around label, no text-line overlap)
BOUND_Y = 192
MID_X = LX + LW // 2
d.line(LX, BOUND_Y, MID_X - 72, BOUND_Y, OK, 1.2, "6 4")
d.line(MID_X + 72, BOUND_Y, LX + LW, BOUND_Y, OK, 1.2, "6 4")
d.t(MID_X, BOUND_Y + 4, "JCasC 범위 경계", 13, OK, KR, "middle", 600)

for tag, y, name, sub, col, is_focal in layers:
    if is_focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, 1.1, 6)

    # Index tag box on left
    d.box(LX + 16, y + 18, 44, 28, f"{col}1F", col, 0.9, 4)
    d.t(LX + 38, y + 36, tag, 11, col, MONO, "middle", 600)

    # Layer name (center-left)
    d.t(LX + 80, y + 38, name, 15, ACC if is_focal else INK, KR, "start", 600)

    # Right sublabel
    d.t(LX + LW - 16, y + 37, sub, 13, INK if is_focal else MUTED, KR, "end")

# ── Right-side orthogonal bracket coupling L2 and L3 (same Git commit) ───────
BX = LX + LW + 12  # 844
d.path(f"M {BX} 248 L {BX + 12} 248 L {BX + 12} 328 L {BX} 328", INFO, 1.4)
d.t(BX + 20, 284, "동시 커밋", 13, INFO, KR, "start", 600)
d.t(BX + 20, 304, "L2 · L3", 11, MUTED, MONO, "start", 600)

# ── Legend (all 4 layer colors represented) ──────────────────────────────────
d.legend(
    468,
    [
        ("L3 JCasC (핵심)", ACC),
        ("L2 플러그인 (동시 커밋)", INFO),
        ("L1 인프라·PVC", MUTED),
        ("L4 범위 밖·SCM", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-02.gitops-three-layers.svg"
d.save(str(out_path))
print("saved", out_path)
