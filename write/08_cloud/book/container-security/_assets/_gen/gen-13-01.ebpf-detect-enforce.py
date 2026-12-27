# 타입 스펙: type-sequence — 컨테이너의 execve("/bin/ls") 호출 뒤 ALT 프레임으로 두 경로를 대비한다. 위 영역은 관측 전용 프로브(tracepoint·kprobe) 비동기 관측(커널 버퍼 전달·경보 발생 사이 execve 실행 완료), 아래 영역은 BPF LSM 동기 차단(커널 복사 후 bprm_check_security 훅에서 -EPERM 반환으로 실행 전 실패). focal 은 eBPF 프로그램 레인.
# 사실 출처: 노트 §2(nginx 컨테이너 docker exec -it nginx ls·Tracee execve 출력·관측 전용 tracepoint/kprobe 커널 버퍼 비동기 경보[Falco BPF 링 버퍼·Tracee perf 버퍼]·BPF LSM Linux 5.7+·bprm_check_security·return -EPERM;·execve 실행 전 차단).
# Layout conventions: W=920 H=728, 레인 4개 stride 224(x=124·348·572·796), 레인 w=184 h=56, ALT 프레임(x=24 w=872 y=240 h=412), 모든 인접 화살표 길이 204px(균일). 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, ACC, OK, WARN, BAD, INFO, KR, MONO, RULE, PAPER, PAPER2

W, H = 920, 728


class D12(D):
    """공용 dd.py 수정 없이 lead·legend 12px 및 비동기 open 화살촉 마커를 추가한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        # 비동기 fire-and-forget 화살표용 열린 화살촉 추가
        idx = s.o.index("</defs>")
        s.o.insert(
            idx,
            f'<marker id="open-warn" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
            f'<polyline points="1,1 7,4 1,7" fill="none" stroke="{WARN}" stroke-width="1.3"/></marker>',
        )
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(40 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "SEQUENCE · 13-01 §2",
    "관측 전용 프로브 경보와 BPF LSM 동기 차단의 커널 시퀀스",
    "컨테이너가 execve('/bin/ls')를 호출하면 커널 훅 방식에 따라 두 경로로 갈린다. "
    "관측 전용 프로브(tracepoint·kprobe)는 이벤트를 커널 버퍼(Falco BPF 링 버퍼·Tracee perf 버퍼)로 사용자 공간 에이전트에 넘겨 경보를 올리는 동안 execve가 흐름 변경 없이 실행 완료된다. "
    "동기 차단(BPF LSM)은 커널 복사 후 bprm_check_security 훅에서 return -EPERM으로 실행 자체를 거부한다.",
    lead="시작: docker exec -it nginx ls — 관측 전용 프로브는 실행 후 경보, BPF LSM은 실행 전 거부입니다.",
)

LX = {"c": 124, "k": 348, "e": 572, "u": 796}
LW, LY, LH = 184, 100, 56
LANES = [
    ("c", "컨테이너", "nginx", False),
    ("k", "커널", "execve · LSM 훅", False),
    ("e", "eBPF 프로그램", "tracepoint · BPF LSM", True),
    ("u", "사용자 공간 에이전트", "Falco · Tracee", False),
]
YEND = 660

# 생명선을 먼저 그려 메시지가 위로 오게 한다
for key, _, _, _ in LANES:
    d.line(LX[key], LY + LH + 6, LX[key], YEND, RULE, 1.0, "3 6")

# ALT 복합 프레임 (4개 레인 전체 포괄)
FX, FY, FW, FH = 24, 240, 872, 412
DIV = 436
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="#F5F5F30A" stroke="{RULE}" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="48" height="20" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>')
d.t(FX + 24, FY + 14, "ALT", 11, MUTED, MONO, "middle")
d.o.append(f'<rect x="{FX + 8}" y="{FY + 26}" width="256" height="20" rx="2" fill="{PAPER}" stroke="none"/>')
d.t(FX + 12, FY + 40, "[관측 전용 프로브: tracepoint · kprobe]", 12, WARN, KR, "start", 600)
d.line(FX + 8, DIV, FX + FW - 8, DIV, RULE, 1.0, "4 3")
d.o.append(f'<rect x="{FX + 8}" y="{DIV + 10}" width="204" height="20" rx="2" fill="{PAPER}" stroke="none"/>')
d.t(FX + 12, DIV + 24, "[동기 차단: BPF LSM (Linux 5.7+)]", 12, OK, KR, "start", 600)

# 레인 머리
for key, name, sub, focal in LANES:
    x = LX[key] - LW // 2
    fit(name, 14, LW - 16)
    fit(sub, 12, LW - 16)
    if focal:
        d.tone(x, LY, LW, LH, ACC, 6, "1F", 1.4)
    else:
        d.box(x, LY, LW, LH, PAPER2, RULE, 1.0)
    d.t(LX[key], LY + 24, name, 14, ACC if focal else INK, kr(name), "middle", 600)
    d.t(LX[key], LY + 44, sub, 12, MUTED, kr(sub), "middle")


def msg(a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sub_c=MUTED):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 10 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) // 2
    fit(label, 12, abs(x2 - x1) - 24)
    d.t(mx, y - 10, label, 12, c, kr(label), "middle", 600)
    if sub:
        fit(sub, 12, abs(x2 - x1) - 24)
        d.t(mx, y + 20, sub, 12, sub_c, kr(sub), "middle")


# 공통 시작 단계 (1)
msg("c", "k", '1 execve("/bin/ls")', 200, INFO, "info", sub="컨테이너 프로세스 호출")

# ALT 상단: 비동기 관측 (2a → 3a → 4a)
msg("k", "e", "2a sys_enter_execve", 308, WARN, "warn", sub="관측 이벤트 복사")
msg("e", "u", "3a 커널 버퍼 비동기 전달", 356, WARN, "open-warn", dash="5 3", sub="링·perf 버퍼 · 경보 발생")
msg("k", "c", "4a execve 성공 반환", 404, BAD, "bad", dash="6 4", sub="흐름 미변경 · 실행 완료")

# ALT 하단: BPF LSM 동기 차단 (2b → 3b → 4b, 동일 레인 쌍 2b/3b 사이 64px 여유 확보)
msg("k", "e", "2b bprm_check_security", 496, OK, "ok", sub="커널 복사 후 LSM 훅")
msg("e", "k", "3b return -EPERM;", 560, OK, "ok", dash="6 4", sub="정책 불일치 즉시 거부")
msg("k", "c", "4b execve 실패 (-EPERM)", 616, OK, "ok", dash="6 4", sub="실행 전 차단 완료")

d.legend(672, [
    ("호출 시작", INFO),
    ("eBPF 프로그램 (핵심)", ACC),
    ("비동기 경보", WARN),
    ("미차단 실행 완료", BAD),
    ("BPF LSM 차단", OK),
])
d.save(str(ASSETS / "13-01.ebpf-detect-enforce.svg"))
print("ok 13-01 ebpf-detect-enforce")
