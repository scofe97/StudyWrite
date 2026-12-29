# 타입 스펙: type-sequence
# 사실 출처: docs/src/routes/keyless-tls/+page.md, portal/server.go:1026-1050,
#   portal/keyless/client.go:58-153, portal/keyless/bindings.go:32-96,
#   portal/keyless/signer.go:33-102, portal/transport/reverse_framing.go:16,64.
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import Seq, ACC, MUTED, INK, OK, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

def _kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

def _w(t, size):
    return sum(size * (1.0 if "가" <= c <= "힣" else 0.62) for c in str(t)) + 16

class SeqKeyless(Seq):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead)
        s.o.insert(
            2,
            f'<marker id="ok_left" viewBox="0 0 8 8" refX="1" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M8 0 L0 4 L8 8 z" fill="{OK}"/></marker>',
        )

    def act(s, a, y1, y2):
        x = s.LX[a]
        s.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" fill="rgba(245,245,243,0.06)" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, mask=False):
        x1, x2 = s.LX[a], s.LX[b]
        dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * dd} {y} L {x2 - 10 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        if mask:
            mw = _w(label, 12)
            s.o.append(f'<rect x="{mx - mw / 2}" y="{y - 24}" width="{mw}" height="18" fill="{PAPER}"/>')
        s.t(mx, y - 10, label, 12, c, _kr(label), "middle", 600)

    def bi_msg(s, a, b, label, y, c=OK):
        x1, x2 = s.LX[a], s.LX[b]
        s.o.append(
            f'<path d="M {x1 + 10} {y} L {x2 - 10} {y}" fill="none" stroke="{c}" stroke-width="1.5" marker-start="url(#ok_left)" marker-end="url(#ok)"/>'
        )
        mx = (x1 + x2) / 2
        mw = _w(label, 12)
        s.o.append(f'<rect x="{mx - mw / 2}" y="{y - 24}" width="{mw}" height="18" fill="{PAPER}"/>')
        s.t(mx, y - 10, label, 12, c, _kr(label), "middle", 600)

    def selfmsg(s, a, label, y, c=MUTED, mk="ar"):
        x = s.LX[a]
        s.path(f"M {x + 8} {y - 8} L {x + 40} {y - 8} L {x + 40} {y + 8} L {x + 10} {y + 8}", c, 1.4, m=mk)
        s.t(x + 48, y + 4, label, 12, c, _kr(label), "start", 600)

W, H = 920, 644
d = SeqKeyless(
    W, H,
    "PORTAL-TUNNEL · KEYLESS TLS SEQUENCE",
    "keyless.Client 원격 서명과 1회성 바인딩 흐름",
    "브라우저 ClientHello로 16바이트 바인딩을 발급하고, 터널의 keyless.Client가 로컬 ECDHE와 /v1/sign 원격 서명으로 TLS 1.3을 종단합니다.",
    lead="인증서 개인키는 릴레이 서명기에 남기고 세션 키는 터널 t13server 내부에서만 유도합니다",
)

ACTORS = [
    ("browser", "브라우저", "TLS 1.3"),
    ("sni", "릴레이 SNI", "portal/server.go"),
    ("signer", "릴레이 서명기", "/v1/sign"),
    ("tunnel", "터널 에이전트", "keyless.Client"),
]
d.LX = {"browser": 112, "sni": 344, "signer": 576, "tunnel": 808}

for k, nm, sub in ACTORS:
    x = d.LX[k]
    d.box(x - 88, 96, 176, 48, PAPER2, RULE, 1.0)
    d.t(x, 116, nm, 12, INK, _kr(nm), "middle", 600)
    d.t(x, 134, sub, 11, MUTED, MONO)

d.lane_top = 144
d.rails(568)

# 활성화 막대
d.act("sni", 184, 300)
d.act("tunnel", 296, 512)
d.act("signer", 352, 460)

# 1. 시작: ClientHello
d.msg("browser", "sni", "1 시작: ClientHello (SNI)", 188, INFO, "info")

# 2. 바인딩 발급
d.selfmsg("sni", "2 Issue 16B 바인딩", 244, OK, "ok")

# 3. 리버스 소켓 활성화 + 원본 전달
d.msg("sni", "tunnel", "3 0x02 + 바인딩 + ClientHello", 300, OK, "ok", mask=True)

# 4. Focal: 로컬 ECDHE 후 /v1/sign 호출
d.msg("tunnel", "signer", "4 POST /v1/sign (원문·바인딩)", 356, ACC, "acc")

# 5. ValidateAndConsume
d.selfmsg("signer", "5 ValidateAndConsume", 408, WARN, "warn")

# 6. 서명 반환
d.msg("signer", "tunnel", "6 CertificateVerify 서명", 460, OK, "ok", dash="5 4")

# 7. 핸드셰이크 완료 응답
d.msg("tunnel", "browser", "7 ServerHello..Finished (ECDHE)", 512, INFO, "info", dash="5 4", mask=True)

# 8. 종단 간 암호문
d.bi_msg("browser", "tunnel", "8 종단 간 암호문 (바이너리 패스스루)", 556, OK)

d.legend(592, [
    ("TLS 핸드셰이크", INFO),
    ("바인딩 · 패스스루", OK),
    ("원격 서명 호출", ACC),
    ("1회성 검증", WARN),
])

out_svg = str(_HERE.parent / "02-01.keyless-sequence.svg")
d.save(out_svg)
print(f"saved: {out_svg}")
