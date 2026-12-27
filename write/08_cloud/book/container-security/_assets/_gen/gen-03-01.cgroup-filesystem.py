# 타입 스펙: type-tree — cgroups v1 기준 /sys/fs/cgroup(tmpfs 루트) 아래 자원 종류별 cgroupfs 계층, memory 안의 mkdir 한 예시 cgroup(예: liz/), 커널이 채운 파라미터·통계 파일(v1 이름 + v2 단일 트리 대응 파일명 memory.max·memory.current·memory.peak v5.19+ 병기)을 왼쪽→오른쪽 트리로 보인다. focal 은 mkdir 로 생긴 예: liz/.
# 사실 출처: 노트 §2(v1 tmpfs+cgroupfs 계층·의사 파일시스템·파라미터/통계 구분), §3(mkdir memory/liz·커널 파일 생성), §4(cgroup.procs), §5(docker/<ID> cgroupfs 드라이버 기준), §6(v2 단일 트리 대응 memory.max·memory.current·memory.peak 커널 5.19+)
# Layout conventions: W=944, 4열 폭 [152,152,160,332], 열 간격 36(버스 화살표 길이 16 통일), 노드 높이 64, 파일 행 stride 76(y=136·212·288·364), 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, INFO, KR, MONO

W, H = 944, 504
NH = 64
COLS = [(20, 152), (208, 152), (396, 160), (592, 332)]


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "TREE · 03-01 §2~3",
    "디렉토리를 만들면 커널이 cgroup 파일을 채웁니다",
    "cgroups v1 기준 트리 구조. /sys/fs/cgroup tmpfs 루트 아래 자원별 cgroupfs 계층(pids·memory·cpu·blkio)이 마운트되고, "
    "memory 계층에서 mkdir memory/liz 로 예시 디렉토리를 만들면 커널이 쓰기 파일(memory.limit_in_bytes·cgroup.procs)과 "
    "읽기 통계 파일(memory.usage_in_bytes·memory.max_usage_in_bytes)을 채운다. "
    "cgroups v2 는 단일 트리이며 각 파일은 memory.max·cgroup.procs·memory.current·memory.peak(커널 5.19+)에 대응한다. "
    "Docker cgroupfs 드라이버는 docker/<컨테이너 ID>/ 디렉토리를 자동 생성한다.",
    lead="계층은 cgroups v1 기준입니다. v2는 단일 트리이며 오른쪽에 대응 파일명을 함께 적었습니다.",
)


def node(col, y, title, sub, c=None, title_size=14, mono_title=True):
    x, w = COLS[col]
    fit(title, title_size, w - 16)
    fit(sub, 13, w - 16)
    if c:
        d.tone(x, y, w, NH, c, 6, "14" if c != ACC else "1F", 1.6 if c == ACC else 1.1)
    else:
        d.box(x, y, w, NH)
    d.t(x + w / 2, y + 26, title, title_size, c or INK, MONO if mono_title else kr(title), "middle", 600)
    d.t(x + w / 2, y + 48, sub, 13, MUTED, kr(sub), "middle")


def bus(col_a, ya, col_b, ys, c=SOFT):
    xa = COLS[col_a][0] + COLS[col_a][1]
    xb = COLS[col_b][0]
    xm = xa + 16
    d.line(xa, ya, xm, ya, c, 1.2)
    d.line(xm, min(ys + [ya]), xm, max(ys + [ya]), c, 1.2)
    for y in ys:
        d.arrow([(xm, y), (xb - 4, y)], c, "soft", 1.2)


# 열 머리
d.t(COLS[1][0], 116, "자원별 계층 (v1 cgroupfs)", 13, MUTED, KR, "start", 600)
d.t(COLS[2][0], 116, "cgroup = 디렉토리", 13, MUTED, KR, "start", 600)
d.t(COLS[3][0], 116, "커널이 채운 파일 (v1 / v2 대응)", 13, MUTED, KR, "start", 600)

FILE_Y = [136 + 76 * i for i in range(4)]  # 136, 212, 288, 364
CY = [y + NH // 2 for y in FILE_Y]         # 168, 244, 320, 396
MID_Y = 252                                # center 284
MID = MID_Y + NH // 2                      # 284

# 직각 연결선 먼저 (z-order)
bus(0, MID, 1, [CY[0], MID, CY[3]])
bus(1, MID, 2, [MID, CY[3]])
bus(2, MID, 3, CY)

# 노드
node(0, MID_Y, "/sys/fs/cgroup", "tmpfs 루트 (v1)", title_size=13)
node(1, FILE_Y[0], "pids", "프로세스 수 제한", title_size=14)
node(1, MID_Y, "memory", "메모리 최상위", title_size=14)
node(1, FILE_Y[3], "cpu · blkio …", "기타 자원 계층", title_size=13)
node(2, MID_Y, "예: liz/", "mkdir memory/liz", ACC, title_size=14, mono_title=False)
node(2, FILE_Y[3], "docker/", "<ID>/ (cgroupfs)", title_size=14)

node(3, FILE_Y[0], "memory.limit_in_bytes", "쓰기 · 한도 (v2: memory.max)", OK, title_size=13)
node(3, FILE_Y[1], "cgroup.procs", "쓰기 · PID 배정 (v2 동일)", OK, title_size=13)
node(3, FILE_Y[2], "memory.usage_in_bytes", "읽기 · 현재 (v2: memory.current)", INFO, title_size=13)
node(3, FILE_Y[3], "memory.max_usage_in_bytes", "읽기 · 최고 (v2: memory.peak, 5.19+)", INFO, title_size=13)

d.legend(456, [("mkdir 로 만든 예시 cgroup (핵심)", ACC), ("쓰기 · 한도와 배정", OK), ("읽기 · 커널 통계", INFO)])
d.save(str(ASSETS / "03-01.cgroup-filesystem.svg"))
print("ok 03-01 cgroup-filesystem")
