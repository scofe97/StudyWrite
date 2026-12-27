# 타입 스펙: type-nested — 호스트 기본 PID namespace(pid:[4026531836], 고정 상수) 안에 컨테이너 PID namespace 가 중첩되고, 같은 sleep 1000 프로세스가 안에서는 PID 10, 호스트에서는 PID 23400 으로 보이는 이중 PID, 별도 분리된 PID 1(bash) 종료 시 SIGKILL 정리, 단방향 시야(1 호스트→컨테이너 가시·kill 가능 vs 2 컨테이너→호스트 kill -0 차단), 3 커널 공유 한계(3제약명 명시)를 대조한다. focal 은 호스트에서 본 PID 23400 가시성.
# 사실 출처: 노트 §4(sleep 1000 안 PID 10 · 호스트 예시 PID 23400, struct pid, PID 1 종료 시 zap_pid_ns_processes SIGKILL, kill -0 2153 존재·권한 확인 → No such process, pid:[4026531836] 고정 상수, 3제약 namespace·루트 디렉토리·cgroup, 호스트 침해=모든 컨테이너 노출)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 628


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "NESTED · 04-02 §4",
    "같은 프로세스가 이중 PID 로 보이며 시야는 호스트→컨테이너 단방향입니다",
    "호스트 기본 PID namespace(pid:[4026531836], 고정 상수) 안에 컨테이너 PID namespace 가 중첩되어 있다. "
    "같은 sleep 1000 프로세스가 컨테이너 안 ps 에서는 PID 10, 호스트 ps -C sleep 에서는 예시 PID 23400 으로 보인다. "
    "별도 생명주기 규칙으로 PID 1(bash)이 종료되면 zap_pid_ns_processes 가 namespace 전체에 SIGKILL 을 보낸다. "
    "1 호스트→컨테이너 방향은 가시적이며 kill 도 가능하지만, 2 컨테이너→호스트 방향은 containerd(예시 PID 2153)에 kill -0(신호 미전송·존재·권한만 확인) 실행 시 No such process 로 차단된다. "
    "3 호스트 커널 공유와 3제약(namespace 시야·루트 디렉토리·cgroup 자원) 한계로 호스트가 침해되면 모든 컨테이너가 노출된다.",
    lead="프로세스는 하나이고 struct pid 가 namespace 마다 번호를 따로 매깁니다. 호스트가 침해되면 위 컨테이너가 모두 노출됩니다.",
)


def ring(x, y, w, h, label, c, fill):
    d.box(x, y, w, h, fill, c, 1.2, 8)
    fit(label, 14, w - 32)
    d.t(x + 16, y + 28, label, 14, c, KR, "start", 600)


# ── 중첩 링: 호스트(바깥) > 컨테이너(안쪽 좌측) ───────────────────────────
ring(24, 96, 872, 464, "호스트 · 기본 PID namespace (pid:[4026531836], 고정 상수)", INK, "#ffffff05")
d.t(880, 124, "kubelet · containerd(예시 PID 2153) 공유", 12, MUTED, KR, "end")

ring(44, 144, 336, 376, "컨테이너 · 자기 PID namespace", INFO, "#6A95D810")

# ── 단방향 시야 화살표 2개 (중앙 통로 x=380..540, 동일 길이 150px → short 0건) ──
# 1 호스트 → 컨테이너 (가시 · kill 가능, focal ACC)
Y_TOP = 232
d.arrow([(536, Y_TOP), (386, Y_TOP)], ACC, "acc", 1.8)
fit("1 가시 · kill 가능", 13, 144)
d.t(460, Y_TOP - 12, "1 가시 · kill 가능", 13, ACC, KR, "middle", 600)
fit("같은 프로세스", 13, 144)
d.t(460, Y_TOP + 22, "같은 프로세스", 13, MUTED, KR, "middle")

# 2 컨테이너 → 호스트 (차단, BAD 점선)
Y_BOT = 428
d.arrow([(386, Y_BOT), (536, Y_BOT)], BAD, "bad", 1.6, "5 4")
fit("2 시야 차단", 13, 144)
d.t(460, Y_BOT - 12, "2 시야 차단", 13, BAD, KR, "middle", 600)
fit("No such process", 12, 144)
d.t(460, Y_BOT + 22, "No such process", 12, BAD, MONO, "middle")

# ── 컨테이너 내부 박스 3개 (x=60, w=304) ──────────────────────────────────
# 위: sleep 1000 (안 PID 10 — PID 1 종료와 완전 분리)
d.box(60, 184, 304, 88, PAPER2)
d.t(212, 210, "sleep 1000 · 안 PID 10", 14, INK, KR, "middle", 600)
d.t(212, 234, "컨테이너 안 ps 조회 결과", 13, INFO, KR, "middle")
d.t(212, 258, "호스트 PID 23400과 동일 프로세스", 12, MUTED, KR, "middle")

# 중: PID 1 생명주기 별도 카드 (WARN)
d.tone(60, 284, 304, 64, WARN, 6, "14", 1.1)
d.t(212, 308, "별도 규칙: PID 1 (bash) 종료 시", 13, WARN, KR, "middle", 600)
fit("zap_pid_ns_processes → 전체 SIGKILL", 12, 288)
d.t(212, 334, "zap_pid_ns_processes → 전체 SIGKILL", 12, INK, KR, "middle")

# 아래: 컨테이너 → 호스트 차단 실험
d.tone(60, 360, 304, 140, BAD, 6, "14", 1.1)
d.t(212, 388, "컨테이너 → 호스트 신호", 14, BAD, KR, "middle", 600)
d.t(212, 416, "kill -0 2153", 13, INK, MONO, "middle", 600)
d.t(212, 444, "신호 미전송 · 존재·권한만 확인", 12, MUTED, KR, "middle")
d.t(212, 476, "바깥 PID 미존재 · 차단", 13, BAD, KR, "middle")

# ── 호스트 측 박스 2개 (x=540, w=336) ─────────────────────────────────────
# 위: 호스트 시점 (focal ACC)
d.o.append(
    f'<rect x="540" y="184" width="336" height="104" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(708, 214, "호스트 PID 23400", 16, ACC, KR, "middle", 600)
d.t(708, 242, "ps -C sleep · struct pid 이중 번호", 13, INK, KR, "middle")
d.t(708, 270, "호스트에서 조회 · kill 전송 가능", 13, MUTED, KR, "middle")

# 아래: 호스트 데몬과 VM 대비 위험
d.tone(540, 360, 336, 140, BAD, 6, "14", 1.1)
d.t(708, 392, "호스트 containerd (예시 PID 2153)", 14, INK, KR, "middle", 600)
d.t(708, 428, "VM 과 갈리는 가시성 경계", 13, BAD, KR, "middle", 600)
d.t(708, 464, "호스트 침해 = 모든 컨테이너 노출", 13, MUTED, KR, "middle")

# ── 호스트 링 하단 공통 기반 (3 커널 공유 한계 + 3제약명) ──────────────────
BASE = "3 커널 공유 한계 · 3제약(namespace 시야 · 루트 디렉토리 · cgroup 자원)"
fit(BASE, 12, 840)
d.t(460, 544, BASE, 12, MUTED, KR, "middle")

d.legend(
    580,
    [("호스트 가시(핵심)", ACC), ("컨테이너 PID ns", INFO), ("PID 1 종료", WARN), ("차단·노출 위험", BAD)],
)
d.save(str(ASSETS / "04-02.host-view.svg"))
print("ok 04-02 host-view")
