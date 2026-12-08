import newspaper

MAIN_URL = "https://www.yna.co.kr/"
ARTICLE_PATTERN = "/view/AKR"   # 연합뉴스 기사 주소에만 들어있는 글자
N = 3

site = newspaper.build(MAIN_URL, memoize_articles=False)
print(f"수집된 링크 수: {len(site.articles)}")

articles = [a for a in site.articles if ARTICLE_PATTERN in a.url]
print(f"그중 실제 기사 링크 수: {len(articles)}")

count = 0
for a in articles[:15]:
    if count >= N:
        break
    print("확인 중:", a.url)
    try:
        a.config.clean_noise = False
        a.download()
        a.parse()
    except Exception as e:
        print("  실패:", e)
        continue

    before = a.text
    a.config.clean_noise = True
    a.parse()
    after = a.text

    count += 1
    print(f"\n########## [{count}] {a.title}\n{a.url}")
    print("\n===== 정제 전 =====\n" + before)
    print("\n===== 정제 후 =====\n" + after)