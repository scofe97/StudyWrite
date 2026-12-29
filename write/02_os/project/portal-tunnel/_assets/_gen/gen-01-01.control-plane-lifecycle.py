# 사실 출처: gosuda/portal-tunnel 129b6de5 · sdk/api_client.go:146-274 · sdk/reverse_transport.go:34-99 · portal/api_server.go:324-592 · portal/transport/reverse_framing.go:14-68
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def _fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def _sz(txt):
    return 12 if any("가" <= ch <= "힣" for ch in str(txt)) else 11


def _w(txt, sz):
    return sum(sz * (1.0 if "가" <= ch <= "힣" else 0.62) for ch in str(txt)) + 12


class SeqKR(Seq):
    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, lx=None):
        x1, x2 = s.LX[a], s.LX[b]
        dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * dd} {y} L {x2 - 10 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        sz = _sz(label)
        bw = _w(label, sz)
        s.o.append(f'<rect x="{mx - bw / 2}" y="{y - sz - 10}" width="{bw}" height="{sz + 6}" fill="{PAPER}"/>')
        s.t(mx, y - 8, label, sz, c, _fam(label), "middle", 600)


W, H = 920, 720
d = SeqKR(
    W, H,
    "PORTAL-TUNNEL · CONTROL PLANE & REVERSE CONNECT",
    "제어 평면 등록·역방향 전환·임대 수명주기",
    "portal SDK 가 SIWE 2단계 등록으로 토큰을 발급받고, 런타임에 따라 raw 하이잭 또는 WebSocket/yamux 로 역방향 연결을 연 뒤 SNI 활성화·갱신·해제로 이어집니다.",
    "시작: portal expose 실행 · 1~9 단계 순차 교환 (점선 화살표는 응답)"
)

# 4개 참여자 레인 (4px 격자)
ACTORS = [
    ("sdk", "portal SDK", "로컬 에이전트", 116),
    ("api", "relay API", "/sdk/*", 356),
    ("sni", "relay SNI", ":18443", 596),
    ("cli", "외부 요청", "demo.localhost", 804),
]
d.LX = {}
for key, name, sub, cx in ACTORS:
    d.LX[key] = cx
    d.box(cx - 84, 96, 168, 48, PAPER2, RULE, 1.0)
    d.t(cx, 118, name, 12, INK, _fam(name), "middle", 600)
    d.t(cx, 136, sub, _sz(sub), MUTED, _fam(sub), "middle")

d.lane_top = 144
d.rails(648)

# 1~4. SIWE 2단계 등록
d.msg("sdk", "api", "1 register/challenge", 180, INFO, "info")
d.msg("api", "sdk", "2 SIWE 12줄", 216, INFO, "info", dash="4 3")
d.msg("sdk", "api", "3 register (서명)", 252, OK, "ok")
d.msg("api", "sdk", "4 token · cap", 288, OK, "ok", dash="4 3")

# 5. ALT 결합 프래그먼트: 네이티브 raw 하이잭 vs 브라우저 WASM WS/yamux
FX, FY, FW, FH = 88, 312, 296, 160
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="rgba(245,245,245,0.03)" stroke="{RULE}" stroke-width="1.0"/>'
)
d.o.append(f'<rect x="{FX}" y="{FY}" width="40" height="16" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="0.9"/>')
d.t(FX + 20, FY + 11, "ALT", 9, MUTED, MONO, "middle", 600)
d.t(FX + 48, FY + 12, "[native]", 11, MUTED, MONO, "start")

d.msg("sdk", "api", "5a connect (raw)", 356, INFO, "info")
d.msg("api", "sdk", "101 Hijack", 392, INFO, "info", dash="4 3")

d.line(FX + 8, 408, FX + FW - 8, 408, RULE, 0.9, dash="4 3")
d.t(FX + 48, 426, "[GOOS=js]", 11, WARN, MONO, "start")
d.msg("sdk", "api", "5b WS · yamux", 456, WARN, "warn")

# 6~7. 외부 SNI 요청 & 0x02 + 16B 활성화 (Focal ACC 1곳)
d.msg("cli", "sni", "6 ClientHello", 508, INFO, "info")
d.msg("sni", "sdk", "7 0x02 + 16B", 548, ACC, "acc", lx=476)

# 8~9. 갱신과 정상 종료 해제
d.msg("sdk", "api", "8 renew (-30s)", 592, OK, "ok")
d.msg("sdk", "api", "9 unregister", 632, BAD, "bad")

# 범례 (하단 여유 20px 확보)
d.legend(H - 44, [
    ("챌린지·연결", INFO),
    ("등록·갱신", OK),
    ("TLS 활성화", ACC),
    ("WASM 분기", WARN),
    ("임대 해제", BAD),
])

out_path = Path(__file__).resolve().parent.parent / "01-01.control-plane-lifecycle.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
