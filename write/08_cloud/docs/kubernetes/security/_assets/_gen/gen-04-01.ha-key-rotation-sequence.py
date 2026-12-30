#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""HA API 서버 3대와 etcd 간 무중단 암호화 키 회전 4국면 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 920
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class HaRotSeq(Seq):
    """폭 1000 기준 한글 13px 이상과 좌측 국면 열을 분리해 선·텍스트 겹침을 없앤다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def lanes(self, names, y0=132, lane_w=152):
        self.LX = {}
        xs = [196, 372, 548, 724, 900]
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 11
            self.t(x, y0 + 39, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def kchip(self, lane, txt, y, c, focal=False):
        """실제 keys 배열 순서 칩. rx=9 배지 형태로 선 위에 배치한다."""
        x = self.LX[lane]
        kr = has_kr(txt)
        sz = 13 if kr else 11
        tw = sum(sz * 1.0 if has_kr(ch) else sz * 0.64 for ch in str(txt))
        w = max(84, round(tw + 18))
        if w % 2 == 1:
            w += 1
        fill = f"{c}24" if focal else PAPER
        sw = 1.6 if focal else 1.2
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="9" '
            f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
        )
        self.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 700 if focal else 600)

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mx_override=None):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * sgn} {y} L {x2 - 6 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = mx_override if mx_override is not None else (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 12
        lfam = KR if has_kr(label) else MONO
        self.t(mx, y - 9, label, lsz, c, lfam, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            sfam = KR if has_kr(sub) else MONO
            self.t(mx, y + 18, sub, ssz, MUTED, sfam, "middle", 400)

    def phase(self, y_div, title, sub, c=MUTED):
        if y_div is not None:
            self.line(16, y_div, self.w - 16, y_div, RULE, 0.8, dash="3 4")
        ty = (y_div + 28) if y_div is not None else 224
        self.t(16, ty, title, 13, c, KR, "start", 700)
        if sub:
            self.t(16, ty + 20, sub, 13, MUTED, KR, "start", 400)

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 24, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 13}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"/>'
            )
            self.t(x + 20, y + 24, lab, 13, MUTED, KR, "start")
            tw = sum(13 if has_kr(ch) else 7.5 for ch in lab)
            x += 36 + round(tw)


d = HaRotSeq(
    W,
    H,
    "SEQUENCE · HA 3-NODE APISERVER ZERO-DOWNTIME KEY ROTATION",
    "HA API 서버 3대 무중단 키 회전 4국면",
    "운영자(kubectl·etcdctl), 컨트롤 플레인 API 서버 3대(apiserver-1..3), etcd 사이에서 "
    "초기 [key-old] 단독 상태에서 1국면 [key-old, key-new] 전 API 서버 읽기 키 선배포, "
    "2국면 [key-new, key-old] 승격 중 etcd 암호문 반환 뒤 apiserver-2 2순위 키 복호화, "
    "3국면 운영자 배치 replace 와 etcdctl 직접 스캔 key-old 0건 확인, "
    "4국면 [key-new] 단독 전환까지 시간순 변화를 보여 준다.",
    lead="전 API 서버에 새 키를 2순위로 먼저 배포한 뒤 쓰기 1순위로 올려 롤링 중 복호화 실패를 막습니다",
)

# 시작 요청 트리거 배지 (상단 중앙 정렬, x=412..588, cx=500)
d.box(412, 92, 176, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(500, 109, "시작: key-new 생성", 13, INFO, KR, "middle", 600)

lanes = [
    ("운영자", "kubectl · etcdctl"),
    ("apiserver-1", "컨트롤 플레인 1"),
    ("apiserver-2", "컨트롤 플레인 2"),
    ("apiserver-3", "컨트롤 플레인 3"),
    ("etcd", "/registry/secrets/"),
]
d.lanes(lanes, y0=132, lane_w=152)
d.rails(856)

# Activation bars
d.act("etcd", 324, 356, INFO)
d.act("apiserver-1", 456, 488, ACC)
d.act("etcd", 456, 540, ACC)
d.act("apiserver-2", 516, 544, OK)
d.act("운영자", 628, 656, OK)
d.act("apiserver-1", 628, 696, OK)
d.act("운영자", 724, 756, OK)
d.act("etcd", 672, 756, OK)

# ── 초기 기준선 (y=204..248) ──────────────────────────────────────────────────
d.phase(None, "기준 상태", None, INFO)
d.kchip("apiserver-1", "[key-old]", 224, INFO)
d.kchip("apiserver-2", "[key-old]", 224, INFO)
d.kchip("apiserver-3", "[key-old]", 224, INFO)
d.kchip("etcd", "...:key-old:", 224, INFO)

# ── 1국면: 전 API 서버 읽기 키 선배포 (y=260..372) ───────────────────────────
d.phase(260, "1국면", "읽기 선배포", WARN)
d.kchip("apiserver-1", "[key-old, key-new]", 288, WARN)
d.kchip("apiserver-2", "[key-old, key-new]", 288, WARN)
d.kchip("apiserver-3", "[key-old, key-new]", 288, WARN)
d.msg(
    "apiserver-3",
    "etcd",
    "1 key-old 쓰기",
    340,
    INFO,
    "info",
    sub="전 API 서버 재기동",
)

# ── 2국면: 쓰기 키 승격 (FOCAL 1곳: apiserver-1 승격 + 2a 쓰기) (y=380..556) ─
d.phase(380, "2국면", "쓰기 승격", ACC)
d.kchip("apiserver-1", "[key-new, key-old]", 416, ACC, focal=True)
d.kchip("apiserver-2", "[key-old, key-new]", 416, WARN)
d.kchip("apiserver-3", "[key-old, key-new]", 416, WARN)
d.msg(
    "apiserver-1",
    "etcd",
    "2a key-new 쓰기",
    472,
    ACC,
    "acc",
    mx_override=812,
)
d.msg(
    "etcd",
    "apiserver-2",
    "2b 암호문 반환",
    528,
    OK,
    "ok",
    dash="4 3",
    sub="API 서버 2순위 복호화",
    mx_override=636,
)

# ── 3국면: 전 노드 승격 후 운영자 배치 replace + etcdctl 직접 스캔 (y=564..772) ─
d.phase(564, "3국면", "배치 재암호화", OK)
d.kchip("apiserver-1", "[key-new, key-old]", 592, OK)
d.kchip("apiserver-2", "[key-new, key-old]", 592, OK)
d.kchip("apiserver-3", "[key-new, key-old]", 592, OK)
d.msg(
    "운영자",
    "apiserver-1",
    "3a 배치 replace",
    640,
    OK,
    "ok",
    sub="운영자 kubectl",
)
d.msg(
    "apiserver-1",
    "etcd",
    "재암호화 쓰기",
    684,
    OK,
    "ok",
    sub="MVCC·Watch 분산",
    mx_override=812,
)
d.msg(
    "운영자",
    "etcd",
    "3b etcdctl 스캔",
    740,
    OK,
    "ok",
    dash="4 3",
    sub="key-old 0건 확인",
    mx_override=284,
)

# ── 4국면: 구 키 제거 및 순차 재기동 (y=780..856) ────────────────────────────
d.phase(780, "4국면", "구 키 제거", OK)
d.kchip("apiserver-1", "[key-new]", 820, OK)
d.kchip("apiserver-2", "[key-new]", 820, OK)
d.kchip("apiserver-3", "[key-new]", 820, OK)
d.kchip("etcd", "전수 key-new:", 820, OK)

LEG_Y = 872
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("기준·유지", INFO),
        ("읽기 키 선배포", WARN),
        ("쓰기 승격(핵심)", ACC),
        ("복호화·완료", OK),
    ],
)

out = ASSETS / "04-01.ha-key-rotation-sequence.svg"
d.save(str(out))
print("wrote", out)
