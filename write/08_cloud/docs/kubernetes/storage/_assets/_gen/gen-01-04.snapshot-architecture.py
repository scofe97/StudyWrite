#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence — 동적 VolumeSnapshot 생성 시 사용자·kubectl → API Server → snapshot-controller → csi-snapshotter → CSI 드라이버·백엔드 간 8단계 메시지 교환, VSC·PVC finalizer 보호, CreateSnapshot RPC 및 readyToUse: true / restoreSize 반영 흐름. focal 은 최종 VS 바인딩·Ready 1곳.
"""동적 VolumeSnapshot 생성·바인딩·상태 반영 시퀀스 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


class Seq13(Seq):
    """한글 KR 폰트·13px 가독성(kr-ratio >= 1.3%)을 지키는 Seq 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def lanes_fixed(self, specs, y0=96, lane_w=160):
        self.LX = {}
        for nm, sub, cx in specs:
            self.LX[nm] = cx
            self.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(cx, y0 + 20, nm, 13 if _has_kr(nm) else 12, INK, KR if _has_kr(nm) else MONO, "middle", 600)
            self.t(cx, y0 + 40, sub, 13 if _has_kr(sub) else 12, MUTED, KR if _has_kr(sub) else MONO, "middle", 400)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, actor, y1, y2):
        x = self.LX[actor]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, tx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = tx if tx is not None else (x1 + x2) // 2
        fam = KR if _has_kr(label) else MONO
        sz = 13 if _has_kr(label) else 12
        self.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if _has_kr(sub) else MONO
            ssz = 13 if _has_kr(sub) else 12
            self.t(mx, y + 16, sub, ssz, MUTED, sfam, "middle", 400)

    def pill(self, actor, txt, y, c):
        x = self.LX[actor]
        sz = 13 if _has_kr(txt) else 12
        tw = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)
        w = int((tw + 24 + 3) // 4 * 4)
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" '
            f'rx="6" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if _has_kr(txt) else MONO, "middle", 600)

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
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 38 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 688
assert W % 4 == 0 and H % 4 == 0

d = Seq13(
    W,
    H,
    "SEQUENCE · 01-04 §1",
    "동적 VolumeSnapshot 생성·바인딩·상태 반영",
    "사용자 kubectl 요청으로 VolumeSnapshot 이 생성되면 snapshot-controller 가 PVC·VolumeSnapshotClass 를 검증해 VolumeSnapshotContent 와 보호 finalizer 를 만들고, csi-snapshotter 가 드라이버 일치 VSC 를 감지해 CSI CreateSnapshot RPC 를 호출한 뒤 snapshotHandle·readyToUse·restoreSize 를 VS 까지 반영하는 8단계 시퀀스.",
    lead="시작: kubectl apply 로 VolumeSnapshot 생성 (source.persistentVolumeClaimName: app-data)",
)

# ── 5개 참여자 레인 (stride = 188px, lane_w = 160px) ───────────────────────
L_USR = "사용자 · kubectl"
L_API = "API Server"
L_CTL = "snapshot-controller"
L_SID = "csi-snapshotter"
L_CSI = "CSI 드라이버 · 백엔드"

d.lanes_fixed(
    [
        (L_USR, "네임스페이스 요청", 104),
        (L_API, "VS · VSC · PVC", 292),
        (L_CTL, "클러스터 공통", 480),
        (L_SID, "드라이버 사이드카", 668),
        (L_CSI, "CreateSnapshot", 856),
    ],
    y0=96,
    lane_w=160,
)
d.rails(624)

# ── 활성화 막대 (메시지 구간에 맞춰 분할, 교차 회피) ───────────────────────
d.act(L_API, 168, 560)
d.act(L_CTL, 220, 292)
d.act(L_CTL, 508, 556)
d.act(L_SID, 324, 500)
d.act(L_CSI, 376, 448)

# ── 1~8단계 메시지 흐름 (stride = 52px, 2홉 화살표 라벨은 빈 간격 x=574) ────
d.msg(L_USR, L_API, "1 VS 생성 요청", 176, INFO, "info", sub="pvc: app-data")
d.msg(L_API, L_CTL, "2 VS 감지 · 검증", 228, INFO, "info", sub="PVC · VSClass 조회")
d.msg(L_CTL, L_API, "3 VSC 생성 · 보호", 280, INFO, "info", sub="volumeHandle · PVC 보호")
d.msg(L_API, L_SID, "4 VSC 감지 (driver)", 332, INFO, "info", sub="snapcontent-<uid>", tx=574)
d.msg(L_SID, L_CSI, "5 CreateSnapshot", 384, WARN, "warn", sub="source_volume_id")
d.msg(L_CSI, L_SID, "6 snapshotHandle", 436, OK, "ok", dash="4 3", sub="size · readyToUse")
d.msg(L_SID, L_API, "7 VSC status 갱신", 488, OK, "ok", sub="handle · restoreSize", tx=574)
d.msg(L_CTL, L_API, "8 VS 바인딩 · Ready", 544, ACC, "acc", sub="readyToUse: true")

# 최종 상태 칩 (API Server 활성화 막대 아래 24px 분리)
d.pill(L_API, "VS Ready · restoreSize 10Gi", 596, OK)

# ── 범례 (하단 여유 24px >= 16px) ──────────────────────────────────────────
LEG_Y = 640
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("요청 · 감시 · VSC 생성", INFO),
        ("CSI CreateSnapshot 호출", WARN),
        ("백엔드 완료 · 상태 갱신", OK),
        ("최종 VS Ready 반영 (강조)", ACC),
    ],
)

out = d.save("01-04.snapshot-architecture.svg")
print("saved:", out)
