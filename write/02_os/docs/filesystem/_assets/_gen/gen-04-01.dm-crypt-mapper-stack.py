#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 유저공간(앱 I/O·/etc/fstab·cryptsetup·/etc/crypttab), 커널 공간(VFS·XFS /mnt/ENC·/dev/mapper/enc_volume·단일 focal dm-crypt 변환 계층), 물리 파티션(/dev/sde1의 LUKS2 헤더와 암호화 데이터 영역) 3개 실행 계층 구획에서 읽기·쓰기 데이터 경로와 부팅 복호화·마운트 개입 지점을 보이는 아키텍처 도식.
"""dm-crypt 커널 블록 변환 계층·/dev/mapper 매핑·crypttab/fstab 부팅 개입 아키텍처 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Arch13(D):
    """한글 13px 가독성과 내부 존 헤더 규약을 지키는 Architecture 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def zone_in(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = _has_kr(label)
        self.t(x + 16, y + 22, label, 13 if kr else 12, c, KR if kr else MONO, "start", 600)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK if c == INFO else c
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, INK if focal else MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격 4의 배수) ────────────────────────────────
W, H = 960, 580
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 04-01 §2",
    "dm-crypt 블록 변환 계층과 부팅 개입 지점",
    "유저공간(앱 파일 I/O, /etc/fstab, cryptsetup과 /etc/crypttab), 커널 공간(VFS·XFS /mnt/ENC, 가상 블록 장치 /dev/mapper/enc_volume, dm-crypt 실시간 변환), 물리 파티션(/dev/sde1의 LUKS2 헤더와 암호화 데이터 영역) 3개 실행 구획과 읽기·쓰기·부팅 제어 경로를 보이는 아키텍처 도식.",
    lead="시작: 앱 평문 I/O는 /dev/mapper와 dm-crypt를 거쳐 암호문으로 저장되며, 부팅 시 crypttab·fstab이 열기·마운트를 연결합니다",
)

# ── 1. 3개 실행 계층 구획 (z-order: zones → arrows → nodes) ────────────────
# Zone 1: 유저공간 · Ring 3 (y=100..204, h=104)
d.zone_in(16, 100, 928, 104, "유저공간 · Ring 3")
# Zone 2: 커널 공간 · Ring 0 (y=244..364, h=120)
d.zone_in(16, 244, 928, 120, "커널 공간 · Ring 0")
# Zone 3: 물리 · /dev/sde1 (y=404..516, h=112)
d.zone_in(16, 404, 928, 112, "물리 · /dev/sde1")

# 열 좌표 (3열 정합)
C1_X, C1_W = 40, 224   # x=40..264, cx=152
C2_X, C2_W = 328, 260  # x=328..588, cx=458
C3_X, C3_W = 652, 268  # x=652..920, cx=786
C1_CX = C1_X + C1_W // 2  # 152
C2_CX = C2_X + C2_W // 2  # 458
C3_CX = C3_X + C3_W // 2  # 786

# 행 좌표
Y1, H1 = 136, 56   # y=136..192
Y2, H2 = 284, 60   # y=284..344, mid=314
Y3, H3 = 440, 60   # y=440..500

# ── 2. 직각 연결 화살표 (nodes 보다 먼저 그림, 교차 0건) ───────────────────
# 1: 앱 I/O -> VFS·XFS (수직, 92px)
d.arrow([(C1_CX, Y1 + H1), (C1_CX, Y2 - 2)], INFO, "info", 1.5)
d.t(C1_CX + 12, 226, "1 평문 I/O", 13, INFO, KR, "start", 600)

# 2: VFS·XFS -> /dev/mapper/enc_volume (수평, 64px)
d.arrow([(C1_X + C1_W, Y2 + H2 // 2), (C2_X - 2, Y2 + H2 // 2)], OK, "ok", 1.5)
d.t((C1_X + C1_W + C2_X) // 2, Y2 + H2 // 2 - 12, "2", 11, OK, MONO, "middle", 700)

# 3: /dev/mapper/enc_volume -> dm-crypt (수평, 64px)
d.arrow([(C2_X + C2_W, Y2 + H2 // 2), (C3_X - 2, Y2 + H2 // 2)], ACC, "acc", 1.6)
d.t((C2_X + C2_W + C3_X) // 2, Y2 + H2 // 2 - 12, "3", 11, ACC, MONO, "middle", 700)

# 4: dm-crypt -> 암호화 데이터 영역 (수직, 96px)
d.arrow([(C3_CX, Y2 + H2), (C3_CX, Y3 - 2)], ACC, "acc", 1.6)
d.t(C3_CX - 12, 390, "4 암·복호 I/O", 13, ACC, KR, "end", 600)

# B2 (부팅 마운트): /etc/fstab -> /dev/mapper/enc_volume (dashed WARN, 92px)
d.arrow([(C2_CX, Y1 + H1), (C2_CX, Y2 - 2)], WARN, "warn", 1.4, dash="4 3")
d.t(C2_CX + 12, 226, "B2 마운트 연결", 13, WARN, KR, "start", 600)

# B1 (부팅 복호화): cryptsetup·crypttab -> dm-crypt (dashed WARN, 92px)
d.arrow([(C3_CX, Y1 + H1), (C3_CX, Y2 - 2)], WARN, "warn", 1.4, dash="4 3")
d.t(C3_CX - 12, 226, "B1 open · 키링", 13, WARN, KR, "end", 600)

# ── 3. 노드 배치 ───────────────────────────────────────────────────────────
# Zone 1: 유저공간
d.node(C1_X, Y1, C1_W, H1, "시작: 앱 파일 I/O", "평문 read · write", c=INFO)
d.node(C2_X, Y1, C2_W, H1, "/etc/fstab", "부팅 마운트 규칙", c=WARN)
d.node(C3_X, Y1, C3_W, H1, "cryptsetup · crypttab", "부팅 복호화 개입", c=WARN)

# Zone 2: 커널 공간
d.node(C1_X, Y2, C1_W, H2, "VFS · XFS", "/mnt/ENC", c=INFO)
d.node(C2_X, Y2, C2_W, H2, "/dev/mapper/enc_volume", "가상 블록 장치", c=OK)
d.node(C3_X, Y2, C3_W, H2, "dm-crypt 계층", "실시간 암·복호화", c=ACC, focal=True)

# Zone 3: 물리 파티션 (/dev/sde1) — [LUKS2 헤더 | 암호화 데이터]
d.node(40, Y3, 280, H3, "LUKS2 헤더 16 MiB", "offset 0 · open 참조", c=WARN)
d.node(344, Y3, 576, H3, "암호화 데이터 영역", "AES-XTS 암호문", c=OK)

# ── 4. 범례 (하단 여유 20px >= 16px) ───────────────────────────────────────
LEG_Y = 536
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("평문 파일 경로", INFO),
        ("부팅 · 헤더 제어", WARN),
        ("가상 장치 · 암호문", OK),
        ("dm-crypt 변환 (강조)", ACC),
    ],
)

out = d.save("04-01.dm-crypt-mapper-stack.svg")
print("saved:", out)
