# 타입 스펙: type-flowchart — 04-01 §3 PID namespace 격리 3단계. 1차 시도(--pid 단독 → sh 밖 잔존·첫 whoami PID 1 종료 -ENOMEM → Cannot fork), 2차 시도(+ --fork → 호스트 /proc 공유 → ps 전체 노출), 3차 시도(+ --fork --mount-proc 또는 새 루트 /proc → 자기 PID 만 출력)의 실제 값 인과 흐름. 단선 흐름이므로 분기 마름모 대신 점선 상태 상자를 사용하며 focal 은 2차 시도의 호스트 /proc 공유 상태 상자.
# 사실 출처: 노트 §3(unshare --pid sh, dash 입력 줄 번호 2:/3:, pid_ns_for_children, 첫 whoami PID 1 종료 -ENOMEM, sh 는 sudo 자식, --fork, ps 호스트 전체 노출, /proc/<pid>, --fork --mount-proc 실측, §5 루트·proc 마운트 결합)
# Layout conventions: 3행 트랙 × 4열 정렬(폭 200·188·196·184, 간격 32, 화살표 길이 26 동일). 시작·보강 타원(rx=20), 커널 상태 상자(rx=10 점선), 관측 상자(rx=6). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 628
TX, TW = 16, 888
CX = [28, 260, 480, 708]
CW = [200, 188, 196, 184]
NH = 88


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "FLOWCHART · 04-01 §3",
    "PID namespace 는 두 실패 원인을 메워야 ps 까지 격리됩니다",
    "PID namespace 격리 3단계 흐름도. "
    "1차 시도(1a~1c)는 sudo unshare --pid sh 에서 pid_ns_for_children 만 바뀌어 부모 sh 가 밖에 남고 첫 자식 whoami 가 PID 1 로 종료해 커널이 이후 생성을 -ENOMEM 으로 거부하며 dash 줄 번호 2: 와 Cannot fork 가 출력된다. "
    "2차 시도(2a~2c)는 --fork 를 더해 sh 를 PID 1 로 유지해 Cannot fork 는 풀지만, ps 가 여전히 호스트 /proc 을 읽어 호스트 전체 프로세스가 노출된다. "
    "3차 시도(3a~3c)는 --fork --mount-proc 또는 새 루트와 mount -t proc proc /proc 을 더해 ps 가 자기 PID namespace 의 프로세스만 출력한다.",
    lead="시작: sudo unshare --pid. 1차 PID 1 종료(-ENOMEM)와 2차 호스트 /proc 공유를 차례로 해결합니다.",
)

# 상단 4단계 열 헤더
STAGES = ["1. 실행 명령", "2. 커널 상태", "3. 관측 결과", "4. 원인 · 보강"]
for j, label in enumerate(STAGES):
    fit(label, 13, CW[j] - 12)
    d.box(CX[j], 96, CW[j], 36, PAPER2)
    d.t(CX[j] + CW[j] / 2, 119, label, 13, INK, kr(label), "middle", 600)


def oval_node(col_idx, y, title, subs, c=None):
    x, w = CX[col_idx], CW[col_idx]
    fit(title, 14, w - 20)
    for s in subs:
        fit(s, 13, w - 16)
    if c:
        d.tone(x, y, w, NH, c, 20, "14", 1.2)
        tcol = c
    else:
        d.box(x, y, w, NH, r=20)
        tcol = INK
    d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    for m, s in enumerate(subs):
        d.t(x + w / 2, y + 50 + m * 20, s, 13, MUTED, kr(s), "middle")


def state_node(col_idx, y, title, subs, c, focal=False):
    x, w = CX[col_idx], CW[col_idx]
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
    fill = f"{ACC}1F" if focal else f"{c}14"
    stroke = ACC if focal else c
    sw = "1.6" if focal else "1.2"
    dash = "" if focal else ' stroke-dasharray="5 3"'
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{NH}" rx="10" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>'
    )
    d.t(x + w / 2, y + 28, title, 14, stroke, kr(title), "middle", 600)
    for m, s in enumerate(subs):
        d.t(x + w / 2, y + 50 + m * 20, s, 13, MUTED, kr(s), "middle")


def action_node(col_idx, y, title, subs, c):
    x, w = CX[col_idx], CW[col_idx]
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
    d.tone(x, y, w, NH, c, 6, "14", 1.2)
    d.t(x + w / 2, y + 28, title, 14, c, kr(title), "middle", 600)
    for m, s in enumerate(subs):
        d.t(x + w / 2, y + 50 + m * 20, s, 13, MUTED, kr(s), "middle")


def track_arrows(y, specs):
    cy = y + NH / 2
    for j, (code, col, mk) in enumerate(specs):
        x1 = CX[j] + CW[j] + 2
        x2 = CX[j + 1] - 4
        d.arrow([(x1, cy), (x2, cy)], col, mk, 1.4)
        d.t((x1 + x2) / 2, cy - 12, code, 12, col, MONO, "middle", 600)


# ── 트랙 1: 1차 시도 (--pid 단독) ──────────────────────────────────────────
T1_Y, T1_H = 144, 132
N1_Y = 176
d.box(TX, T1_Y, TW, T1_H, "#ffffff04", RULE, 1.0, 8)
d.t(28, T1_Y + 22, "1차 · --pid 단독 — sh 밖 · PID 1 종료 거부", 13, BAD, KR, "start", 600)
track_arrows(N1_Y, [("1a", BAD, "bad"), ("1b", BAD, "bad"), ("1c", BAD, "bad")])
oval_node(0, N1_Y, "unshare --pid sh", ["부모 sh(밖) · sudo 자식", "첫 자식 whoami = 1번"])
state_node(1, N1_Y, "PID 1 종료", ["pid_ns_for_children", "할당 종료 (-ENOMEM)"], BAD)
action_node(2, N1_Y, "Cannot fork", ["첫 whoami 종료 후 거부", "2: 는 dash 줄 번호"], BAD)
oval_node(3, N1_Y, "보강: + --fork", ["sh = unshare 자식", "sh 가 PID 1 유지"])

# ── 트랙 2: 2차 시도 (+ --fork) ────────────────────────────────────────────
T2_Y, T2_H = 288, 132
N2_Y = 320
d.box(TX, T2_Y, TW, T2_H, "#ffffff04", RULE, 1.0, 8)
d.t(28, T2_Y + 22, "2차 · + --fork — 명령 성공 · /proc 잔존", 13, WARN, KR, "start", 600)
track_arrows(N2_Y, [("2a", ACC, "acc"), ("2b", WARN, "warn"), ("2c", WARN, "warn")])
oval_node(0, N2_Y, "--pid --fork sh", ["sh = PID 1 유지", "ps 실행"])
state_node(1, N2_Y, "호스트 /proc", ["공유 상태", "호스트 PID 노출"], ACC, focal=True)
action_node(2, N2_Y, "ps 전체 노출", ["Cannot fork 해소", "호스트 PID 전부 출력"], WARN)
oval_node(3, N2_Y, "보강: /proc 격리", ["ps → /proc/<pid>", "새 루트·마운트 필요"])

# ── 트랙 3: 3차 시도 (+ /proc 격리) ────────────────────────────────────────
T3_Y, T3_H = 432, 132
N3_Y = 464
d.box(TX, T3_Y, TW, T3_H, "#ffffff04", RULE, 1.0, 8)
d.t(28, T3_Y + 22, "3차 · + /proc 격리 — 자기 PID 만 출력", 13, OK, KR, "start", 600)
track_arrows(N3_Y, [("3a", OK, "ok"), ("3b", OK, "ok"), ("3c", OK, "ok")])
oval_node(0, N3_Y, "--fork --mount-proc", ["또는 새 루트 + /proc", "ps 실행"])
state_node(1, N3_Y, "새 /proc", ["PID NS 일치", "자기 방만 비춤"], OK)
action_node(2, N3_Y, "자기 PID 만 출력", ["PID 1(sh) · ps 만 표시", "호스트 프로세스 차단"], OK)
oval_node(3, N3_Y, "격리 완성", ["PID NS + 루트 + /proc", "§5 세 장치 결합"], OK)

d.legend(584, [("실패 (-ENOMEM)", BAD), ("ps 누수", WARN), ("핵심 (/proc)", ACC), ("격리 완성", OK)])
d.save(str(ASSETS / "04-01.pid-namespace-steps.svg"))
print("ok 04-01 pid-namespace-steps")
