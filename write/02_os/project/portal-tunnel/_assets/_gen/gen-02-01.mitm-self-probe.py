# 타입 스펙: type-sequence
# 사실 출처: sdk/mitm.go:47-71,125-237,262-412, sdk/listener.go:577-582,
#   portal/discovery/controller.go:78-79, e2e/mitm_relay_test.go:138-186.
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import Seq, ACC, MUTED, INK, OK, WARN, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

ALT_BG = "#14181E"

def _kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

def _w(t, size):
    return sum(size * (1.0 if "가" <= c <= "힣" else 0.62) for c in str(t)) + 16

class SeqProbe(Seq):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead)
        for name, color in (("ok_left", OK), ("warn_left", WARN)):
            s.o.insert(
                2,
                f'<marker id="{name}" viewBox="0 0 8 8" refX="1" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M8 0 L0 4 L8 8 z" fill="{color}"/></marker>',
            )

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, mask_bg=None):
        x1, x2 = s.LX[a], s.LX[b]
        dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * dd} {y} L {x2 - 10 * dd} {y}", c, 1.4, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        if mask_bg:
            mw = _w(label, 12)
            s.o.append(f'<rect x="{mx - mw / 2}" y="{y - 24}" width="{mw}" height="18" fill="{mask_bg}"/>')
        s.t(mx, y - 10, label, 12, c, _kr(label), "middle", 600)

    def bi_msg(s, a, b, label, y, c=OK, mk_l="ok_left", mk_r="ok", mask_bg=None):
        x1, x2 = s.LX[a], s.LX[b]
        s.o.append(
            f'<path d="M {x1 + 10} {y} L {x2 - 10} {y}" fill="none" stroke="{c}" stroke-width="1.4" marker-start="url(#{mk_l})" marker-end="url(#{mk_r})"/>'
        )
        mx = (x1 + x2) / 2
        if mask_bg:
            mw = _w(label, 12)
            s.o.append(f'<rect x="{mx - mw / 2}" y="{y - 24}" width="{mw}" height="18" fill="{mask_bg}"/>')
        s.t(mx, y - 10, label, 12, c, _kr(label), "middle", 600)

W, H = 920, 740
d = SeqProbe(
    W, H,
    "PORTAL-TUNNEL · MITM SELF-PROBE SEQUENCE",
    "MITM 자가 프로브 — 패스스루와 중간 종단 대조",
    "리버스 세션 준비 직후 백그라운드 워커가 자기 공개 호스트로 접속해 양 끝단의 32바이트 TLS Exporter 값을 대조합니다.",
    lead="패스스루(상단)는 단일 세션이라 Exporter가 같고, 중간 종단(하단)은 세션이 갈라져 불일치가 적발됩니다",
)

ACTORS = [
    ("probe", "프로브 발신", "probeTLSPassthrough"),
    ("relay", "릴레이", "SNI 라우터"),
    ("responder", "터널 수신", "maybeHandleConn"),
]
d.LX = {"probe": 156, "relay": 460, "responder": 764}

for k, nm, sub in ACTORS:
    x = d.LX[k]
    d.box(x - 96, 96, 192, 48, PAPER2, RULE, 1.0)
    d.t(x, 116, nm, 12, INK, _kr(nm), "middle", 600)
    d.t(x, 134, sub, 12 if _kr(sub) == KR else 11, MUTED, _kr(sub))

d.lane_top = 144

# ALT combined fragment 프레임 (라이프라인 뒤에 배경만 먼저 깔고, 테두리는 라이프라인 위에)
FX, FY, FW, FH = 48, 212, 824, 436
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{ALT_BG}" stroke="{RULE}" stroke-width="1.0"/>')

d.rails(664)

# 공통 1단계: 시작 + 논스 예약
d.msg("probe", "relay", "1 시작: TCP + reserveProbe(nonce)", 188, INFO, "info")

# ALT 연산자 탭
d.o.append(f'<rect x="{FX}" y="{FY}" width="48" height="20" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(FX + 24, FY + 14, "ALT", 9, MUTED, MONO, "middle", 600)

# 상단 구간: 정직한 패스스루
d.t(FX + 16, 256, "[정직한 패스스루]", 12, OK, KR, "start", 600)
d.bi_msg("probe", "responder", "2a 단일 TLS 1.3 패스스루", 300, OK, "ok_left", "ok", mask_bg=ALT_BG)
d.msg("probe", "responder", "3a 16B nonce + 패딩(96~320B)", 352, INFO, "info", mask_bg=ALT_BG)
d.box(228, 380, 464, 36, fill=PAPER, stroke=OK, sw=1.1, r=6)
d.t(460, 402, "4a Peek(16) · Exporter E1 == E1 → 통과", 12, OK, KR, "middle", 600)

# ALT 구분선
d.line(FX + 8, 436, FX + FW - 8, 436, RULE, 1.0, dash="4 3")

# 하단 구간: MITM 종단
d.t(FX + 16, 464, "[MITM 종단 · 재암호화]", 12, BAD, KR, "start", 600)
d.bi_msg("probe", "relay", "2b 세션 A 종단", 508, WARN, "warn_left", "warn")
d.bi_msg("relay", "responder", "세션 B 수립", 508, WARN, "warn_left", "warn")
d.msg("probe", "relay", "3b nonce 전달 (세션 A)", 560, BAD, "bad", dash="4 3")
d.msg("relay", "responder", "재암호화 중계 (세션 B)", 560, BAD, "bad", dash="4 3")

# Focal: 불일치 적발 및 차단
d.box(188, 592, 544, 36, fill=PAPER, stroke=ACC, sw=1.4, r=6)
d.tone(188, 592, 544, 36, ACC, r=6, op="14", sw=1.4)
d.t(460, 614, "4b E_A != E_B → tls_exporter_mismatch · --ban-mitm 시 차단", 12, ACC, KR, "middle", 600)

d.legend(684, [
    ("프로브 · 프레임", INFO),
    ("패스스루", OK),
    ("이중 종단", WARN),
    ("재암호화", BAD),
    ("MITM 차단", ACC),
])

out_svg = str(_HERE.parent / "02-01.mitm-self-probe.svg")
d.save(out_svg)
print(f"saved: {out_svg}")
