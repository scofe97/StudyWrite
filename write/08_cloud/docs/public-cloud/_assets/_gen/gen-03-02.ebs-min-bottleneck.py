#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""이중 관문 min(EC2 대역폭, EBS 볼륨 합산)과 택일 구성 A안(8 TiB×1) 대 B안(2 TiB×4 Stripe) 장애 경계 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 520
LEG_Y = 464
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "ARCHITECTURE · EC2 EBS MIN BOTTLENECK",
    "EBS-optimized 이중 관문과 다중 볼륨 장애 경계",
    "r7g.2xlarge(기준 312.5 MB/s≈298 MiB/s, 30분 버스트 1,250 MB/s≈1,192 MiB/s)가 EBS 전용망의 "
    "min(EC2, 볼륨 합산) 관문을 거쳐 택일 구성인 A안(단일 8 TiB st1) 또는 B안(2 TiB×4 Stripe)에 연결되는 구조와 "
    "RAID0 무이중화로 1볼륨 손상 시 전체 유실되는 장애 경계를 대조합니다.",
    lead="A안·B안은 택일 구성 · 실측은 min(EC2, 볼륨)으로 잘리며 2 TiB×4는 손실 확률 약 4배를 동반합니다",
)

# 1. 실행 계층·장애 경계 Zone 먼저 그림 (z-order: zones -> arrows -> nodes)
d.zone(20, 112, 208, 316, "EC2 컴퓨트", size=13)
d.zone(540, 112, 440, 144, "A안: 단일 8 TiB", size=13)
d.zone(540, 280, 440, 148, "B안: 2 TiB × 4", size=13)

# 노드 좌표 (전부 4의 배수)
EC2 = (36, 212, 176, 112)      # right=212, cy=268
GATE = (284, 212, 184, 112)    # left=284, right=468, cy=268
V1 = (560, 136, 400, 108)      # left=560, cy=190
V4 = (560, 308, 196, 104)      # left=560, right=756, cy=360
SPOF = (808, 308, 152, 104)    # left=808, right=960, cy=360

# 2. 직각 화살표 먼저 그림 (z-order 규칙)
# Arrow 1: EC2 -> GATE (수평 72px)
d.arrow([(212, 268), (284, 268)], INFO, "info", 1.5)
d.t(248, 254, "1", 11, INFO, MONO, "middle", 700)
d.t(248, 290, "EBS I/O", 11, INFO, MONO, "middle", 600)

# Arrow 2a: GATE -> V1 (A안 택일, 점선 분기)
d.path("M 468 244 H 496 Q 504 244 504 236 V 198 Q 504 190 512 190 H 560", WARN, 1.4, m="warn", dash="5 3")
d.t(528, 176, "2a", 11, WARN, MONO, "middle", 700)

# Arrow 2b: GATE -> V4 (B안 택일, 강조 실선)
d.path("M 468 292 H 496 Q 504 292 504 300 V 352 Q 504 360 512 360 H 560", ACC, 1.8, m="acc")
d.t(528, 346, "2b", 11, ACC, MONO, "middle", 700)

# Arrow 3: V4 -> SPOF (수평 52px, dashed BAD)
d.arrow([(756, 360), (808, 360)], BAD, "bad", 1.4, "4 3")
d.t(782, 346, "3", 11, BAD, MONO, "middle", 700)
d.t(782, 382, "장애", 13, BAD, KR, "middle", 600)

# 3. 노드 그림 (한글 13px로 1.3% 가독성 목표 충족, 모든 라벨 16자 이내)
# EC2 노드
x, y, w, h = EC2
d.box(x, y, w, h, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(x + w // 2, y + 24, "시작: r7g.2xlarge", 13, INFO, KR, "middle", 700)
d.t(x + w // 2, y + 50, "기준 298 MiB/s", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 74, "30분 1,192 MiB/s", 13, MUTED, KR, "middle")
d.t(x + w // 2, y + 98, "312.5·1,250 MB/s", 11, MUTED, MONO, "middle")

# GATE 노드 (유일한 강조 노드)
x, y, w, h = GATE
d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
d.t(x + w // 2, y + 24, "EBS 전용망 관문", 13, ACC, KR, "middle", 700)
d.t(x + w // 2, y + 50, "min(EC2, 볼륨)", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 76, "지속 298 MiB/s", 13, ACC, KR, "middle", 700)
d.t(x + w // 2, y + 98, "A안·B안 택일", 13, MUTED, KR, "middle")

# V1 노드 (A안 단일 볼륨)
x, y, w, h = V1
d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
d.t(x + w // 2, y + 24, "st1 8 TiB × 1", 13, WARN, MONO, "middle", 700)
d.t(x + w // 2, y + 48, "최대 500 IOPS", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 72, "버스트 500 MiB/s", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 96, "기준 320 MiB/s", 13, MUTED, KR, "middle")

# V4 노드 (B안 4볼륨 Stripe)
x, y, w, h = V4
d.tone(x, y, w, h, OK, r=6, op="14", sw=1.1)
d.t(x + w // 2, y + 24, "st1 2 TiB × 4", 13, OK, MONO, "middle", 700)
d.t(x + w // 2, y + 48, "최대 2,000 IOPS", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 72, "버스트 2,000 MiB/s", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 96, "기준 320 MiB/s 동일", 13, OK, KR, "middle", 600)

# SPOF 노드 (장애 경계)
x, y, w, h = SPOF
d.tone(x, y, w, h, BAD, r=6, op="14", sw=1.1)
d.t(x + w // 2, y + 24, "무이중화 위험", 13, BAD, KR, "middle", 700)
d.t(x + w // 2, y + 50, "1개 손상 → 유실", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 74, "손실 확률 약 4×", 13, BAD, KR, "middle", 600)
d.t(x + w // 2, y + 96, "앱 복제 필수", 13, MUTED, KR, "middle")

d.legend(
    LEG_Y,
    [
        ("EC2 대역폭", INFO),
        ("이중 관문", ACC),
        ("A안 단일", WARN),
        ("B안 4분할", OK),
        ("장애 경계", BAD),
    ],
)

out = ASSETS / "03-02.ebs-min-bottleneck.svg"
d.save(str(out))
print(f"wrote {out.name}")
