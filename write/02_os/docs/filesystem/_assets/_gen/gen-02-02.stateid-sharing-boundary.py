#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — Pod JVM(유저공간), 노드 커널(NFSv4.1 클라이언트), NAS·nfsd 서버 3개 실행 구획에서 같은 노드의 같은 마운트를 같은 자격(UID·GID)으로 여는 스레드·다중 파드가 단일 open_stateid X를 공유하고 서버가 seqid를 증가시키는 경계를 보이는 아키텍처 도식. focal 은 노드 커널의 공유 open_stateid X 1곳.
"""NFSv4.1 stateid 공유 단위와 다중 파드 경계 아키텍처 도식 생성기.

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
        self.t(x + 16, y + 24, label, 13 if kr else 12, c, KR if kr else MONO, "start", 600)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False, sub2=None):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub and sub2:
            mid = y + h // 2
            self.t(cx, mid - 18, title, tsz, tc, tf, "middle", 600)
            sf1 = KR if _has_kr(sub) else MONO
            sf2 = KR if _has_kr(sub2) else MONO
            self.t(cx, mid + 4, sub, 13 if sf1 == KR else 12, MUTED, sf1, "middle", 500)
            self.t(cx, mid + 26, sub2, 13 if sf2 == KR else 12, MUTED, sf2, "middle", 500)
        elif sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, MUTED, sf, "middle", 500)
        else:
            self.t(cx, y + h // 2 + 4, title, tsz, tc, tf, "middle", 600)

    def note_box(self, x, y, w, h, title, sub, c=WARN):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{PAPER2}" stroke="{c}" stroke-width="1.0" stroke-dasharray="3 3"/>'
        )
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        sf = KR if _has_kr(sub) else MONO
        self.t(cx, y + h // 2 - 4, title, 13 if tf == KR else 12, c, tf, "middle", 600)
        self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, MUTED, sf, "middle", 400)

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
W, H = 960, 520
assert W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 02-02 §1",
    "NFSv4.1 stateid 공유 경계와 다중 파드 영향",
    "Pod JVM(유저공간), 노드 커널(NFSv4.1 클라이언트), NAS·nfsd 서버 3개 실행 구획에서 같은 노드·같은 마운트·같은 자격(UID·GID)으로 파일 F를 여는 스레드 A·B와 Pod 2가 모두 노드 커널의 단일 open_stateid X에 직접 연결되고 서버가 seqid를 증가시키는 경계를 보이는 아키텍처 도식.",
    lead="시작: 스레드 A·B와 같은 노드의 Pod 2가 같은 자격(UID·GID)으로 파일 F를 열 때",
)

# ── 1. 실행 계층 구획 (z-order: zones → arrows → nodes) ────────────────────
d.zone_in(16, 96, 232, 356, "Pod JVM (유저공간)")
d.zone_in(340, 96, 256, 356, "노드 커널 (NFSv4.1)")
d.zone_in(688, 96, 256, 356, "NAS · nfsd 서버")

# Pod 1 / Pod 2 경계 점선
d.line(24, 316, 240, 316, RULE, 0.9, dash="5 4")
d.t(32, 144, "Pod 1", 12, INFO, MONO, "start", 700)

# ── 2. 직각 연결 화살표 (nodes 보다 먼저 그림) ─────────────────────────────
# 1: Thread A (x=232, y=184) -> Kernel Focal X (x=354, y=184)
d.arrow([(232, 184), (354, 184)], INFO, m="info", sw=1.5)
d.t(292, 172, "1 open(F)", 12, INFO, MONO, "middle", 700)

# 2: Thread B (x=232, y=248) -> Kernel Focal X (x=354, y=248)
d.arrow([(232, 248), (354, 248)], INFO, m="info", sw=1.5)
d.t(292, 236, "2 open(F)", 12, INFO, MONO, "middle", 700)

# 3: Kernel Focal X (x=580, y=224) -> Server Stateid X (x=702, y=224)
d.arrow([(580, 224), (702, 224)], ACC, m="acc", sw=1.6)
d.t(640, 208, "3 OPEN", 12, ACC, MONO, "middle", 700)
d.t(640, 244, "기존 X 갱신", 13, MUTED, KR, "middle", 500)

# 4: Pod 2 (x=232, y=384) -> Kernel Focal X 하단 직접 연결 (x=300, y=280 -> x=354, y=280)
d.arrow([(232, 384), (300, 384), (300, 280), (354, 280)], BAD, m="bad", sw=1.5, dash="4 3")
d.t(296, 408, "4 같은 X 공유", 13, BAD, KR, "middle", 600)

# ── 3. 컴포넌트 노드 및 주석 상자 배치 ──────────────────────────────────────
# Zone 1: Pod JVM (x=32..232, w=200)
d.node(32, 156, 200, 56, "스레드 A · FD 11", "open · close", c=INFO)
d.node(32, 220, 200, 56, "스레드 B · FD 12", "open · close", c=INFO)
d.node(32, 344, 200, 80, "Pod 2 (같은 노드)", "별도 JVM·같은 UID", c=BAD)

# Zone 2: Node Kernel (x=356..580, w=224)
d.node(
    356,
    156,
    224,
    136,
    "공유 open_stateid",
    "식별자 X",
    c=ACC,
    focal=True,
    sub2="열린 수 = 2",
)
# 주석 상자 (화살표 미연결)
d.note_box(356, 352, 224, 72, "주석: 노드 단위 공유", "마지막 close만 송신", c=WARN)

# Zone 3: NAS / nfsd Server (x=704..928, w=224)
d.node(704, 156, 224, 136, "열림 기록 X", "other 96b", c=OK, sub2="seqid 1→2 증가")
d.note_box(704, 352, 224, 72, "공유 키 (서버 기준)", "같은 노드 · UID·GID · 파일", c=OK)

# ── 4. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 472
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("스레드 호출", INFO),
        ("공유 stateid (강조)", ACC),
        ("서버 기록 · seqid", OK),
        ("커널 송신 주석", WARN),
        ("타 파드 직접 공유", BAD),
    ],
)

out = d.save("02-02.stateid-sharing-boundary.svg")
print("saved:", out)
