#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""05-02. OpenStack Nova API · nova-compute · libvirtd/QEMU 비동기 VM 시작 및 폴링 분기."""
import importlib.util
import sys
from pathlib import Path

_assets_dir = Path(__file__).resolve().parent.parent
if (_assets_dir / "dd.py").is_file():
    sys.path.insert(0, str(_assets_dir))
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
else:
    _real_home = Path(str(Path.home()).split("/.agy-homes/")[0])
    _prim = _real_home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    Seq = _mod.Seq
    PAPER, PAPER2, INK, MUTED, SOFT = _mod.PAPER, _mod.PAPER2, _mod.INK, _mod.MUTED, _mod.SOFT
    RULE, ACC, OK, WARN, BAD, INFO = _mod.RULE, _mod.ACC, _mod.OK, _mod.WARN, _mod.BAD, _mod.INFO
    KR, MONO = _mod.KR, _mod.MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class NovaSeq(Seq):
    """한글·영문 폰트 분기, open async 화살표, activation bar·프레임을 지원하는 Seq 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        open_marker = (
            f'<marker id="info-open" viewBox="0 0 8 6" refX="7" refY="3" '
            f'markerWidth="8" markerHeight="6" orient="auto">'
            f'<polyline points="0 0, 8 3, 0 6" fill="none" stroke="{INFO}" stroke-width="1.3"/>'
            f'</marker>'
        )
        idx = self.o.index("</defs>")
        self.o.insert(idx, open_marker)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw

    def lanes_custom(self, names, xs, y0=132, lane_w=172):
        self.LX = {}
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 39, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}10" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def call(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d_dir} {y} L {x2 - 10 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        fam = KR if has_kr(label) else MONO
        sz = 13 if has_kr(label) else 11
        self.t(mx, y - 8, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(mx, y + 18, sub, 13 if has_kr(sub) else 11, MUTED, sfam, "middle")

    def self_step(self, a, label, y, c=MUTED, mk="ar", sub=None):
        x = self.LX[a]
        self.path(f"M {x + 8} {y - 10} L {x + 40} {y - 10} L {x + 40} {y + 10} L {x + 10} {y + 10}", c, 1.4, m=mk)
        fam = KR if has_kr(label) else MONO
        self.t(x + 48, y - 2, label, 13 if has_kr(label) else 11, c, fam, "start", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(x + 48, y + 16, sub, 13 if has_kr(sub) else 11, MUTED, sfam, "start")


W, H = 960, 960
assert W % 4 == 0 and H % 4 == 0

d = NovaSeq(
    W,
    H,
    "VIRTUALIZATION · 05-02 · SEQUENCE",
    "Nova API·libvirt 비동기 VM 시작과 폴링 분기",
    "제어 클라이언트가 POST /servers/{id}/action os-start를 보내면 ALT 분기에서 충돌 시 409 Conflict로 종료하고, 정상 SHUTOFF이면 DB에 task_state=powering-on을 기록한 뒤 nova-compute로 비동기 RPC cast를 발행하고 202 Accepted를 반환한다. nova-compute는 기존 도메인을 정리하고 XML을 재정의(defineXML)한 뒤 createWithFlags로 기동하고 virDomainGetState 확인 후 DB 상태를 갱신한다. 클라이언트는 LOOP에서 1~2초 간격 최대 60초 폴링해 성공(ACTIVE·task_state=null·power_state=1), 실패(ERROR 또는 SHUTOFF·null 롤백), 60초 초과 확인 불가(자동 재전송 금지)로 종료한다.",
    "DB 기록과 비동기 RPC cast 뒤 202를 반환하며, 폴링 루프로 성공·실패·확인 불가(60초 초과)를 분기합니다",
)

# 시작 트리거 배지
d.tone(44, 96, 176, 24, INFO, r=12, op="18", sw=1.0)
d.t(132, 113, "시작: os-start 요청", 13, INFO, KR, "middle", 600)

xs = [132, 372, 612, 852]
d.lanes_custom(
    [
        ("제어 클라이언트", "CLI · 콘솔"),
        ("nova-api", "Compute REST"),
        ("nova-compute", "libvirt driver"),
        ("libvirtd · QEMU", "하이퍼바이저"),
    ],
    xs,
    y0=132,
    lane_w=172,
)
d.rails(888)

# Activation bars
d.act("제어 클라이언트", 196, 868)
d.act("nova-api", 200, 444)
d.act("nova-api", 668, 796)
d.act("nova-compute", 364, 624)
d.act("libvirtd · QEMU", 472, 548)

G01 = 252
G12 = 492
G23 = 732

# 1: action 요청
d.call("제어 클라이언트", "nova-api", "1 POST /servers/{id}/action", 208, INFO, "info", sub='{"os-start": null}', lx=G01)

# ALT 프레임: 409 충돌 종료 vs 정상 접수 (DB 기록 → RPC cast → 202)
A_X, A_Y, A_W, A_H = 44, 244, 612, 208
d.path(
    f"M {A_X} {A_Y} L {A_X + A_W} {A_Y} L {A_X + A_W} {A_Y + A_H} L {A_X} {A_Y + A_H} L {A_X} {A_Y}",
    f"{INK}44",
    1.0,
)
d.o.append(f'<rect x="{A_X}" y="{A_Y}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{INK}44" stroke-width="1"/>')
d.t(A_X + 22, A_Y + 13, "ALT", 10, MUTED, MONO, "middle", 600)
d.t(148, A_Y + 18, "[충돌: ACTIVE·작업·잠김]", 13, BAD, KR, "start", 600)
d.call("nova-api", "제어 클라이언트", "2a 409 Conflict", 292, BAD, "bad", dash="5 3", sub="상태 불일치·잠김 종료", lx=G01)

DIV_Y = 324
d.line(A_X + 8, DIV_Y, A_X + A_W - 8, DIV_Y, f"{INK}44", 1.0, dash="4 3")
d.t(148, DIV_Y + 20, "[정상: SHUTOFF·task 없음]", 13, OK, KR, "start", 600)
# 2b: DB 기록 후 비동기 RPC cast (open arrowhead) → 3: 202 Accepted
d.call("nova-api", "nova-compute", "2b RPC cast start_instance", 376, INFO, "info-open", dash="5 3", sub="DB powering-on 후 발행", lx=G12)
d.call("nova-api", "제어 클라이언트", "3 202 Accepted", 424, OK, "ok", dash="5 3", sub="본문 없음 · 접수 완료", lx=G01)

# 4~6: 도메인 재정의·기동 → 상태 확인 → DB 갱신
d.call("nova-compute", "libvirtd · QEMU", "4 defineXML · createWithFlags", 484, INFO, "info", sub="도메인 정리·XML 재정의", lx=G23)
d.call("libvirtd · QEMU", "nova-compute", "5 virDomainGetState", 536, OK, "ok", dash="5 3", sub="shut off → running", lx=G23)
d.self_step("nova-compute", "6 DB 상태 갱신", 592, OK, "ok", sub="ACTIVE·1 / 실패 복귀")

# LOOP 프레임: 1~2초 간격 폴링 (최대 60초) — 성공·실패 종료 분기
L_X, L_Y, L_W, L_H = 44, 636, 376, 176
d.path(
    f"M {L_X} {L_Y} L {L_X + L_W} {L_Y} L {L_X + L_W} {L_Y + L_H} L {L_X} {L_Y + L_H} L {L_X} {L_Y}",
    f"{INK}44",
    1.0,
)
d.o.append(f'<rect x="{L_X}" y="{L_Y}" width="48" height="18" rx="2" fill="{PAPER}" stroke="{INK}44" stroke-width="1"/>')
d.t(L_X + 24, L_Y + 13, "LOOP", 10, MUTED, MONO, "middle", 600)
d.t(148, L_Y + 18, "[1~2초 폴링 · 최대 60초]", 13, INFO, KR, "start", 600)

d.call("제어 클라이언트", "nova-api", "7 GET /servers/{id}", 684, INFO, "info", sub="상태 3축 재조회", lx=G01)
# FOCAL 1곳: 목표 상태 수렴 응답 (solid accent)
d.call("nova-api", "제어 클라이언트", "8a ACTIVE · power_state=1", 736, ACC, "acc", sub="task=null · 성공 확정", lx=G01)
d.call("nova-api", "제어 클라이언트", "8b ERROR 또는 SHUTOFF", 788, BAD, "bad", dash="5 3", sub="task=null · actions 확인", lx=G01)

# 60초 상한 초과 시 LOOP 탈출 → 확인 불가 판정
d.self_step("제어 클라이언트", "8c 확인 불가 (60초 초과)", 848, WARN, "warn", sub="미수렴 · 자동 재전송 금지")

# 범례 (y=904, 하단 여유 34px >= 16px)
d.legend(
    904,
    [
        ("제어·조회 요청", INFO),
        ("접수·실행·DB", OK),
        ("성공 수렴(초점)", ACC),
        ("확인 불가·금지", WARN),
        ("409·실패 종료", BAD),
    ],
)

out = d.save(str(_assets_dir / "05-02.nova-libvirt-start-sequence.svg"))
print("wrote:", out)
