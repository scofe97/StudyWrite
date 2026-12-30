#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Kubelet Checkpoint API 요청·CRI/CRIU 덤프·격리 호스트 회수·노드 원본 파기 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 884
assert W % 4 == 0 and H % 4 == 0


def has_kr(s):
    return any("가" <= c <= "힣" for c in str(s))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px 이상(폭 1000 기준 1.3%), ASCII·값은 MONO 로 구분한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start", 400)

    def lanes(self, names, y0=132, lane_w=184):
        self.LX = {}
        xs = [116, 308, 500, 692, 884]
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            if has_kr(sub):
                self.t(x, y0 + 39, sub, 13, MUTED, KR)
            else:
                sz_s = 10 if len(sub) >= 24 else 11
                self.t(x, y0 + 39, sub, sz_s, MUTED, MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def _halo_text(self, x, y, txt, size, fill, fam, weight=400):
        est_w = sum(size * 1.0 if has_kr(ch) else size * 0.62 for ch in str(txt)) + 12
        self.o.append(
            f'<rect x="{x - est_w / 2:.1f}" y="{y - size:.1f}" width="{est_w:.1f}" '
            f'height="{size + 4}" rx="2" fill="{PAPER}"/>'
        )
        self.t(x, y, txt, size, fill, fam, "middle", weight)

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mx_override=None, halo=False):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 6 * sgn} {y} L {x2 - 6 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = mx_override if mx_override is not None else (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 12
        lfam = KR if has_kr(label) else MONO
        if halo:
            self._halo_text(mx, y - 8, label, lsz, c, lfam, 600)
        else:
            self.t(mx, y - 8, label, lsz, c, lfam, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            sfam = KR if has_kr(sub) else MONO
            if halo:
                self._halo_text(mx, y + 18, sub, ssz, MUTED, sfam, 400)
            else:
                self.t(mx, y + 18, sub, ssz, MUTED, sfam)

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 24, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 13}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 24, lab, 13, MUTED, KR, "start")
            x += 48 + sum(13 if has_kr(ch) else 8 for ch in lab)


d = KrSeq(
    W,
    H,
    "SEQUENCE · KUBELET CHECKPOINT API & FORENSIC FLOW",
    "Kubelet Checkpoint API 덤프·회수·원본 파기 시퀀스",
    "대응자가 kubelet :10250/checkpoint 엔드포인트를 호출하면 CRI 런타임과 CRIU 가 실행 중 컨테이너를 "
    "일시 동결해 덤프하고 런타임이 .tar(0600) 를 만든 뒤 즉시 재개하며, 대응자가 SCP·mTLS 로 격리 호스트에 "
    "회수하고 SHA-256 일치 확인 뒤 노드 로컬 원본을 unlink 로 삭제하는 시간순 흐름이다.",
    lead="kubelet 요청으로 덤프한 .tar 를 대응자가 암호화 회수·해시 검증한 뒤 노드 원본을 즉시 삭제합니다",
)

# 시작 요청 트리거 배지 (lane 1 상단 16px 여유)
d.box(24, 92, 184, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(116, 109, "시작: 침해 파드 탐지", 13, INFO, KR, "middle", 600)

lanes = [
    ("대응자", "Responder · curl/회수"),
    ("kubelet", ":10250 · AuthZ"),
    ("CRI 런타임", "CRI-O · containerd"),
    ("CRIU · 노드 FS", "/var/lib/kubelet/checkpoints"),
    ("격리 분석 호스트", "checkpointctl"),
]
d.lanes(lanes, y0=132, lane_w=184)
d.rails(820)

# Activation bars (4px grid)
d.act("대응자", 204, 728, INFO)
d.act("kubelet", 208, 524, INFO)
d.act("CRI 런타임", 268, 464, INFO)
d.act("CRIU · 노드 FS", 328, 404, ACC)
d.act("CRIU · 노드 FS", 568, 620, WARN)
d.act("격리 분석 호스트", 604, 676, OK)
d.act("CRIU · 노드 FS", 712, 732, BAD)

# 1. Checkpoint API 호출
d.msg(
    "대응자",
    "kubelet",
    "1 POST /checkpoint",
    216,
    INFO,
    "info",
    sub="nodes/checkpoint 인가",
)

# 2. CRI CheckpointContainer 호출
d.msg(
    "kubelet",
    "CRI 런타임",
    "2 CheckpointContainer",
    276,
    INFO,
    "info",
    sub="CRI gRPC · timeout",
)

# 3. CRIU 일시 정지 및 덤프 (Focal 1곳: ACC)
d.msg(
    "CRI 런타임",
    "CRIU · 노드 FS",
    "3 일시 정지 · CRIU 덤프",
    336,
    ACC,
    "acc",
    sub="pages · rootfs",
)

# 4. 런타임 .tar(0600) 생성 및 컨테이너 재개
d.msg(
    "CRIU · 노드 FS",
    "CRI 런타임",
    "4 런타임 .tar(0600)",
    396,
    OK,
    "ok",
    dash="4 3",
    sub="종료 없이 즉시 재개",
)

# 5. CRI 응답 반환
d.msg(
    "CRI 런타임",
    "kubelet",
    "5 CRI 완료 반환",
    456,
    OK,
    "ok",
    dash="4 3",
)

# 6. HTTP 200 OK 및 경로 반환
d.msg(
    "kubelet",
    "대응자",
    "6 200 OK · 경로 반환",
    516,
    OK,
    "ok",
    dash="4 3",
    sub="items: [*.tar]",
)

# 7a. 대응자 주도 암호화 회수 요청
d.msg(
    "대응자",
    "CRIU · 노드 FS",
    "7a 암호화 회수 요청",
    576,
    WARN,
    "warn",
    sub="SCP · mTLS",
    halo=True,
)

# 7b. 사본 전송 및 해시 계산
d.msg(
    "CRIU · 노드 FS",
    "격리 분석 호스트",
    "7b 사본 전송",
    612,
    WARN,
    "warn",
    sub="SHA-256 계산",
)

# 7c. 양측 SHA-256 일치 확인 귀환
d.msg(
    "격리 분석 호스트",
    "대응자",
    "7c SHA-256 일치 확인",
    668,
    OK,
    "ok",
    dash="4 3",
    sub="양측 해시 대조",
    mx_override=596,
    halo=True,
)

# 8. 노드 로컬 원본 즉시 삭제 (unlink)
d.msg(
    "대응자",
    "CRIU · 노드 FS",
    "8 노드 로컬 .tar 파기",
    720,
    BAD,
    "bad",
    sub="즉시 삭제(unlink)",
    halo=True,
)

# 9. 격리 호스트 오프라인 분석 (우측 레인 중앙 박스, x=792..976)
d.box(792, 752, 184, 44, PAPER2, OK, sw=1.2, r=6)
d.t(884, 770, "9 오프라인 해부", 13, OK, KR, "middle", 600)
d.t(884, 788, "inspect · memparse", 11, MUTED, MONO, "middle", 400)

LEG_Y = 836
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("API·CRI 호출", INFO),
        ("CRIU 덤프(핵심)", ACC),
        ("완료·해시·분석", OK),
        ("암호화 회수", WARN),
        ("원본 파기", BAD),
    ],
)

out = ASSETS / "05-02.checkpoint-flow.svg"
d.save(str(out))
print("wrote", out)
