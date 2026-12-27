# 타입 스펙: type-architecture — 03-01 전체 개념 지도. 3×3 스네이크 대신 절별 독립 행으로 구성한다. §1~2 자원 고갈 위협·cgroup 컨트롤러·/sys/fs/cgroup 의사 파일시스템(v1/v2), §3~4 파일 조작 4단계(mkdir·100000→98304·PID 29903·ls→Killed 137, v2 memory.max 병기), §5 Docker CLI 래핑(cgroupfs 드라이버 기준)과 Docker Desktop VM 경계, §6 cgroups v1(tmpfs: v1/hybrid)→v2 통합 계층·rootless 위임·K8s 1.25 GA·1.35 중단을 계층별 행으로 분리한다. focal 은 §1~2 의 핵심 인터페이스 접점인 /sys/fs/cgroup.
# 사실 출처: 노트 §1(굶기기·fork bomb·pids), §2(/sys/fs/cgroup·의사 파일시스템·v1 tmpfs+cgroupfs), §3(mkdir memory/liz), §4(100000→98304·cgroup.procs·29903·ls→Killed·SIGKILL 137), §5(docker run --memory 100M·104857600·cgroupfs·Docker Desktop 리눅스 VM), §6(mygroup·yourgroup·ourgroup·memory.max·tmpfs v1/hybrid·cgroup2fs·rootless·K8s 1.25 GA·1.35 v1 중단)
# Layout conventions: W=920, 절별 4개 독립 행, 모든 좌표 4의 배수. 제목 14px·본문/부제 13px·화살표 12px.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, WARN, INFO, KR, MONO

W, H = 920, 576


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 03-01 OVERVIEW",
    "cgroup은 디렉토리 생성과 파일 쓰기로 자원을 제한합니다",
    "03-01 전체 개념 지도. §1~2 는 자원 고갈 위협(굶기기·fork bomb)에 cgroup 컨트롤러가 대응하고 커널이 /sys/fs/cgroup 의사 파일시스템으로 노출하는 구조다. "
    "§3~4 는 예시 그룹 mkdir memory/liz, 100000에서 98304로 정렬되는 한도 쓰기(v2 memory.max), cgroup.procs PID 29903 배정, 한도 초과 시 ls의 OOM Killed(SIGKILL 137) 종료 4단계다. "
    "§5 는 Docker --memory 100M 이 cgroupfs 드라이버 기준 docker/<ID> 와 104857600 바이트를 기록하는 래핑과 Docker Desktop 별도 VM 커널 경계다. "
    "§6 은 v1 다중 계층(stat 출력 tmpfs: v1/hybrid)에서 v2 통합 계층(예시 ourgroup·memory.max·cgroup2fs)과 rootless 위임·K8s 1.25 GA·v1.35 v1 중단으로의 전환이다.",
    lead="절별 독립 행으로 구성했습니다. 1~2절 목적·계층, 3~4절 파일 조작, 5절 Docker 래핑, 6절 v2 통합 계층입니다.",
)


def sec_badge(yc, label):
    d.chip(48, yc, label, MUTED, 11, 6)


def card(x, y, w, h, title, subs, c=None, focal=False):
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, w, h)
        tcol = INK
    if len(subs) == 1:
        d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
        d.t(x + w / 2, y + 54, subs[0], 13, MUTED, kr(subs[0]), "middle")
    else:
        d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 48 + n * 22, s, 13, MUTED, kr(s), "middle")


def connect_row(xs, w, yc, labels):
    for j, lab in enumerate(labels):
        x1, x2 = xs[j] + w, xs[j + 1]
        d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
        d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, kr(lab), "middle", 600)


# ── Row 1: §1~2 자원 고갈 위협 · 컨트롤러 · 의사 파일시스템 ────────────────
R1_Y, R1_H = 100, 76
R3_X = [92, 376, 660]
R3_W = 228
sec_badge(R1_Y + R1_H / 2, "§1~2")
connect_row(R3_X, R3_W, R1_Y + R1_H / 2, ("대응", "노출"))
card(R3_X[0], R1_Y, R3_W, R1_H, "자원 고갈 위협", ["굶기기 · fork bomb"], BAD)
card(R3_X[1], R1_Y, R3_W, R1_H, "cgroup 컨트롤러", ["memory · cpu · pids"], INFO)
card(R3_X[2], R1_Y, R3_W, R1_H, "/sys/fs/cgroup", ["의사 파일시스템 (v1/v2)"], focal=True)

d.line(12, 188, W - 24, 188, RULE, 0.8, "4 4")

# ── Row 2: §3~4 파일 조작 4단계 (v1 실습 + v2 대응) ────────────────────────
R2_Y, R2_H = 200, 84
R2_X = [92, 300, 508, 716]
R2_W = 172
sec_badge(R2_Y + R2_H / 2, "§3~4")
connect_row(R2_X, R2_W, R2_Y + R2_H / 2, ("한도", "배정", "초과"))
card(R2_X[0], R2_Y, R2_W, R2_H, "1. 그룹 생성", ["mkdir memory/liz", "예시 그룹 · 파일 생성"])
card(R2_X[1], R2_Y, R2_W, R2_H, "2. 한도 쓰기", ["100000 → 98304", "v2: memory.max"])
card(R2_X[2], R2_Y, R2_W, R2_H, "3. PID 배정", ["cgroup.procs", "셸 PID 29903"])
card(R2_X[3], R2_Y, R2_W, R2_H, "4. OOM 종료", ["ls → Killed (137)", "SIGKILL · OOM 강제"], BAD)

d.line(12, 296, W - 24, 296, RULE, 0.8, "4 4")

# ── Row 3: §5 Docker 래핑과 Docker Desktop VM 경계 ─────────────────────────
R3_Y, R3_H = 308, 84
sec_badge(R3_Y + R3_H / 2, "§5")
connect_row(R3_X, R3_W, R3_Y + R3_H / 2, ("생성", "VM 경계"))
card(R3_X[0], R3_Y, R3_W, R3_H, "Docker CLI 래핑", ["--memory 100M", "옵션으로 파일 조작 감쌈"])
card(R3_X[1], R3_Y, R3_W, R3_H, "컨테이너 cgroup", ["docker/<ID> (cgroupfs)", "104857600B (v1 기준)"])
card(R3_X[2], R3_Y, R3_W, R3_H, "Docker Desktop", ["별도 리눅스 VM 커널", "호스트에서 미노출"], WARN)

d.line(12, 404, W - 24, 404, RULE, 0.8, "4 4")

# ── Row 4: §6 cgroups v2 통합 계층 · 위임 · Kubernetes ───────────────────────
R4_Y, R4_H = 416, 84
sec_badge(R4_Y + R4_H / 2, "§6")
connect_row(R3_X, R3_W, R4_Y + R4_H / 2, ("통합", "표준"))
card(R3_X[0], R4_Y, R3_W, R4_H, "v1 다중 계층", ["예: mygroup · yourgroup", "stat: tmpfs (v1/hybrid)"], INFO)
card(R3_X[1], R4_Y, R3_W, R4_H, "v2 통합 계층", ["예: ourgroup (단일 트리)", "memory.max · cgroup2fs"], OK)
card(R3_X[2], R4_Y, R3_W, R4_H, "위임과 K8s 기준", ["systemd rootless 위임", "K8s 1.25 GA · 1.35 중단"], OK)

d.legend(528, [("고갈·종료", BAD), ("컨트롤러·v1", INFO), ("파일 접점 (핵심)", ACC), ("VM 제약", WARN), ("v2 표준", OK)])
d.save(str(ASSETS / "03-01.chapter-overview.svg"))
print("ok 03-01 chapter-overview")
