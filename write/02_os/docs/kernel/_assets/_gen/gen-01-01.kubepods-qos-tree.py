# -*- coding: utf-8 -*-
# 타입 스펙: type-tree
# 01-01.kubepods-qos-tree — Kubernetes kubepods.slice 아래 QoS 3클래스와 컨테이너 scope 트리 배치
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 44


W, H = 920, 488
LEG_Y = 440
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "LINUX · KERNEL · 01-01 TREE",
    "kubepods.slice 트리와 QoS 3클래스 매핑",
    "systemd cgroup 드라이버 환경에서 kubepods.slice 아래 Guaranteed, Burstable, BestEffort 세 QoS 클래스와 컨테이너 scope 가 배치되는 계층 트리",
    lead="Guaranteed 는 루트 직속, Burstable · BestEffort 는 클래스 slice 아래에 배치되어 퇴출 우선순위를 나눈다",
)

# Column centers (3 branches, multiples of 4)
CX = [164, 460, 756]
NW = 256
NH = 52
ROOT_W, ROOT_H = 300, 52
ROOT_X, ROOT_Y = 460 - ROOT_W // 2, 100

Y1 = 188  # Tier 1: Guaranteed pod / Burstable slice / BestEffort slice
Y2 = 276  # Tier 2: Guaranteed scope / Burstable pod / BestEffort pod
Y3 = 364  # Tier 3: Burstable scope / BestEffort scope

BUS_Y = 168

# 1. Orthogonal tree connectors BEFORE nodes
# Root down to horizontal bus
d.line(460, ROOT_Y + ROOT_H, 460, BUS_Y, MUTED, 1.2)
d.line(CX[0], BUS_Y, CX[2], BUS_Y, MUTED, 1.2)
for cx in CX:
    d.arrow([(cx, BUS_Y), (cx, Y1 - 2)], MUTED, "ar", 1.2)

# Tier 1 -> Tier 2
d.arrow([(CX[0], Y1 + NH), (CX[0], Y2 - 2)], OK, "ok", 1.2)
d.arrow([(CX[1], Y1 + NH), (CX[1], Y2 - 2)], WARN, "warn", 1.2)
d.arrow([(CX[2], Y1 + NH), (CX[2], Y2 - 2)], BAD, "bad", 1.2)

# Tier 2 -> Tier 3 (Burstable & BestEffort)
d.arrow([(CX[1], Y2 + NH), (CX[1], Y3 - 2)], INFO, "info", 1.2)
d.arrow([(CX[2], Y2 + NH), (CX[2], Y3 - 2)], INFO, "info", 1.2)

# 2. Root node (Focal: ACC)
d.tone(ROOT_X, ROOT_Y, ROOT_W, ROOT_H, ACC, 6, "18", 1.5)
d.t(460, ROOT_Y + 22, "/sys/fs/cgroup/kubepods.slice", 12, ACC, MONO, "middle", 700)
d.t(460, ROOT_Y + 42, "kubelet systemd 최상위 슬라이스", 13, INK, KR, "middle")


def card(cx, y, title, sub, tone, sub_mono=True):
    x = cx - NW // 2
    d.tone(x, y, NW, NH, tone, 6, "14", 1.2)
    t_kr = any("가" <= ch <= "힣" for ch in title)
    d.t(cx, y + 22, title, 13 if t_kr else 12, tone, KR if t_kr else MONO, "middle", 600)
    d.t(cx, y + 42, sub, 11 if sub_mono else 13, MUTED, MONO if sub_mono else KR, "middle")


# Tier 1
card(CX[0], Y1, "Guaranteed (최후 퇴출)", "kubepods-pod<UID>.slice", OK, True)
card(CX[1], Y1, "Burstable (2순위 퇴출)", "kubepods-burstable.slice", WARN, True)
card(CX[2], Y1, "BestEffort (1순위 퇴출)", "kubepods-besteffort.slice", BAD, True)

# Tier 2
card(CX[0], Y2, "cri-containerd-<id>.scope", "컨테이너 직접 소속", INFO, False)
card(CX[1], Y2, "kubepods-burstable-pod<UID>", "requests < limits", WARN, True)
card(CX[2], Y2, "kubepods-besteffort-pod<UID>", "requests · limits 미지정", BAD, False)

# Tier 3
card(CX[1], Y3, "cri-containerd-<id>.scope", "컨테이너 cgroup", INFO, False)
card(CX[2], Y3, "cri-containerd-<id>.scope", "컨테이너 cgroup", INFO, False)

d.legend(
    LEG_Y,
    [
        ("루트 슬라이스", ACC),
        ("Guaranteed", OK),
        ("Burstable", WARN),
        ("BestEffort", BAD),
        ("컨테이너 scope", INFO),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-01.kubepods-qos-tree.svg")
d.save(out)
print("ok gen-01-01.kubepods-qos-tree")
