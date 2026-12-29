#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 물리 디스크(/dev/sdb~sdd + spare /dev/sde) → vdev(raidz1-0 · spare) → zpool(backup, focal 1곳) → 논리 계층(dataset backup/ww1 · backup/secure · zvol) 3개 계층 구획과 우측 체크섬 자가 복구 경로(1~4)를 직각 화살표로 표현한 아키텍처 도식.
"""ZFS 통합 스택(물리 디스크→vdev→zpool→dataset/zvol)과 체크섬 자가 복구 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ZfsArch13(D):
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
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def step_box(self, x, y, w, h, code, label, c):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
        self.o.append(
            f'<rect x="{x + 8}" y="{y + (h - 22) // 2}" width="24" height="22" rx="9" '
            f'fill="{c}28" stroke="{c}" stroke-width="1"/>'
        )
        self.t(x + 20, y + h // 2 + 4, code, 11, c, MONO, "middle", 700)
        lf = KR if _has_kr(label) else MONO
        self.t(x + 42, y + h // 2 + 5, label, 13 if lf == KR else 12, INK, lf, "start", 500)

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


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 920, 616
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

d = ZfsArch13(
    W,
    H,
    "ARCHITECTURE · 03-02 §1",
    "ZFS 통합 스택과 체크섬 자가 복구 경로",
    "물리 디스크(/dev/sdb~sdd, 예비 /dev/sde)에서 raidz1-0과 spare vdev, zpool backup(강조), 상위 dataset(backup/ww1 quota 2G, backup/secure aes-256-gcm)과 zvol로 이어지는 3개 계층 구획과 우측 체크섬 자가 복구(1~4) 경로를 그린 아키텍처 도식.",
    lead="시작: 읽기·zpool scrub 요청이 체크섬 불일치를 감지하면 패리티로 즉시 복구합니다",
)

# ── 1. 좌측 3개 계층 구획 (z-order: zones → arrows → nodes) ────────────────
ZX, ZW = 16, 672  # x = 16..688

# Zone 1: 논리 계층 (y = 104..216, h = 112)
d.zone_in(ZX, 104, ZW, 112, "논리 계층")
# Zone 2: 풀·vdev 계층 (y = 232..404, h = 172)
d.zone_in(ZX, 232, ZW, 172, "풀·vdev 계층")
# Zone 3: 물리 디스크 (y = 420..524, h = 104)
d.zone_in(ZX, 420, ZW, 104, "물리 디스크")

# 우측 자가 복구 트랙 (x = 708..904, w = 196, cx = 806)
RX, RW = 708, 196
RCX = RX + RW // 2
d.t(RCX, 124, "자가 복구 경로", 13, OK, KR, "middle", 700)

# ── 2. 직각 화살표 (nodes 보다 먼저 그려 z-order 확보) ────────────────────
# 디스크 중심 x: sdb=100, sdc=252, sdd=404, sde=580
# 물리 디스크(y=460) → vdev(y=388) [길이 70px]
d.arrow([(100, 460), (100, 390)], INFO, m="info", sw=1.4)
d.arrow([(252, 460), (252, 390)], BAD, m="bad", sw=1.5)
d.arrow([(404, 460), (404, 390)], INFO, m="info", sw=1.4)
d.arrow([(580, 460), (580, 390)], WARN, m="warn", sw=1.3, dash="4 3")

# vdev(y=340) → zpool backup(y=312) [길이 28px -> 36px 되도록 y 조정: vdev y=344..388, zpool y=264..312 -> gap 32px]
d.arrow([(252, 344), (252, 314)], OK, m="ok", sw=1.5)
d.arrow([(580, 344), (580, 314)], WARN, m="warn", sw=1.3, dash="4 3")

# zpool backup(y=264) → 논리 계층(y=200) [길이 62px]
# 논리 노드 중심 x: ww1=140, secure=364, zvol=580
d.arrow([(140, 264), (140, 202)], INFO, m="info", sw=1.4)
d.arrow([(364, 264), (364, 202)], WARN, m="warn", sw=1.4)
d.arrow([(580, 264), (580, 202)], INFO, m="info", sw=1.4)

# 우측 자가 복구 트랙: 1 → 2 → 3 → 4 (y=148..196, 232..280, 316..364, 400..448 -> 각 간격 36px)
d.arrow([(RCX, 196), (RCX, 230)], INFO, m="info", sw=1.5)
d.arrow([(RCX, 280), (RCX, 314)], BAD, m="bad", sw=1.5)
d.arrow([(RCX, 364), (RCX, 398)], OK, m="ok", sw=1.5)

# ── 3. 좌측 계층 노드 배치 ──────────────────────────────────────────────────
# Zone 1: 논리 계층 (y = 144..200, h = 56)
d.node(36, 144, 208, 56, "backup/ww1", "quota 2G", c=INFO)
d.node(260, 144, 208, 56, "backup/secure", "aes-256-gcm", c=WARN)
d.node(484, 144, 188, 56, "zvol", "블록 장치", c=INFO)

# Zone 2: zpool (FOCAL 1곳, y = 264..312, h = 48)
d.node(36, 264, 636, 48, "zpool · backup", "CoW · 블록 체크섬", c=ACC, focal=True)

# Zone 2: vdev (y = 344..388, h = 44)
d.node(36, 344, 432, 44, "raidz1-0", "장애 1개 허용", c=OK)
d.node(484, 344, 188, 44, "spare", "예비 교체 대기", c=WARN)

# Zone 3: 물리 디스크 (y = 460..508, h = 48)
d.node(36, 460, 128, 48, "/dev/sdb", "데이터·패리티", c=INFO)
d.node(188, 460, 128, 48, "/dev/sdc", "손상 블록", c=BAD)
d.node(340, 460, 128, 48, "/dev/sdd", "데이터·패리티", c=INFO)
d.node(484, 460, 188, 48, "/dev/sde", "hot spare", c=WARN)

# ── 4. 우측 체크섬 자가 복구 단계 (1~4 + scrub 카드) ──────────────────────────
d.step_box(RX, 148, RW, 48, "1", "읽기·scrub", INFO)
d.step_box(RX, 232, RW, 48, "2", "체크섬 불일치", BAD)
d.step_box(RX, 316, RW, 48, "3", "패리티 재계산", OK)
d.step_box(RX, 400, RW, 48, "4", "손상 블록 복구", OK)

# ── 5. 범례 (하단 여유 28px >= 16px) ───────────────────────────────────────
LEG_Y = 564
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("기본 구성", INFO),
        ("이중화·복구", OK),
        ("암호화·예비", WARN),
        ("체크섬 오류", BAD),
        ("통합 풀 (강조)", ACC),
    ],
)

out = d.save("03-02.zfs-pool-vdev-stack.svg")
print("saved:", out)
