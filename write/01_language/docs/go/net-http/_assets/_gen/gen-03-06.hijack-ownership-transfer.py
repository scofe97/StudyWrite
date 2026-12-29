# 본문 요구: §1 HTTP 핸들러에서 원시 TCP 연결 소유권을 넘겨받는 순서 — Upgrade 요청 → ServeHTTP → ResponseController.Hijack() → StateHijacked·SetDeadline(0) → 101 Flush → 원시 TCP I/O → ServeHTTP 반환·conn.serve 종료(Close 미호출).
# 사실 출처: go1.25.1 src/net/http/server.go:186-207, 317-337, 1020-1087, 1866-1880, 1945-1953, 2110-2115, 2237-2258, responsecontroller.go:66-78
# 타입 스펙: type-sequence
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 696


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def _tw(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class SeqKR(Seq):
    def lanes(s, names, y0=96, lane_w=196):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 13, INK, _fam(nm), "middle", 600)
            s.t(x, y0 + 39, sub, 11, MUTED, _fam(sub), "middle")
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mx=None, both=False):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        if both:  # 시작 쪽에도 화살촉 (양방향 스트림)
            s.path(f"M {x1 + 24 * d} {y} L {x1 + 12 * d} {y}", c, 1.5, m=mk)
        cx = mx if mx is not None else (x1 + x2) / 2
        lw = _tw(label, 12) + 14
        s.box(cx - lw / 2, y - 24, lw, 18, fill=PAPER, stroke=PAPER, sw=0, r=3)
        s.t(cx, y - 10, label, 12, c, _fam(label), "middle", 600)
        if sub:
            sw = _tw(sub, 12) + 14
            s.box(cx - sw / 2, y + 6, sw, 18, fill=PAPER, stroke=PAPER, sw=0, r=3)
            s.t(cx, y + 19, sub, 12, MUTED, _fam(sub), "middle")

    def state(s, a, txt, y, c, focal=False):
        x = s.LX[a]
        w = _tw(txt, 12) + 24
        sw = 1.6 if focal else 1.1
        op = "1E" if focal else "16"
        s.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="5" fill="{PAPER}"/>')
        s.o.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="5" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )
        s.t(x, y + 4, txt, 12, c, _fam(txt), "middle", 600)


d = SeqKR(
    W,
    H,
    "GO NET/HTTP HIJACK OWNERSHIP TRANSFER",
    "Hijack() 호출과 TCP 연결 소유권 이관 흐름",
    "HTTP/1.1 Upgrade 요청에서 ResponseController.Hijack() 호출로 StateHijacked 전이, 101 Flush, 원시 TCP I/O 전환, conn.serve 종료까지 순서",
    "Hijack() 이 소켓 소유권을 핸들러로 넘기면 conn.serve 는 Close() 없이 루프를 종료합니다",
)

LX = d.lanes(
    [
        ("클라이언트", "TCP Client"),
        ("http.Server", "conn.serve"),
        ("핸들러", "ServeHTTP"),
    ],
    y0=96,
    lane_w=196,
)

# 레인 수직 라이프라인
d.rails(628)

# 시작 요청 트리거 표시 (클라이언트 레인 상단)
trig_txt = "시작: Upgrade 요청"
trig_w = _tw(trig_txt, 12) + 18
d.box(LX["클라이언트"] - trig_w / 2, 160, trig_w, 24, fill=f"{INFO}16", stroke=INFO, sw=1.0, r=5)
d.t(LX["클라이언트"], 176, trig_txt, 12, INFO, KR, "middle", 600)

gap_left = (LX["클라이언트"] + LX["http.Server"]) / 2
gap_right = (LX["http.Server"] + LX["핸들러"]) / 2

# 1. HTTP/1.1 Upgrade 요청 수신
d.msg("클라이언트", "http.Server", "1 Upgrade 요청", 220, INFO, "info", sub="HTTP/1.1")

# 2. 핸들러 디스패치 (타임아웃 설정된 상태)
d.msg("http.Server", "핸들러", "2 ServeHTTP", 276, INFO, "info", sub="타임아웃 설정")

# 3. ResponseController.Hijack() 호출 (focal 진입)
d.msg("핸들러", "http.Server", "3 rc.Hijack()", 336, ACC, "acc", sub="SetDeadline(0)")

# 서버 상태 전이: StateHijacked (focal 1곳)
d.state("http.Server", "StateHijacked", 384, ACC, focal=True)

# 4. net.Conn · *bufio.ReadWriter 반환 (dashed return)
d.msg("http.Server", "핸들러", "4 conn · rw 반환", 432, INFO, "info", dash="5 4", sub="activeConn 제외")

# 5. 핸들러가 101 응답 직접 쓰기 + Flush (좌측 빈 구간 라벨)
d.msg("핸들러", "클라이언트", "5 101 Flush", 488, OK, "ok", sub="rw.Flush()", mx=gap_left)

# 6. 원시 TCP 양방향 스트림 I/O (좌측 빈 구간 라벨)
d.msg("클라이언트", "핸들러", "6 원시 TCP I/O", 544, OK, "ok", sub="Close() 직접 책임", mx=gap_left, both=True)

# 7. ServeHTTP 반환과 conn.serve 종료 (분리된 y 행, Close 미호출)
d.msg("핸들러", "http.Server", "7 ServeHTTP 반환", 588, WARN, "warn", dash="5 4", sub="r.Context 취소", mx=gap_right)
d.state("http.Server", "conn.serve 종료", 624, WARN)

# 범례 (하단 여유 >= 20px, 우측 오버플로우 방지)
d.legend(
    648,
    [
        ("HTTP/1.1 처리", INFO),
        ("Hijack (focal)", ACC),
        ("101 · 원시 I/O", OK),
        ("루프 종료", WARN),
    ],
)

out_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "03-06.hijack-ownership-transfer.svg")
)
d.save(out_path)
