# 타입 스펙: type-data-flow — 컨테이너 안 UID 0 이 변환 경계를 지나 호스트 유효 UID 로 바뀌고 탈출·바인드 마운트 결과가 갈리는 2트랙 흐름도. 트랙 A(매핑 없음 A1~A3) vs 트랙 B(uid_map 0 1000 1 · rootless · userns-remap · K8s hostUsers: false opt-in B1~B3) 및 하단 경계 제약(CVE-2018-18955 역방향 변환 누락·idmapped mount·K8s 비호환). focal 은 uid_map 변환 카드.
# 사실 출처: 노트 §2(UID 0 직결, uid_map 0 1000 1, rootless·userns-remap, K8s hostUsers: false opt-in 기본 65,536개 대역, CVE-2018-18955 >5개 UID·GID 범위 중첩·역방향 변환 누락, 바인드 마운트 EACCES 와 idmapped mount 해소, host*·NFS 비호환)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 616
XS = [24, 212, 464, 668]
WS = [156, 220, 172, 228]


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "DATA-FLOW · 04-02 §2",
    "uid_map 이 있으면 컨테이너 root 가 호스트 비특권 UID 1000 으로 바뀝니다",
    "매핑이 없는 트랙 A(A1~A3)는 컨테이너 UID 0 이 변환 없이 호스트 UID 0 으로 직결돼 탈출 시 호스트 전체를 장악한다. "
    "매핑이 있는 트랙 B(B1~B3)는 /proc/pid/uid_map 의 0 1000 1 예시 또는 Kubernetes hostUsers: false(opt-in, Pod별 기본 65,536개 대역)로 호스트 비특권 UID 에 대응해 "
    "탈출 시 호스트 root 탈취를 막고, 바인드 마운트 EACCES(권한 거부)는 idmapped mount 로 푼다. "
    "하단에 CVE-2018-18955(>5개 UID·GID 범위 중첩, 역방향 변환 누락)와 마운트·K8s 제약을 표시한다.",
    lead="시작: 컨테이너 안 UID 0 프로세스의 자원 접근·탈출 — 변환 경계 유무에 따라 호스트 권한이 갈립니다.",
)

# ── 상단 4단계 열 헤더 ────────────────────────────────────────────────────
HEADERS = ("1. 컨테이너 내부", "2. 매핑 경계", "3. 호스트 유효 UID", "4. 탈출 · 마운트 결과")
for x, w, h in zip(XS, WS, HEADERS):
    fit(h, 13, w - 8)
    d.box(x, 96, w, 32, "#161B22")
    d.t(x + w / 2, 117, h, 13, INK, KR, "middle", 600)


def draw_arrows(y_center, codes, col, mk):
    for k, code in enumerate(codes):
        x1 = XS[k] + WS[k] + 2
        x2 = XS[k + 1] - 4
        d.arrow([(x1, y_center), (x2, y_center)], col, mk, 1.4)
        d.t((x1 + x2) / 2, y_center - 10, code, 12, col, MONO, "middle", 600)


def cell(k, y, h, title, subs, c=None, tf=None, dashed=False, sub_size=13):
    x, w = XS[k], WS[k]
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, sub_size, w - 16)
    if dashed:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="#00000000" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="5 4"/>'
        )
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, h)
    tcol = c or INK
    tf_use = tf or kr(title)
    if len(subs) == 1:
        d.t(x + w / 2, y + 40, title, 14, tcol, tf_use, "middle", 600)
        d.t(x + w / 2, y + 66, subs[0], sub_size, MUTED, kr(subs[0]), "middle")
    elif len(subs) == 2:
        d.t(x + w / 2, y + 36, title, 14, tcol, tf_use, "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 64 + n * 24, s, sub_size, MUTED, kr(s), "middle")
    else:
        d.t(x + w / 2, y + 30, title, 14, tcol, tf_use, "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 60 + n * 26, s, sub_size, MUTED, kr(s), "middle")


# ── 트랙 A: 매핑 없음 ─────────────────────────────────────────────────────
YA, HA = 160, 100
d.t(24, YA - 10, "트랙 A · 매핑 없음 (기본 컨테이너)", 13, BAD, KR, "start", 600)
draw_arrows(YA + HA // 2, ("A1", "A2", "A3"), BAD, "bad")

cell(0, YA, HA, "UID 0", ["컨테이너 root"], None, MONO)
cell(1, YA, HA, "변환 없음", ["동일 user ns", "UID 그대로 통과"], None, KR, dashed=True)
cell(2, YA, HA, "호스트 UID 0", ["진짜 호스트 root"], BAD, KR)
cell(3, YA, HA, "호스트 전체 장악", ["탈출 1회로 root 탈취", "호스트 파일 무제한"], BAD, KR)

# ── 트랙 B: 매핑 있음 (focal = uid_map) ───────────────────────────────────
YB, HB = 304, 148
d.t(24, YB - 10, "트랙 B · 매핑 있음 (rootless · userns-remap · K8s hostUsers: false)", 13, OK, KR, "start", 600)
draw_arrows(YB + HB // 2, ("B1", "B2", "B3"), OK, "ok")

cell(0, YB, HB, "UID 0", ["컨테이너 root", "내부 capability"], None, MONO)

# Focal: uid_map 변환 카드 (단일 예시 vs K8s 65,536 대역 구분선 분리)
ux, uw = XS[1], WS[1]
d.o.append(
    f'<rect x="{ux}" y="{YB}" width="{uw}" height="{HB}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
fit("/proc/<pid>/uid_map (예시)", 12, uw - 16)
d.t(ux + uw / 2, YB + 22, "/proc/<pid>/uid_map (예시)", 12, ACC, KR, "middle", 600)
for fx, val, cap in (
    (ux + 38, "0", "안쪽"),
    (ux + 110, "1000", "호스트"),
    (ux + 182, "1", "개수"),
):
    d.t(fx, YB + 54, val, 18, INK, MONO, "middle", 600)
    d.t(fx, YB + 74, cap, 12, MUTED, KR, "middle")
d.line(ux + 16, YB + 90, ux + uw - 16, YB + 90, RULE, 0.9, "3 3")
fit("K8s hostUsers: false (opt-in)", 11, uw - 16)
d.t(ux + uw / 2, YB + 112, "K8s hostUsers: false (opt-in)", 11, ACC, MONO, "middle", 600)
fit("Pod별 기본 65,536개 대역", 12, uw - 16)
d.t(ux + uw / 2, YB + 134, "Pod별 기본 65,536개 대역", 12, MUTED, KR, "middle")

cell(2, YB, HB, "호스트 비특권 UID", ["예시 UID 1000 (일반)", "호스트 전역 root 불가"], OK, KR, sub_size=12)
cell(
    3, YB, HB, "탈출 시 비특권 제한",
    ["호스트 root 탈취 차단", "마운트 EACCES(권한 거부)", "해법: idmapped mount"],
    OK, KR, sub_size=12,
)

# ── 하단 경계 제약 띠 (y=472..540) ────────────────────────────────────────
d.tone(24, 472, 872, 68, WARN, 6, "14", 1.1)
d.t(40, 511, "경계 제약", 14, WARN, KR, "start", 600)
L1 = "CVE-2018-18955 · >5개 UID·GID 범위 중첩 · 역방향 변환 누락 (4.15.x~4.19.2 미만)"
L2 = "바인드 마운트 EACCES · idmapped mount 해소 · K8s hostUsers: false 는 host*·NFS 불가"
fit(L1, 12, 736)
fit(L2, 12, 736)
d.t(144, 498, L1, 12, INK, KR, "start")
d.t(144, 524, L2, 12, MUTED, KR, "start")

d.legend(564, [("위험 · 직결", BAD), ("안전 · 비특권", OK), ("uid_map 변환 (핵심)", ACC), ("경계 제약", WARN)])
d.save(str(ASSETS / "04-02.user-namespace-mapping.svg"))
print("ok 04-02 user-namespace-mapping")
