# 타입 스펙: type-architecture — 02-01 전체 개념 지도. §1 시스템 콜·공유 커널, §2~3 파일 권한·setuid, §4 Linux capability·setcap, §5 컨테이너 권한 상승과 3중 차단을 절별 독립 행과 좌측 흐름 축으로 연결해 배치한다. focal 은 §5 컨테이너 권한 상승.
# 사실 출처: 노트 핵심 요약·§1(유저 공간·시스템 콜 300여 종·단일 커널), §2~3(DAC rwx·chmod u+s·euid=0·CapBnd 상한), §4(capability 5집합 64비트·setcap cap_net_raw+p·CapPrm→소켓 시 CapEff·getcap), §5(기본 UID 0·탈출 시 호스트 root·비root 잔존 경로·비root·cap drop ALL·no-new-privileges 3중 차단)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 648


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


lead_text = "절 번호별로 층을 나눴습니다. §1~4 커널 권한 장치가 §5 컨테이너 권한 상승과 차단으로 이어집니다."
fit(lead_text, 12, W - 24)

d = D(
    W, H, "ARCHITECTURE · 02-01 OVERVIEW",
    "시스템 콜과 파일 권한 위에 setuid·capability가 얹히고, 어긋나면 권한 상승입니다",
    "02-01 전체 지도. §1은 유저 공간 앱이 시스템 콜 인터페이스를 거쳐 호스트의 단일 커널에 닿는 구조다. "
    "§2~3은 rwx 파일 권한(DAC)에 setuid 특수 비트(chmod u+s)가 더해져 실행 시 유효 ID(euid=0)와 CapBnd 내 권한을 승계하는 흐름이다. "
    "§4는 root 통짜 특권을 5집합·64비트 capability로 쪼개 setcap cap_net_raw+p로 CapPrm에 넣고 소켓을 열 때만 CapEff로 올리는 길이다. "
    "§5는 §1~4의 권한 경계가 기본 UID 0 컨테이너의 짧은 권한 상승 경로와 비root·cap drop ALL·no-new-privileges 3중 차단 분기로 이어지는 구조다.",
    lead=lead_text,
)


def sec_badge(yc, label, c=MUTED):
    d.chip(48, yc, label, c, 12, 6)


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
        d.t(x + w / 2, y + 30, title, 14, tcol, kr(title), "middle", 600)
        d.t(x + w / 2, y + 54, subs[0], 13, MUTED, kr(subs[0]), "middle")
    else:
        d.t(x + w / 2, y + 30, title, 14, tcol, kr(title), "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 58 + n * 24, s, 13, MUTED, kr(s), "middle")


def row3(y, h, sec, nodes, labels):
    sec_badge(y + h / 2, sec)
    xs = [92, 374, 656]
    w = 236
    for j, (title, subs, c) in enumerate(nodes):
        card(xs[j], y, w, h, title, subs, c)
    for j, lab in enumerate(labels):
        x1, x2 = xs[j] + w, xs[j + 1]
        yc = y + h / 2
        d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
        d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, KR, "middle", 600)


# ── Row 1: §1 시스템 콜과 공유 커널 ────────────────────────────────────────
row3(
    100, 76, "§1",
    [
        ("유저 공간 앱", ["컨테이너 · 호스트 (낮은 권한)"], None),
        ("시스템 콜 인터페이스", ["300여 종 · glibc · syscall"], INFO),
        ("공유 호스트 커널", ["권한 검사 · 커널 하나뿐"], None),
    ],
    ("호출", "집중"),
)
d.line(88, 188, W - 24, 188, RULE, 0.8, "4 4")

# ── Row 2: §2~3 파일 권한과 setuid ────────────────────────────────────────
row3(
    200, 76, "§2~3",
    [
        ("파일 권한 (DAC)", ["rwx 세 묶음 · ls -l 확인"], None),
        ("setuid 특수 비트", ["chmod u+s · 소유자 x→s"], None),
        ("유효 ID 승계 (EUID)", ["euid=0 · CapBnd 내 전부"], BAD),
    ],
    ("확장", "승계"),
)
d.line(88, 288, W - 24, 288, RULE, 0.8, "4 4")

# ── Row 3: §4 Linux capability ────────────────────────────────────────────
row3(
    300, 76, "§4",
    [
        ("Linux capability", ["5집합 · 64비트 특권 조각"], INFO),
        ("최소 권한 부여", ["setcap cap_net_raw+p"], INFO),
        ("허용(CapPrm)→활성", ["소켓 시 CapEff · getcap"], OK),
    ],
    ("분리", "부여"),
)
d.line(88, 396, W - 24, 396, RULE, 0.8, "4 4")

# ── 좌측 절간 수직 연결 (§1 → §2~3 → §4 → §5) ──────────────────────────────
R4_Y, R4_H = 428, 132
R4_MID = R4_Y + R4_H / 2  # 494
d.arrow([(48, 150), (48, 224)], SOFT, "soft", 1.3)
d.arrow([(48, 250), (48, 324)], SOFT, "soft", 1.3)
d.arrow([(48, 350), (48, R4_MID - 14)], ACC, "acc", 1.5)

# §1~4 바닥 권한 장치 → §5 핵심 카드 수직 연결
d.arrow([(262, 380), (262, R4_Y + 4)], ACC, "acc", 1.5)
d.t(274, 415, "권한 경계 적용", 12, ACC, KR, "start", 600)

# ── Row 4: §5 컨테이너 권한 상승과 차단 분기 ──────────────────────────────
sec_badge(R4_MID, "§5", ACC)
card(
    92, R4_Y + 8, 340, 116,
    "컨테이너 권한 상승 (핵심)",
    ["기본 UID 0 → 탈출 즉시 호스트 root", "비root 여도 setuid · 과다 cap 잔존"],
    focal=True,
)

# 1→2 직각 분기 버스
BUS_X = 456
BX, BW = 500, 392
Y_TOP, Y_BOT = 436, 500
BH = 52
d.line(432, R4_MID, BUS_X, R4_MID, SOFT, 1.3)
d.line(BUS_X, Y_TOP + BH / 2, BUS_X, Y_BOT + BH / 2, SOFT, 1.3)

d.arrow([(BUS_X, Y_TOP + BH / 2), (BX - 4, Y_TOP + BH / 2)], BAD, "bad", 1.3)
d.t((BUS_X + BX) / 2, Y_TOP + BH / 2 - 10, "방치", 12, BAD, KR, "middle", 600)
d.tone(BX, Y_TOP, BW, BH, BAD, 6, "14", 1.1)
fit("미차단 · 호스트 root 노출", 14, BW - 24)
fit("기본 root 또는 setuid · 과다 cap 악용", 13, BW - 24)
d.t(BX + 16, Y_TOP + 22, "미차단 · 호스트 root 노출", 14, BAD, KR, "start", 600)
d.t(BX + 16, Y_TOP + 42, "기본 root 또는 setuid · 과다 cap 악용", 13, MUTED, KR, "start")

d.arrow([(BUS_X, Y_BOT + BH / 2), (BX - 4, Y_BOT + BH / 2)], OK, "ok", 1.3)
d.t((BUS_X + BX) / 2, Y_BOT + BH / 2 - 10, "차단", 12, OK, KR, "middle", 600)
d.tone(BX, Y_BOT, BW, BH, OK, 6, "14", 1.1)
fit("3중 차단 · 최소 권한 고정", 14, BW - 24)
fit("비root · cap drop ALL · no-new-privileges", 13, BW - 24)
d.t(BX + 16, Y_BOT + 22, "3중 차단 · 최소 권한 고정", 14, OK, KR, "start", 600)
d.t(BX + 16, Y_BOT + 42, "비root · cap drop ALL · no-new-privileges", 13, MUTED, kr("비root · cap drop ALL · no-new-privileges"), "start")

d.legend(604, [("시스템 콜 · capability", INFO), ("권한 상승 위험", BAD), ("컨테이너 경로 (핵심)", ACC), ("최소 권한 · 차단", OK)])
d.o = [s.replace('font-size="11"', 'font-size="12"') for s in d.o]
d.save(str(ASSETS / "02-01.chapter-overview.svg"))
print("ok 02-01 chapter-overview")
