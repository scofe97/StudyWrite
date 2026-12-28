#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence — Pod 스케줄링 이후 CSIDriver.spec.attachRequired 값에 따라 상단(true · 예: 블록 CSI: VolumeAttachment 생성 → external-attacher VA 감시 후 ControllerPublishVolume → attached: true → kubelet 확인 → NodeStageVolume·NodePublishVolume)과 하단(false · 예: csi-driver-nfs: attachdetach Attach 대상 제외·VA 미생성 → kubelet 이 STAGE 미지원 시 Stage 생략 후 NodePublishVolume 직행)이 갈리는 ALT 시퀀스 대비. focal 은 상단 VA attached: true 전환 1곳.
"""attachRequired true 대 false 볼륨 Attach·Mount 시퀀스 대비 생성기.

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
    """한글 KR 폰트·13px 가독성과 활성화 막대 여백(막대 있음 6px, 없음 2px)을 지키는 Seq 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        self._acts = {}
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def lanes_fixed(self, specs, y0=96, lane_w=164):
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
        self._acts.setdefault(actor, []).append((y1, y2))
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def _has_act(self, actor, y):
        return any(y1 <= y <= y2 for y1, y2 in self._acts.get(actor, ()))

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, tx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        off1 = 6 if self._has_act(a, y) else 2
        off2 = 6 if self._has_act(b, y) else 2
        self.path(f"M {x1 + off1 * d} {y} L {x2 - off2 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = tx if tx is not None else (x1 + x2) // 2
        fam = KR if _has_kr(label) else MONO
        sz = 13 if _has_kr(label) else 12
        self.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if _has_kr(sub) else MONO
            ssz = 13 if _has_kr(sub) else 11
            self.t(mx, y + 16, sub, ssz, MUTED, sfam, "middle", 400)

    def self_loop(self, actor, label, y1, y2, c=INFO, mk="info", sub=None, loop_w=24, lsz=None):
        """레인 오른쪽 자기 처리 루프(텍스트는 루프 오른쪽 start 정렬)."""
        x = self.LX[actor]
        off = 6 if self._has_act(actor, (y1 + y2) // 2) else 2
        sx = x + off
        rx = sx + loop_w
        self.path(f"M {sx} {y1} L {rx} {y1} L {rx} {y2} L {sx} {y2}", c, 1.5, m=mk)
        tx = rx + 8
        fam = KR if _has_kr(label) else MONO
        sz = lsz if lsz is not None else (13 if _has_kr(label) else 11)
        mid = (y1 + y2) // 2
        if sub:
            self.t(tx, mid - 2, label, sz, c, fam, "start", 600)
            sfam = KR if _has_kr(sub) else MONO
            ssz = 13 if _has_kr(sub) else 11
            self.t(tx, mid + 16, sub, ssz, MUTED, sfam, "start", 400)
        else:
            self.t(tx, mid + 4, label, sz, c, fam, "start", 600)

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
        x = 80
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += 30 + int(tw)


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 1000, 768
assert W % 4 == 0 and H % 4 == 0

d = Seq13(
    W,
    H,
    "SEQUENCE · 02-01 §3",
    "attachRequired true 대 false 볼륨 연결 시퀀스",
    "Pod 스케줄링 이후 CSIDriver.spec.attachRequired 가 true 인 블록 CSI 예시는 attachdetach-controller 가 VolumeAttachment 를 만들고 external-attacher 가 VA 를 감시한 뒤 CSI Controller 의 ControllerPublishVolume 을 실행해 attached=true 로 갱신해야 kubelet 이 이를 확인하고 NodeStageVolume·NodePublishVolume 을 수행하는 반면, false 인 csi-driver-nfs 예시는 attachdetach-controller 가 Attach 대상에서 제외해 VA 와 RWO 검사가 빠지고 kubelet 이 STAGE_UNSTAGE_VOLUME 미지원 시 Stage 도 생략해 NodePublishVolume 으로 직행하는 시퀀스 대비 도식.",
    lead="시작: Pod 스케줄링 뒤 attachRequired 로 Attach 가, STAGE capability 로 Stage 가 갈립니다",
)

# ── 5개 참여자 레인 (stride = 196px, lane_w = 164px) ───────────────────────
L_CTL = "API · attachdetach"
L_VA = "VolumeAttachment"
L_ATT = "external-attacher"
L_KUB = "kubelet"
L_NOD = "CSI Node"

d.lanes_fixed(
    [
        (L_CTL, "Scheduler · KCM", 108),
        (L_VA, "storage.k8s.io/v1", 304),
        (L_ATT, "CSI Controller", 500),
        (L_KUB, "Worker Node", 696),
        (L_NOD, "csi.sock · Mount", 892),
    ],
    y0=96,
    lane_w=164,
)
d.rails(700)

# ── ALT 결합 프래그먼트 (상단 true vs 하단 false) ──────────────────────────
FX, FY, FW, FH = 20, 160, 960, 528
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}05" stroke="{INK}38" stroke-width="1"/>'
)
# Operator tab (ALT, mono)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 9, MUTED, MONO, "middle", 600)

# ── 상단 패널: attachRequired: true (예: 블록 CSI) ─────────────────────────
d.t(FX + 56, FY + 16, "[attachRequired: true · 예: 블록 CSI]", 13, INK, KR, "start", 600)

# 활성화 막대 (메시지 호출 전 먼저 등록해 여백 계산에 반영)
d.act(L_CTL, 200, 232)
d.act(L_VA, 208, 444)
d.act(L_ATT, 256, 384)
d.act(L_KUB, 420, 492)
d.act(L_NOD, 464, 496)

d.msg(L_CTL, L_VA, "A1 VA 생성", 216, INFO, "info", sub="attached: false")
d.msg(L_VA, L_ATT, "VA 감시 (Watch)", 264, INFO, "info", dash="4 3")
d.self_loop(L_ATT, "A2 ControllerPublish", 296, 328, WARN, "warn", sub="CSI Controller 호출")
d.msg(L_ATT, L_VA, "A3 attached: true", 372, ACC, "acc", sub="VA status 갱신")
d.msg(L_KUB, L_VA, "A4 kubelet 이 확인", 432, OK, "ok", dash="4 3", sub="attached: true 대기", tx=600)
d.msg(L_KUB, L_NOD, "A5 Stage(지원 시)·Publish", 476, OK, "ok", sub="NodeStage · NodePublish")

# ── ALT 구분선 ─────────────────────────────────────────────────────────────
DIV_Y = 516
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# ── 하단 패널: attachRequired: false (예: csi-driver-nfs) ──────────────────
d.t(FX + 16, DIV_Y + 20, "[attachRequired: false · 예: csi-driver-nfs]", 13, INK, KR, "start", 600)

d.act(L_CTL, 560, 608)
d.act(L_KUB, 624, 668)
d.act(L_NOD, 636, 672)

d.self_loop(L_CTL, "B1 Attach 대상 제외", 568, 596, INFO, "info", sub="CanAttach=false")
d.pill(L_KUB, "Pod 배치 감지", 584, INFO)
d.pill(L_VA, "VA 미생성 · RWO 미검사", 644, BAD)
d.msg(L_KUB, L_NOD, "B2 NodePublishVolume", 648, OK, "ok", sub="Stage 생략(STAGE 미지원)")

# ── 범례 (하단 여유 24px >= 16px) ──────────────────────────────────────────
LEG_Y = 720
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("제어면 · VA 감시/제외", INFO),
        ("백엔드 Attach 호출", WARN),
        ("attached: true (강조)", ACC),
        ("노드 확인 · 마운트", OK),
        ("VA 미생성 · RWO 미검사", BAD),
    ],
)

out = d.save("02-01.attach-required-sequence.svg")
print("saved:", out)
