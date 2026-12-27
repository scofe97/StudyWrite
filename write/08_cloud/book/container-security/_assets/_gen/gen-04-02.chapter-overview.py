# 타입 스펙: type-architecture — 04-02 전체 개념 지도. §1 network namespace(lo DOWN → veth 쌍 → 격리 라우팅), §2 user namespace(uid_map 0 1000 1·hostUsers: false opt-in → rootless → CVE-2018-18955·EACCES), §3 IPC(Pod 공유·세마포어) · cgroup ns(4.6+), §4~5 이중 PID(10=23400)·단방향 시야 → 호스트 침해 위험 → 전용 호스트·Fedora CoreOS·Photon·Elemental·CIS 를 절별 독립 행으로 분리한다. focal 은 §2 user namespace.
# 사실 출처: 노트 §1(lo DOWN·ve1 192.168.1.100/24·격리 라우팅), §2(uid_map 0 1000 1·hostUsers: false opt-in·rootless·idmapped mount·CVE-2018-18955·EACCES), §3(Pod 내 IPC 공유·세마포어·cgroup ns 커널 4.6+), §4(PID 10=23400·단방향 시야·커널 공유), §5(전용 호스트·Thin OS·Fedora CoreOS·Photon·Elemental·불변 운영·CIS)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 580


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 04-02 OVERVIEW",
    "나머지 namespace 4종과 호스트 시야 한계에서 전용 OS 운영으로 이어집니다",
    "04-02 전체 지도. §1 은 network namespace 가 DOWN 상태 lo 에서 veth 쌍(ve1: 192.168.1.100/24)과 격리 라우팅 테이블 직결 경로로 이어지는 흐름이다. "
    "§2 는 user namespace 가 uid_map 0 1000 1 과 Kubernetes hostUsers: false(opt-in)로 컨테이너 root 를 호스트 비특권으로 바꾸며 CVE-2018-18955 와 바인드 마운트 EACCES 제약이 따르는 흐름이다. "
    "§3 은 Pod 내 공유 메모리·세마포어를 다루는 IPC namespace 와 커널 4.6 이상 cgroup namespace 를 나란히 정리한다. "
    "§4~5 는 이중 PID(안 10 = 밖 23400)와 호스트→컨테이너 단방향 시야, 호스트 침해 시 전체 노출 위험, 전용 호스트·Fedora CoreOS·Photon·Elemental·CIS 대응으로 이어진다.",
    lead="절 번호별로 축을 분리했습니다. §3 은 독립된 두 namespace 를 나란히 정리했고, §2 user namespace 가 탈출 피해를 줄이는 핵심입니다.",
)


def sec_badge(y_center, label):
    d.chip(44, y_center, label, MUTED, 11, 6)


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
        d.t(x + w / 2, y + 52, subs[0], 13, MUTED, kr(subs[0]), "middle")
    else:
        d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 48 + n * 20, s, 13, MUTED, kr(s), "middle")


# ── Row 1: §1 network namespace ───────────────────────────────────────────
R1_Y, R1_H = 96, 80
sec_badge(R1_Y + R1_H / 2, "§1")
X3 = [88, 380, 672]
W3 = 228
card(X3[0], R1_Y, W3, R1_H, "network namespace", ["lo 하나 · DOWN 시작", "외부 통신 차단"], INFO)
card(X3[1], R1_Y, W3, R1_H, "veth 쌍 · 양 끝 UP", ["ve1 ↔ ve2 케이블", "ve1: 192.168.1.100/24"], OK)
card(X3[2], R1_Y, W3, R1_H, "격리 라우팅 테이블", ["192.168.1.0/24 직결", "호스트 테이블과 별개"])
for j, lab in enumerate(("쌍 연결", "경로 추가")):
    x1, x2 = X3[j] + W3, X3[j + 1]
    yc = R1_Y + R1_H / 2
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
    fit(lab, 12, x2 - x1 - 4)
    d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, KR, "middle", 600)

d.line(12, 188, W - 24, 188, RULE, 0.8, "4 4")

# ── Row 2: §2 user namespace (focal) ──────────────────────────────────────
R2_Y, R2_H = 200, 88
sec_badge(R2_Y + R2_H / 2, "§2")
card(X3[0], R2_Y, W3, R2_H, "user namespace", ["uid_map: 0 1000 1", "hostUsers: false (opt-in)"], focal=True)
card(X3[1], R2_Y, W3, R2_H, "호스트 비특권 · rootless", ["탈출 시 UID 1000", "idmapped mount 대응"], OK)
card(X3[2], R2_Y, W3, R2_H, "경계 취약점 · 제약", ["CVE-2018-18955", "바인드 마운트 EACCES"], BAD)
for j, lab in enumerate(("매핑", "제약")):
    x1, x2 = X3[j] + W3, X3[j + 1]
    yc = R2_Y + R2_H / 2
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
    d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, KR, "middle", 600)

d.line(12, 300, W - 24, 300, RULE, 0.8, "4 4")

# ── Row 3: §3 IPC · cgroup namespace ──────────────────────────────────────
R3_Y, R3_H = 312, 88
sec_badge(R3_Y + R3_H / 2, "§3")
card(88, R3_Y, 384, R3_H, "IPC (Pod 공유 · 세마포어)", ["컨테이너 공유 메모리 격리", "Pod 제로카피 · 세마포어 동기화"], INFO)
card(516, R3_Y, 384, R3_H, "cgroup ns (커널 4.6+)", ["cgroup FS의 chroot 시야", "uname -r · 하위 트리만 노출"], INFO)
d.line(494, R3_Y + 8, 494, R3_Y + R3_H - 8, RULE, 1.0, "4 4")

d.line(12, 412, W - 24, 412, RULE, 0.8, "4 4")

# ── Row 4: §4~5 호스트 시야와 전용 OS ─────────────────────────────────────
R4_Y, R4_H = 424, 88
sec_badge(R4_Y + R4_H / 2, "§4~5")
card(X3[0], R4_Y, W3, R4_H, "이중 PID · 단방향 시야", ["안 PID 10 = 밖 23400", "호스트→컨테이너 단방향"], INFO)
card(X3[1], R4_Y, W3, R4_H, "호스트 침해 = 전체 노출", ["커널 공유 · VM과 차이", "호스트 → 컨테이너 kill"], BAD)
card(X3[2], R4_Y, W3, R4_H, "전용 호스트 · Thin OS", ["Fedora CoreOS·Photon", "Elemental · 불변 · CIS"], OK)
for j, lab in enumerate(("가시성", "대응")):
    x1, x2 = X3[j] + W3, X3[j + 1]
    yc = R4_Y + R4_H / 2
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
    d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, KR, "middle", 600)

d.legend(536, [("격리 메커니즘", INFO), ("핵심 (user ns)", ACC), ("연결 · 대응", OK), ("한계 · 위험", BAD)])
d.save(str(ASSETS / "04-02.chapter-overview.svg"))
print("ok 04-02 overview")
