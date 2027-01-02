# 타입 스펙: type-flowchart
# 3절 spec.source.directory 고착과 Kustomize Tool Detection 분기·복구 흐름
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import ACC, BAD, D, INFO, INK, KR, MONO, MUTED, OK

W, H = 920, 588

d = D(
    W,
    H,
    "ARGOCD · TOOL DETECTION",
    "spec.source.directory 고착과 Kustomize 감지 분기",
    "Application.spec.source.directory 명시 여부에 따라 repo-server가 Directory로 고정해 Kustomization:undefined 오류를 내는 경로, JSON Patch와 hard refresh로 복구하는 경로, Kustomize 자동 감지로 전환하는 정상 경로를 보이는 흐름도",
    lead="ExplicitType() 우선순위로 directory 키가 남으면 kustomization.yaml 자동 감지를 건너뜁니다",
)

# ── 좌표 상수 (전부 4의 배수 · 좌우 여백 64px 대칭) ──────────
CX_L = 228
CX_R = 692
BW = 328
BH = 56
LX = CX_L - BW // 2  # 64
RX = CX_R - BW // 2  # 528
MID_X = 460          # (392 + 528) // 2

# 세로 배치
Y_START, H_START = 96, 48
CY_DEC, DW, DH = 240, 164, 56
Y_ROW3 = 344
Y_ROW4 = 452

# ── 연결선 (노드보다 먼저 그린다 · 전부 직각) ────────────────
# 1: 시작 -> 결정 마름모
d.arrow([(CX_L, Y_START + H_START), (CX_L, CY_DEC - DH - 2)], INFO, "info", 1.4)
d.t(CX_L + 16, 168, "1 ExplicitType()", 12, INFO, MONO, "start", 600)

# 2a: 마름모(Yes) -> 우측 Directory 고정
d.arrow([(CX_L + DW, CY_DEC), (RX - 2, CY_DEC)], BAD, "bad", 1.4)
d.t((CX_L + DW + RX) // 2, CY_DEC - 16, "2a Yes", 12, BAD, MONO, "middle", 600)

# 3a: Directory 고정 -> Kustomization:undefined 오류
d.arrow([(CX_R, CY_DEC + BH // 2), (CX_R, Y_ROW3 - 2)], BAD, "bad", 1.4)
d.t(CX_R + 16, 310, "3a YAML 취급", 12, BAD, KR, "start", 600)

# 4: 오류 -> 복구 패치 -> 좌측 자동 감지 재진입
d.arrow([(CX_R, Y_ROW3 + BH), (CX_R, Y_ROW4 - 2)], INFO, "info", 1.4, dash="4 4")
d.t(CX_R + 16, 430, "4 복구", 12, INFO, KR, "start", 600)
d.arrow(
    [
        (RX, Y_ROW4 + BH // 2),
        (MID_X, Y_ROW4 + BH // 2),
        (MID_X, Y_ROW3 + BH // 2),
        (LX + BW + 2, Y_ROW3 + BH // 2),
    ],
    INFO,
    "info",
    1.4,
    dash="4 4",
)

# 2b: 마름모(No) -> 좌측 자동 감지 실행
d.arrow([(CX_L, CY_DEC + DH), (CX_L, Y_ROW3 - 2)], OK, "ok", 1.4)
d.t(CX_L + 16, 324, "2b No", 12, OK, MONO, "start", 600)

# 3b: 자동 감지 실행 -> KUSTOMIZE 전환 완료
d.arrow([(CX_L, Y_ROW3 + BH), (CX_L, Y_ROW4 - 2)], OK, "ok", 1.4)
d.t(CX_L + 16, 430, "3b 빌드", 12, OK, KR, "start", 600)

# ── 노드: 시작 (Oval, rx=24) ─────────────────────────────────
d.tone(LX, Y_START, BW, H_START, INFO, 24, "14", 1.2)
d.t(CX_L, Y_START + 20, "시작: kustomization.yaml", 13, INFO, KR, "middle", 600)
d.t(CX_L, Y_START + 38, "GetAppSourceType()", 12, INK, MONO, "middle")

# ── 노드: 결정 마름모 (Diamond, Focal ACC 1곳) ───────────────
pts = (
    f"{CX_L},{CY_DEC - DH} "
    f"{CX_L + DW},{CY_DEC} "
    f"{CX_L},{CY_DEC + DH} "
    f"{CX_L - DW},{CY_DEC}"
)
d.o.append(
    f'<polygon points="{pts}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.4"/>'
)
d.t(CX_L, CY_DEC - 6, "spec.source.directory", 13, ACC, MONO, "middle", 600)
d.t(CX_L, CY_DEC + 14, "존재 여부", 12, INK, KR, "middle")

# ── 노드: 우측 실패·복구 경로 ────────────────────────────────
# A1: Directory 고정 (Step Rectangle)
d.tone(RX, CY_DEC - BH // 2, BW, BH, BAD, 6, "14", 1.2)
d.t(CX_R, CY_DEC - 4, "Directory 고정", 13, BAD, KR, "middle", 600)
d.t(CX_R, CY_DEC + 16, "AppType() 생략", 12, INK, KR, "middle")

# A2: 오류 종료 (Oval, rx=24)
d.tone(RX, Y_ROW3, BW, BH, BAD, 24, "14", 1.2)
d.t(CX_R, Y_ROW3 + 24, "Kustomization:undefined", 13, BAD, MONO, "middle", 600)
d.t(CX_R, Y_ROW3 + 44, "Resource not found", 12, INK, MONO, "middle")

# R1: 복구 패치 (Step Rectangle)
d.tone(RX, Y_ROW4, BW, BH, INFO, 6, "14", 1.2)
d.t(CX_R, Y_ROW4 + 24, "remove /spec/source/directory", 12, INFO, MONO, "middle", 600)
d.t(CX_R, Y_ROW4 + 44, "refresh: hard", 12, INK, MONO, "middle")

# ── 노드: 좌측 정상 경로 ────────────────────────────────────
# B1: 자동 감지 실행 (Step Rectangle)
d.tone(LX, Y_ROW3, BW, BH, OK, 6, "14", 1.2)
d.t(CX_L, Y_ROW3 + 24, "자동 감지 실행", 13, OK, KR, "middle", 600)
d.t(CX_L, Y_ROW3 + 44, "AppType() → Kustomize", 12, INK, MONO, "middle")

# B2: 정상 종료 (Oval, rx=24)
d.tone(LX, Y_ROW4, BW, BH, OK, 24, "14", 1.2)
d.t(CX_L, Y_ROW4 + 24, "KUSTOMIZE 전환", 13, OK, KR, "middle", 600)
d.t(CX_L, Y_ROW4 + 44, "Synced · Healthy", 12, INK, MONO, "middle")

# ── 범례 ────────────────────────────────────────────────────
LEG_Y = 540
d.legend(
    LEG_Y,
    [
        ("시작 · 복구", INFO),
        ("핵심 분기 (focal)", ACC),
        ("고착 오류 경로", BAD),
        ("자동 감지 정상", OK),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.tool-detection-lock.svg")
)
d.save(out_path)
print("ok gen-04-01.tool-detection-lock")
