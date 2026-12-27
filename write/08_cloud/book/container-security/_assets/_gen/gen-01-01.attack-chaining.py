# 타입 스펙: type-flowchart — 상하 2트랙 대조(Paired policy-evaluation traces 변형). 트랙 A는 root(UID 0, userns 미적용) 컨테이너에서 CVE-2019-5736으로 runc 재실행 시 호스트 장악까지 단축되는 경로, 트랙 B는 non-root·userns 1차 차단과 우회 시 RHEL 7 SELinux enforcing 2차 다층 경계 차단 경로를 대조한다. focal 은 A2 CVE-2019-5736 root 단축 지점.
# 사실 출처: 노트 §3(보안 경계, 공격 체이닝 4단계, CVE-2019-5736 runc 1.0-rc6 이하 /proc/self/exe FD 덮어쓰기, runc 재실행 시 호스트 root 실행, non-root·userns 1차 차단, RHEL 7 SELinux enforcing 2차 완화)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 544


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """dd.py 공용 파일을 수정하지 않고 lead·범례 한글만 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for item in items:
            lab, c = item[0], item[1]
            dash = item[2] if len(item) > 2 else None
            if dash is not None:
                s.line(x, y + 18, x + 18, y + 18, c, 1.5, dash if dash else None)
                s.t(x + 24, y + 22, lab, 12, MUTED, KR, "start")
                x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
            else:
                s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
                s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
                x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "FLOWCHART · 01-01 §3",
    "root 컨테이너는 체이닝을 단축하고, non-root와 SELinux 경계는 연쇄를 끊습니다",
    "같은 원격 코드 실행(RCE) 시작점에서 갈리는 상하 2트랙 대조. "
    "위 트랙 A는 컨테이너가 root(UID 0, userns 미적용)로 돌면 CVE-2019-5736(/proc/self/exe FD 결함으로 호스트 runc 덮어쓰기)이 성립해 "
    "다음 runc 재실행 시 호스트 root 권한을 얻어 호스트 전체가 장악된다. "
    "아래 트랙 B는 non-root·userns가 1차로 root 조건을 제거하고, 1차가 우회되거나 root로 실행된 경우에도 RHEL 7 SELinux enforcing이 2차 심층 방어로 호스트 변조를 막는다.",
    lead="시작: 의존성 취약점 원격 코드 실행. 위 트랙(A1~A3)은 방어 미흡, 아래 트랙(B1~B3)은 다층 방어입니다.",
)

ZX, ZW, ZH = 16, 888, 156
AY, BY = 100, 308
NW, GAP, X0 = 248, 60, 28
XS = [X0 + i * (NW + GAP) for i in range(3)]  # 28, 336, 644


def node(x, y, h, title, subs, c, rx=6, focal=False):
    fit(title, 14, NW - 16)
    for txt, _ in subs:
        fit(txt, 13, NW - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{NW}" height="{h}" rx="{rx}" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    else:
        d.tone(x, y, NW, h, c, rx, "14", 1.2)
        tcol = c
    d.t(x + NW / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    for k, (txt, col) in enumerate(subs):
        d.t(x + NW / 2, y + 54 + k * 22, txt, 13, col, kr(txt), "middle")


# ── 트랙 A: root 컨테이너 (단축 침해) ──────────────────────────────────────
d.box(ZX, AY, ZW, ZH, f"{BAD}08", BAD, 1.0, 8)
d.t(ZX + 16, AY + 24, "트랙 A · root 컨테이너 (UID 0 · userns 미적용) — 호스트 승격 단축", 13, BAD, KR, "start", 600)

NY_A, NH = AY + 40, 96  # y=140..236
node(XS[0], NY_A, NH, "A1 취약점 원격 실행", [("의존성 취약점으로 진입", MUTED), ("UID 0 · userns 미적용", BAD)], INFO, rx=16)
node(XS[1], NY_A, NH, "A2 CVE-2019-5736 악용", [("호스트 runc 덮어쓰기", INK), ("/proc/self/exe · FD 결함", MUTED)], ACC, rx=6, focal=True)
node(XS[2], NY_A, NH, "A3 호스트 전체 장악", [("runc 재실행 시 호스트 root", BAD), ("같은 호스트 컨테이너 노출", MUTED)], BAD, rx=16)

YMA = NY_A + NH // 2  # 188
d.arrow([(XS[0] + NW + 4, YMA), (XS[1] - 4, YMA)], BAD, "bad", 1.5)
d.t((XS[0] + NW + XS[1]) / 2, YMA - 10, "돌파", 12, BAD, KR, "middle", 600)
d.arrow([(XS[1] + NW + 4, YMA), (XS[2] - 4, YMA)], BAD, "bad", 1.5)
d.t((XS[1] + NW + XS[2]) / 2, YMA - 10, "재실행", 12, BAD, KR, "middle", 600)

# ── 중앙 분기 표기 (수평선은 텍스트 좌우로 분리) ─────────────────────────────
MID_Y = 282
d.line(ZX, MID_Y, 240, MID_Y, RULE, 0.9, "5 4")
d.line(680, MID_Y, ZX + ZW, MID_Y, RULE, 0.9, "5 4")
d.t(W / 2, MID_Y + 4, "분기 조건: 컨테이너 UID · userns · SELinux enforcing", 13, INK, KR, "middle", 600)

# ── 트랙 B: non-root · userns + SELinux (다층 차단) ─────────────────────────
d.box(ZX, BY, ZW, ZH, f"{OK}08", OK, 1.0, 8)
d.t(ZX + 16, BY + 24, "트랙 B · non-root · userns + SELinux enforcing — 다층 경계 차단", 13, OK, KR, "start", 600)

NY_B = BY + 40  # y=348..444
node(XS[0], NY_B, NH, "B1 취약점 원격 실행", [("동일한 의존성 취약점 진입", MUTED), ("주체: non-root (UID ≠ 0)", OK)], INFO, rx=16)
node(XS[1], NY_B, NH, "B2 1차 차단 · non-root", [("non-root·userns로 조건 제거", INK), ("runc 덮어쓰기 미성립", MUTED)], OK, rx=6)
node(XS[2], NY_B, NH, "B3 2차 차단 · SELinux", [("RHEL 7 enforcing 완화", INK), ("호스트 바이너리 변조 거부", MUTED)], OK, rx=16)

YMB = NY_B + NH // 2  # 396
d.arrow([(XS[0] + NW + 4, YMB), (XS[1] - 4, YMB)], OK, "ok", 1.5)
d.t((XS[0] + NW + XS[1]) / 2, YMB - 10, "1차 차단", 12, OK, KR, "middle", 600)
d.arrow([(XS[1] + NW + 4, YMB), (XS[2] - 4, YMB)], OK, "ok", 1.4, dash="5 4")
d.t((XS[1] + NW + XS[2]) / 2, YMB - 10, "우회 시", 12, OK, KR, "middle", 600)
d.t((XS[1] + NW + XS[2]) / 2, YMB + 20, "2차 방어", 12, MUTED, KR, "middle")

d.legend(496, [
    ("동일 진입점", INFO),
    ("root 단축 (핵심)", ACC),
    ("돌파 · 장악", BAD),
    ("다층 차단", OK),
    ("점선: 우회 시 2차", OK, "5 4"),
])
d.save(str(ASSETS / "01-01.attack-chaining.svg"))
print("ok 01-01 attack-chaining")
