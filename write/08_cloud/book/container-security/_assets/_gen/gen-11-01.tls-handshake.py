# 타입 스펙: type-sequence — TLS 1.3 핸드셰이크(1~2, 4~5, 7~8)와 서버 요구 시 mTLS 구간(OPT 3, 6)의 시간순 시퀀스. RFC 8446 §2·§4.3.2에 따라 ServerHello 직후 양쪽이 핸드셰이크 키를 각자 도출해 이후 메시지({…})를 암호화하며, {CertificateRequest}는 서버 {Certificate} 앞에 배치한다.
# 사실 출처: RFC 8446 §1.2·§2·§4.3.2, 노트 §4(TLS 1.3 ClientHello·ServerHello·ECDHE 키 도출·{CertificateRequest} 선행·서버 3단계 검증·클라이언트 인증서·{Finished}), §7(server.ssl.client-auth: need)
# Layout conventions: W=920 H=916, lane_w=220(cx=180·740, span 560), 시작 표지 y=100, 단계 1~2 y=196·252, 양쪽 키 도출 상태 y=304, OPT1 y=336~428(단계 3 y=392), 단계 4~5 y=468·528, OPT2 y=568~716(단계 6 y=628, 상태 y=688), 단계 7~8 y=756·816, 범례 y=864. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


class Seq12(Seq):
    """공용 dd.py 수정 없이 lead·legend·라벨을 12~14px로 높이고 양방향 단일 경로 마커를 추가한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        rev_marker = (
            f'<marker id="info-rev" viewBox="0 0 8 8" refX="1" refY="4" '
            f'markerWidth="6.5" markerHeight="6.5" orient="auto">'
            f'<path d="M8 0 L0 4 L8 8 z" fill="{INFO}"/></marker>'
        )
        idx = s.o.index("</defs>")
        s.o.insert(idx, rev_marker)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=112, lane_w=220, margin=70):
        s.LX = {}
        n = len(names)
        span = (s.w - 2 * margin) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = margin + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, both_start=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#{both_start})"' if both_start else ""
        s.o.append(
            f'<path d="M {x1 + 12 * dr} {y} L {x2 - 12 * dr} {y}" fill="none" '
            f'stroke="{c}" stroke-width="1.5"{ms} marker-end="url(#{mk})"{ds}/>'
        )
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, kr(sub))

    def selfmsg(s, a, label, y, c=MUTED, mk="ar", sub=None):
        x = s.LX[a]
        s.path(f"M {x + 10} {y - 10} L {x + 58} {y - 10} L {x + 58} {y + 10} L {x + 13} {y + 10}", c, 1.4, m=mk)
        s.t(x + 72, y - 4, label, 13, c, kr(label), "start", 600)
        if sub:
            s.t(x + 72, y + 16, sub, 12, MUTED, kr(sub), "start")

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(12 if "가" <= ch <= "힣" else 7.4 for ch in txt) + 24
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>')
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 12, c, kr(txt), "middle", 600)

    def opt_frame(s, y0, y1, guard, accent=False):
        x0, fw = 32, s.w - 64
        fill = f"{ACC}0D" if accent else "rgba(245,245,245,0.04)"
        stroke = ACC if accent else "rgba(245,245,245,0.22)"
        sw = 1.4 if accent else 1.0
        tc = ACC if accent else MUTED
        s.box(x0, y0, fw, y1 - y0, fill, stroke, sw, 4)
        s.box(x0, y0, 48, 22, PAPER, stroke, 1.1, 2)
        s.t(x0 + 24, y0 + 16, "OPT", 12, tc, MONO, "middle", 600)
        s.t(200, y0 + 16, guard, 12, ACC, kr(guard), "start", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(42 + w_lab)


W, H = 920, 916
d = Seq12(
    W, H, "SEQUENCE · 11-01 §4",
    "ServerHello 직후 암호화하고 mTLS CertificateRequest가 서버 인증서 앞에 옵니다",
    "클라이언트가 TLS 1.3 ClientHello와 ECDHE 키 공유를 보내면 서버가 ServerHello와 키 공유로 응답하고 양쪽이 각자 핸드셰이크 키를 도출한다. "
    "이후 모든 핸드셰이크 메시지({…})는 암호화된다. 서버가 mTLS를 요구하면 첫 OPT 구간에서 EncryptedExtensions 뒤이자 서버 Certificate 앞에 "
    "{CertificateRequest}를 보낸다. 이어 서버가 {Certificate}, {CertificateVerify}, {Finished}를 보내고 클라이언트가 CA 서명·SAN·소유 증명을 3단계 검증한다. "
    "mTLS에서는 두 번째 OPT 구간에서 클라이언트가 {Certificate}와 {CertificateVerify}를 보내 서버 신뢰 CA로 검증받는다. "
    "마지막으로 클라이언트가 {Finished}를 보낸 뒤 합의한 대칭 세션키로 암호화 애플리케이션 데이터를 주고받는다.",
    lead="ServerHello 뒤 {…} 메시지는 이미 암호화되며, mTLS에서는 서버 인증서 앞에 CertificateRequest가 추가됩니다.",
)

d.t(32, 100, "시작: 클라이언트가 TLS 1.3 연결 요청 전송", 12, MUTED, KR, "start")
d.lanes([("클라이언트", "신뢰 CA 목록 보유"), ("서버", "개인키 · 서버 인증서")], y0=112, lane_w=220, margin=70)
d.rails(852)

# 1~2: 키 교환 + 양쪽 자체 핸드셰이크 키 도출
d.msg("클라이언트", "서버", "1 ClientHello + 키 공유", 196, MUTED, mk="ar", sub="TLS 1.3 · ECDHE 공개 값")
d.msg("서버", "클라이언트", "2 ServerHello + 키 공유", 252, MUTED, mk="ar", dash="5 4", sub="ECDHE 응답 · 이후 {…} 암호화")
d.state("클라이언트", "핸드셰이크 키 도출", 304, INFO)
d.state("서버", "핸드셰이크 키 도출", 304, INFO)

# 3: OPT 1 (mTLS 서버 요구 — 서버 Certificate 앞)
d.opt_frame(336, 428, "[mTLS · client-auth: need]", accent=True)
d.msg("서버", "클라이언트", "3 {CertificateRequest}", 392, ACC, mk="acc", dash="5 4", sub="EncryptedExtensions 뒤 · 서버 인증서 앞")

# 4~5: 서버 인증서·서명·완료 + 클라이언트 3단계 검증
d.msg("서버", "클라이언트", "4 {Certificate · CertificateVerify · Finished}", 468, MUTED, mk="ar", dash="5 4", sub="서버 SAN 인증서 · 서명 · 완료 검증")
d.selfmsg("클라이언트", "5 서버 인증서 3단계 검증", 528, OK, mk="ok", sub="CA 서명 · SAN · CertificateVerify")

# 6: OPT 2 (mTLS 클라이언트 응답 + 서버 검증)
d.opt_frame(568, 716, "[mTLS · client certificate]", accent=False)
d.msg("클라이언트", "서버", "6 {클라이언트 Certificate · Verify}", 628, ACC, mk="acc", sub="클라이언트 인증서 · 개인키 서명")
d.state("서버", "서버 신뢰 CA·서명 검증", 688, OK)

# 7~8: 클라이언트 Finished + 암호화 애플리케이션 데이터
d.msg("클라이언트", "서버", "7 {Finished}", 756, MUTED, mk="ar", sub="핸드셰이크 완료 · 앱 세션키 전환")
d.msg("클라이언트", "서버", "8 암호화 애플리케이션 데이터", 816, INFO, mk="info", sub="대칭 세션키로 양방향 통신", both_start="info-rev")

d.legend(864, [
    ("기본 핸드셰이크", MUTED),
    ("CA · 서명 검증", OK),
    ("ECDHE 대칭키", INFO),
    ("mTLS 추가 (초점)", ACC),
])
d.save(str(ASSETS / "11-01.tls-handshake.svg"))
print("ok 11-01 tls-handshake")
