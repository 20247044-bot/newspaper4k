"""
newspaper/noise_filter.py

뉴스 본문에서 광고·노이즈 텍스트를 제거하는 후처리 모듈.
Article.parse()가 추출한 self.text 에 적용한다.

제거 대상
  1) 기자 이메일, 바이라인        예) 홍길동 기자 hong@yna.co.kr
  2) 사진 캡션                    예) [사진=연합뉴스], (사진 제공=OO시)
  3) 저작권·재배포 금지 꼬리말    예) <저작권자 ⓒ OO일보, 무단전재 및 재배포 금지>
  4) 광고·구독·제보 유도 문구     예) ▶ 네이버에서 OO일보 구독하기, 제보는 카카오톡 okjebo
  5) 관련기사 링크 목록           예) ▶ 관련기사, [관련기사]
"""

import re
from typing import Iterable, List, Optional

# ---------------------------------------------------------------------------
# 1. 줄 안에서 지우는 패턴 (문장은 살리고 해당 부분만 제거)
# ---------------------------------------------------------------------------
INLINE_PATTERNS: List[re.Pattern] = [
    # 이메일 주소
    re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    # 사진/자료/그래픽 출처 표기: [사진=연합뉴스] (사진 제공=OO) [그래픽=OO]
    re.compile(r"[\[(（【]\s*(사진|자료|그래픽|영상|출처|제공)[^\])）】]{0,40}[\])）】]"),
    # 통신사 리드: (서울=연합뉴스) 홍길동 기자 =
    re.compile(r"^\s*\([^)]{1,15}=[^)]{1,15}\)\s*([가-힣]{2,4}\s*(기자|특파원)\s*=)?"),
    # 줄 맨 앞 바이라인: "홍길동 기자 = " (본문 속 '외신 기자' 같은 표현은 건드리지 않음)
    re.compile(r"^\s*[가-힣]{2,4}\s*(기자|특파원)\s*=\s*"),
]

# ---------------------------------------------------------------------------
# 2. 줄 전체를 버리는 패턴 (광고·홍보성 줄)
# ---------------------------------------------------------------------------
LINE_PATTERNS: List[re.Pattern] = [
    re.compile(r"^\s*[▶►▷☞※■●◆]"),                      # 기호로 시작하는 링크/홍보 줄
    re.compile(r"구독\s*(하기|하세요|신청)"),
    re.compile(r"제보\s*(는|하기)|카카오톡\s*\S*제보"),
    re.compile(r"(관련\s*기사|추천\s*기사|많이\s*본\s*뉴스|함께\s*보면)"),
    re.compile(r"(광고|AD|Advertisement|Sponsored)\s*$", re.IGNORECASE),
    re.compile(r"^\s*(사진|캡처)\s*[=:]"),
    # 이름+기자만 있는 짧은 줄: "홍길동 기자", "홍길동 기자 hong@..."
    re.compile(r"^\s*([가-힣]{2,4}\s*(기자|특파원)\s*,?\s*)+([\w.+-]+@[\w.-]+)?\s*$"),
    # 사진 태그가 붙은 짧은 줄 = 캡션 줄 전체
    re.compile(r"^.{0,80}[\[(（【]\s*(사진|자료|그래픽)\s*[=:제][^\])）】]{0,40}[\])）】].{0,80}$"),
]

# ---------------------------------------------------------------------------
# 3. 이 문구가 나오면 그 줄부터 끝까지 잘라냄 (기사 꼬리말)
# ---------------------------------------------------------------------------
FOOTER_PATTERNS: List[re.Pattern] = [
    re.compile(r"무단\s*(전재|복제).{0,10}(재배포|금지)"),
    re.compile(r"(저작권자|Copyright|ⓒ|©)", re.IGNORECASE),
    re.compile(r"All rights reserved", re.IGNORECASE),
]


def _is_footer(line: str) -> bool:
    return any(p.search(line) for p in FOOTER_PATTERNS)


def _is_noise_line(line: str) -> bool:
    return any(p.search(line) for p in LINE_PATTERNS)


def _strip_inline(line: str) -> str:
    for p in INLINE_PATTERNS:
        line = p.sub("", line)
    return re.sub(r"\s{2,}", " ", line).strip(" =")


def clean_text(text: str, extra_line_patterns: Optional[Iterable[str]] = None) -> str:
    """기사 본문 문자열을 받아 노이즈를 제거한 문자열을 돌려준다.

    extra_line_patterns: 언론사별로 더 지우고 싶은 줄 패턴(정규식 문자열)
    """
    if not text:
        return text

    line_patterns = list(LINE_PATTERNS)
    if extra_line_patterns:
        line_patterns += [re.compile(p) for p in extra_line_patterns]

    cleaned: List[str] = []
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            cleaned.append("")
            continue
        if _is_footer(line):
            break                      # 꼬리말 이후는 모두 버림
        if any(p.search(line) for p in line_patterns):
            continue
        line = _strip_inline(line)
        if len(line) >= 2:
            cleaned.append(line)

    # 빈 줄이 여러 개 이어지면 하나로
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned))
    return result.strip()


def noise_ratio(before: str, after: str) -> float:
    """제거된 글자 비율(%) — 보고서에 전/후 비교 수치로 쓰기 좋음."""
    if not before:
        return 0.0
    return round((1 - len(after) / len(before)) * 100, 1)


# ---------------------------------------------------------------------------
# 단독 실행 시 예시
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    sample = """(서울=연합뉴스) 홍길동 기자 = 정부가 내년 예산안을 확정했다.
[사진=연합뉴스] 기획재정부 청사 전경.
이번 예산은 전년 대비 3.2% 증가한 규모다.
▶ 관련기사: 내년 경제전망 발표
제보는 카카오톡 okjebo
hong@yna.co.kr
<저작권자(c) 연합뉴스, 무단 전재-재배포 금지>
▶ 네이버에서 연합뉴스를 구독하세요!"""

    out = clean_text(sample)
    print("=== 정제 전 ===\n" + sample)
    print("\n=== 정제 후 ===\n" + out)
    print(f"\n제거율: {noise_ratio(sample, out)}%")
