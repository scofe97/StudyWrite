# 타입 스펙: type-er — OCI 이미지 아카이브의 해시 참조 구조(index.json → manifest(focal) → config · layers[] L1~L3)와 이미지 바깥의 실행 시점 런타임 번들(config.json · rootfs/) 경계를 분리해 보인다.
# 사실 출처: 노트 §1(index.json·manifest·config.digest·layers[].digest·L1~L3·docker run -e·Pod env→바깥 번들 config.json, 원본 이미지 불변), §2(runtime-spec 번들 config.json·rootfs).
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 568


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """W=920 에서 kr-ratio 100% 확보를 위해 lead·legend 를 12px 로 상향한 지역 서브클래스."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)


def entity(d, x, y, w, h, header, rows, c, focal=False):
    """ER 두 구획 엔티티 상자: 헤더(32px) + 본문 필드 행."""
    op = "1A" if focal else "10"
    sw = 1.6 if focal else 1.1
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER2}" stroke="{c}" stroke-width="{sw}"/>')
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="6" fill="{c}{op}" stroke="none"/>')
    d.line(x, y + 32, x + w, y + 32, c, 0.9)
    fit(header, 12, w - 20)
    d.t(x + 12, y + 21, header, 12, c, kr(header), "start", 600)
    for k, (txt, col) in enumerate(rows):
        fit(txt, 12, w - 20)
        d.t(x + 12, y + 54 + k * 24, txt, 12, col, kr(txt), "start")


d = D12(
    W, H, "ER · 06-01 §1",
    "OCI 이미지는 해시로 참조하고, 실행 시 바깥 번들로 풀립니다",
    "OCI 이미지 아카이브 안에서 index.json이 manifest를 가리키고, manifest가 config.digest와 layers[].digest(L1~L3)를 해시로 참조한다. "
    "실행 시점에는 원본 이미지를 고치지 않고 바깥 런타임 번들에 config.json(docker run -e·Pod env 덮어쓰기 반영)과 rootfs/를 만든다.",
    lead="왼쪽 아카이브 안의 해시 참조(실선)와 오른쪽 바깥 런타임 번들 변환(점선)의 경계를 구분해 읽습니다.",
)

# 왼쪽 구획: OCI 이미지 아카이브 (저장 · 불변)
d.o.append(f'<rect x="24" y="96" width="580" height="404" rx="8" fill="#12171F" stroke="{INFO}" stroke-opacity="0.45" stroke-width="1.1"/>')
d.t(40, 118, "OCI 이미지 아카이브 (저장 · 불변)", 12, MUTED, KR, "start", 600)

# 오른쪽 구획: 런타임 번들 (실행 시점 · 이미지 바깥)
d.o.append(f'<rect x="660" y="96" width="236" height="404" rx="8" fill="{OK}0A" stroke="{OK}" stroke-width="1.1" stroke-dasharray="5 4"/>')
d.t(676, 118, "런타임 번들 (실행 · 이미지 바깥)", 12, OK, KR, "start", 600)

# 엔티티 1: index.json
entity(
    d, 40, 132, 204, 88,
    "ENTRY · index.json",
    [
        ("# mediaType (index)", INK),
        ("→ manifests[].digest", INFO),
    ],
    INFO,
)

# 엔티티 2: manifest (focal)
entity(
    d, 40, 272, 204, 128,
    "TOC · manifest",
    [
        ("# digest (sha256:...)", INK),
        ("→ config.digest", WARN),
        ("→ layers[].digest", INFO),
    ],
    ACC,
    focal=True,
)

# 엔티티 3: config (이미지 설정)
entity(
    d, 328, 132, 260, 168,
    "CONFIG · config",
    [
        ("# digest (blobs/sha256/)", INK),
        ("Env · Cmd · User · Expose", MUTED),
        ("history[] (created_by)", MUTED),
        ("rootfs.diff_ids[]", MUTED),
        ("docker image inspect 대상", WARN),
    ],
    WARN,
)

# 엔티티 4: layers[] (L1~L3 통일)
entity(
    d, 328, 324, 260, 160,
    "LAYERS · blobs/sha256/",
    [
        ("# digest (변경분 tar · 불변)", MUTED),
        ("L3  RUN ...", INK),
        ("L2  COPY app /app", INK),
        ("L1  FROM alpine (bin/·etc/)", INK),
    ],
    INFO,
)

# 바깥 입력: 실행 시점 덮어쓰기
d.tone(676, 132, 204, 60, OK, 6, "14", 1.1)
d.t(688, 156, "실행 시점 덮어쓰기", 12, OK, KR, "start", 600)
d.t(688, 178, "docker run -e · Pod env", 12, INK, MONO, "start")

# 엔티티 5: 번들 config.json
entity(
    d, 676, 248, 204, 112,
    "BUNDLE · config.json",
    [
        ("최종 env · args (덮어씀)", INK),
        ("linux.namespaces", MUTED),
        ("linux.resources", MUTED),
    ],
    OK,
)

# 엔티티 6: 번들 rootfs/
entity(
    d, 676, 388, 204, 96,
    "BUNDLE · rootfs/",
    [
        ("L1~L3 병합 해제 트리", INK),
        ("runc 실행 루트 (/)", MUTED),
    ],
    OK,
)

# 관계 1: index.json (1) → manifest (1..*)
d.arrow([(140, 224), (140, 268)], INFO, "info", 1.4)
d.t(126, 238, "1", 12, MUTED, MONO, "end")
d.t(126, 264, "1..*", 12, MUTED, MONO, "end")
d.t(152, 250, "해시 참조", 12, INFO, KR, "start", 600)

# 관계 2: manifest (1) → config (1)
d.arrow([(248, 284), (324, 284)], WARN, "warn", 1.4)
d.t(256, 272, "1", 12, MUTED, MONO, "start")
d.t(316, 272, "1", 12, MUTED, MONO, "end")
d.t(286, 304, "config", 12, WARN, MONO, "middle", 600)

# 관계 3: manifest (1) → layers[] (1..*)
d.arrow([(248, 364), (324, 364)], INFO, "info", 1.4)
d.t(256, 352, "1", 12, MUTED, MONO, "start")
d.t(316, 352, "1..*", 12, MUTED, MONO, "end")
d.t(286, 384, "layers", 12, INFO, MONO, "middle", 600)

# 경계 1: config → 바깥 config.json (점선 변환)
d.arrow([(592, 276), (672, 276)], OK, "ok", 1.4, dash="5 4")
d.t(632, 264, "변환", 12, OK, KR, "middle", 600)

# 경계 2: 실행 시점 덮어쓰기 → config.json
d.arrow([(776, 196), (776, 244)], OK, "ok", 1.4)
d.t(788, 224, "덮어쓰기", 12, OK, KR, "start", 600)

# 경계 3: layers[] → 바깥 rootfs/ (점선 해제)
d.arrow([(592, 436), (672, 436)], OK, "ok", 1.4, dash="5 4")
d.t(632, 424, "해제", 12, OK, KR, "middle", 600)

d.legend(520, [("목차 허브 (핵심)", ACC), ("아카이브·레이어", INFO), ("이미지 설정", WARN), ("바깥 런타임 번들", OK)])
d.save(str(ASSETS / "06-01.image-anatomy.svg"))
print("ok 06-01 image-anatomy")
