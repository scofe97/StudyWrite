#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: AWS STS API Reference (AssumeRole, GetCallerIdentity), AWS IAM User Guide (The confused deputy problem, Session policies)
# 타입 스펙: type-sequence
"""교차 계정 호출 주체(Account A)가 STS AssumeRole로 Account B 역할의 임시 자격 증명(ASIA…)을 발급받아 대상 API를 호출하는 시퀀스."""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """한글은 KR(12px), 코드·식별자는 MONO(11px)로 갈라 쓰는 Sequence 서브클래스."""

    def lanes(self, names, y0=100, lane_w=152, xs=None):
        self.LX = {}
        n = len(names)
        span = (self.w - 40 - 20) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = xs[i] if xs is not None else 28 + lane_w // 2 + (span * i // (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 12, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 37, sub, 11 if not has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 44
        return self.LX

    def act(self, nm, y1, y2):
        x = self.LX[nm]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sw=1.5):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, sw, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lf = KR if has_kr(label) else MONO
        lsz = 12 if lf == KR else 11
        self.t(mx, y - 10, label, lsz, c, lf, "middle", 600)
        if sub:
            sf = KR if has_kr(sub) else MONO
            ssz = 12 if sf == KR else 11
            self.t(mx, y + 18, sub, ssz, MUTED, sf, "middle")

    def selfmsg_kr(self, a, label, y, c=WARN, mk="warn", sub=None, loop_w=36):
        x = self.LX[a]
        self.path(
            f"M {x + 4} {y - 12} L {x + 4 + loop_w} {y - 12} "
            f"L {x + 4 + loop_w} {y + 12} L {x + 6} {y + 12}",
            c,
            1.4,
            m=mk,
        )
        lx = x + 4 + loop_w + 10
        lf = KR if has_kr(label) else MONO
        lsz = 12 if lf == KR else 11
        self.t(lx, y - 2, label, lsz, c, lf, "start", 600)
        if sub:
            sf = KR if has_kr(sub) else MONO
            ssz = 12 if sf == KR else 11
            self.t(lx, y + 14, sub, ssz, MUTED, sf, "start")


W, H = 920, 712
LEG_Y = 664
assert W % 4 == 0 and H % 4 == 0 and LEG_Y % 4 == 0
assert H - (LEG_Y + 24) >= 16

d = KrSeq(
    W,
    H,
    "AWS STS · CROSS-ACCOUNT ASSUMEROLE SEQUENCE",
    "STS AssumeRole 임시 자격 증명 발급과 호출 흐름",
    "Account A의 호출 주체가 ExternalId와 Session Policy를 담아 AWS STS에 AssumeRole을 요청하면, "
    "STS가 Account A 권한과 Account B 대상 Role의 Trust Policy를 검증한다. "
    "A 권한과 B Trust가 모두 허용되는 성공 구간에서만 ASIA 접두사 임시 자격 증명(TTL 기본 1h)과 SessionToken을 발급받아 "
    "Account B 대상 API를 호출하고, 대상 API가 2절 평가 순서대로 권한을 자체 평가한 뒤 응답한다. "
    "검증에 실패하면 AccessDenied를 반환하고 후속 API 호출은 실행되지 않는다.",
    lead="STS가 A 권한과 B Trust·ExternalId를 검증해 단기 자격(TTL 기본 1h)을 발급하면, 호출 주체가 그 자격으로 API를 호출합니다",
)

# ── 1. 참여자 레인 (4개, 균일 216px 간격 + 우측 selfmsg 여백 확보) ──────────────
d.lanes(
    [
        ("호출 주체", "Account A"),
        ("AWS STS", "STS API"),
        ("대상 Role", "Account B"),
        ("대상 API", "S3 (Account B)"),
    ],
    y0=100,
    lane_w=144,
    xs=[88, 304, 520, 736],
)
d.rails(648)

# ── 2. 시작 트리거 배지 (레인 0 위, 불투명 바탕 + 12px 여백) ──────────────────
lx0 = d.LX["호출 주체"]
d.o.append(f'<rect x="{lx0 - 72}" y="156" width="144" height="24" rx="12" fill="{PAPER}" stroke="none"/>')
d.o.append(f'<rect x="{lx0 - 72}" y="156" width="144" height="24" rx="12" fill="{INFO}18" stroke="{INFO}" stroke-width="1.0"/>')
d.t(lx0, 172, "시작: AssumeRole", 12, INK, KR, "middle", 600)

# ── 3. Combined Fragment ALT (4개 레인 전체, 3a~7 성공 vs 3b 실패 분기) ──────
FX = lx0 - 24        # 64
FR = 892             # selfmsg 라벨까지 포함
FY, FH = 296, 340    # y=296..636
DIV_Y = 556
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FR - FX}" height="{FH}" rx="4" fill="{INK}0A" stroke="{INK}38" stroke-width="1.0"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="40" height="16" rx="2" fill="{PAPER}" stroke="{INK}38" stroke-width="1.0"/>')
d.t(FX + 20, FY + 11, "ALT", 8, MUTED, MONO, "middle", 600)
d.t(lx0 + 12, FY + 32, "[A 권한·B Trust 모두 허용]", 12, OK, KR, "start", 600)
d.line(FX + 8, DIV_Y, FR - 8, DIV_Y, f"{INK}33", 1.0, "4 3")
d.t(lx0 + 12, DIV_Y + 20, "[검증 실패]", 12, BAD, KR, "start", 600)

# ── 4. 활성 막대 (Activation bars — ALT 프레임·구분선과 비겹침) ───────────────
d.act("호출 주체", 200, 284)
d.act("호출 주체", 344, 544)
d.act("호출 주체", 604, 628)
d.act("AWS STS", 204, 284)
d.act("AWS STS", 344, 412)
d.act("AWS STS", 604, 628)
d.act("대상 Role", 252, 284)
d.act("대상 Role", 344, 368)
d.act("대상 API", 444, 544)

# ── 5. 시퀀스 메시지 (번호 1~7, 화살표 직접 표기) ────────────────────────────
# 1. AssumeRole 요청
d.msg(
    "호출 주체",
    "AWS STS",
    "1 AssumeRole",
    208,
    INFO,
    "info",
    sub="ExternalId · Policy",
)

# 2. A 권한 + B Trust Policy 검증
d.msg(
    "AWS STS",
    "대상 Role",
    "2 A 권한·B Trust 검증",
    260,
    INFO,
    "info",
    sub="sts:ExternalId 대조",
)

# 3a. [ALT 통과] Trust 검증 통과 (return = dashed + filled)
d.msg(
    "대상 Role",
    "AWS STS",
    "3a Trust 허용",
    356,
    OK,
    "ok",
    dash="5 3",
)

# 4. [ALT 통과] 유일한 Focal ACC — 임시 자격 증명 발급 (headline success = solid ACC)
d.msg(
    "AWS STS",
    "호출 주체",
    "4 ASIA… + Token",
    392,
    ACC,
    "acc",
    sw=1.8,
    sub="TTL 기본 1h",
)

# 5. [ALT 통과] 발급된 임시 자격 증명으로 Account B API 호출 (midpoint = 레인 1·2 중앙 412)
d.msg(
    "호출 주체",
    "대상 API",
    "5 S3 API 호출",
    448,
    INFO,
    "info",
    sub="ASIA… + SessionToken",
)

# 6. [ALT 통과] 대상 API 자체 권한 평가 (2절 전체 순서 적용)
d.selfmsg_kr(
    "대상 API",
    "6 권한 평가",
    496,
    WARN,
    "warn",
    sub="2절 전체 순서",
    loop_w=36,
)

# 7. [ALT 통과] 응답 반환 (return = dashed + filled)
d.msg(
    "대상 API",
    "호출 주체",
    "7 200 OK (허용)",
    536,
    OK,
    "ok",
    dash="5 3",
)

# 3b. [ALT 실패] 발급 거부 (return = dashed + filled, 후속 API 호출 없음)
d.msg(
    "AWS STS",
    "호출 주체",
    "3b AccessDenied",
    616,
    BAD,
    "bad",
    dash="5 3",
)

# ── 6. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("임시 자격 발급(Focal)", ACC),
        ("요청·호출", INFO),
        ("허용·응답", OK),
        ("권한 평가", WARN),
        ("검증 실패·거부", BAD),
    ],
)

out = ASSETS / "01-01.sts-assumerole-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")
