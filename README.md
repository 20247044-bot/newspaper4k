📰 newspaper4k 본문 노이즈 제거 개선 (기말 프로젝트)
> 20247044 양현빈
> 원본 저장소: [AndyTheFactory/newspaper4k](https://github.com/AndyTheFactory/newspaper4k) (다운로드: `git clone https://github.com/AndyTheFactory/newspaper4k.git`)
1. 프로젝트 소개
newspaper4k는 뉴스 사이트에서 기사의 제목, 본문, 작성자 등을 자동으로 추출하는 파이썬 라이브러리입니다.
이 저장소는 원본을 Fork 하여, 추출된 본문에 섞여 있는 노이즈 텍스트를 자동으로 제거하는 기능을 추가했습니다.
2. 기존 문제점
원본은 HTML 태그(class/id) 기준으로 메뉴·광고 영역은 걸러내지만,
본문 문단 안에 글자로 들어간 부가 정보는 그대로 남습니다. (연합뉴스 기사로 확인)
맨 앞: `(베를린=연합뉴스) 김계연 특파원 = ...` (지역·언론사·기자명)
맨 끝: `dada@yna.co.kr` (기자 이메일)
3. 개선 내용
파일내용
`newspaper/noise_filter.py` (신규)	정규표현식 기반 노이즈 제거 모듈
`newspaper/article.py` (수정)	`parse()`에서 본문 추출 직후 `noise_filter.clean_text()` 적용
`compare.py` (신규)	언론사 메인 페이지에서 기사를 수집해 정제 전/후를 비교 출력
제거 대상
통신사 리드: `(서울=연합뉴스) 홍길동 기자 =`
기자 이메일, 이름+기자만 있는 줄
사진 출처: `[사진=연합뉴스]`
저작권 꼬리말: `무단전재 및 재배포 금지`, `ⓒ`, `Copyright` (이후 내용 모두 제거)
홍보 문구: `▶ 관련기사`, `구독하기`, `제보는 카카오톡`
본문 중간의 일반 표현(예: "외신 기자 간담회")은 지우지 않도록 줄 맨 앞·짧은 줄에만 적용했습니다.
`article.config.clean_noise = False`로 설정하면 기능을 끌 수 있습니다.
4. 결과 예시
정제 전
```
(베를린=연합뉴스) 김계연 특파원 = 독일대안당(AfD)이 극우 성향 정당으로는 ... 집권에 성공했다.
...
dada@yna.co.kr
```
정제 후
```
독일대안당(AfD)이 극우 성향 정당으로는 ... 집권에 성공했다.
...
```
5. 실행 방법
```bash
git clone https://github.com/20247044-bot/newspaper4k.git
cd newspaper4k
python -m venv venv
venv\Scripts\activate
pip install -e ".[nlp]"
python compare.py
```
---
아래는 원본 프로젝트의 README입니다.# Newspaper4k: Article Scraping & Curation, a continuation of the beloved newspaper3k by codelucas
[![PyPI version](https://badge.fury.io/py/newspaper4k.svg)](https://badge.fury.io/py/newspaper4k)
![Build status](https://github.com/AndyTheFactory/newspaper4k/actions/workflows/pipeline.yml/badge.svg)
[![Coverage status](https://coveralls.io/repos/github/AndyTheFactory/newspaper4k/badge.svg?branch=master)](https://coveralls.io/github/AndyTheFactory/newspaper4k)
[![Documentation Status](https://readthedocs.org/projects/newspaper4k/badge/?version=latest)](https://newspaper4k.readthedocs.io/en/latest/)

Newspaper4k Project grew from a fork of the well known newspaper3k  by [codelucas](https://github.com/codelucas/newspaper) which was not updated since September 2020. The initial goal of this fork was to keep the project alive and to add new features and fix bugs. As of version 0.9.3 there are many new features and improvements that make Newspaper4k a great tool for article scraping and curation. To make the migration to Newspaper4k easier, all the classes and methods from the original project were kept and the new features were added on top of them. All API calls from  the original project still work as expected, such that for users familiar with newspaper3k you will feel right at home with Newspaper4k.

At the moment of the fork, in the original project were over 400 open issues, which I have duplicated, and as of v 0.9.3 only about 180 issues still need to be verified (many are already fixed, but it's pretty cumbersome to check - [hint hint ... anyone contributing?](https://github.com/AndyTheFactory/newspaper4k/discussions/606)). If you have any issues or feature requests please open an issue here.

| <!-- -->    | <!-- -->    |
|-------------|-------------|
| **Experimental ChatGPT helper bot for Newspaper4k:**         | [![ChatGPT helper](docs/user_guide/assets/chatgpt_chat200x75.png)](https://chat.openai.com/g/g-OxSqyKAhi-newspaper-4k-gpt)|



## Python compatibility
    - Python 3.10+ minimum

# Quick start

``` bash
pip install newspaper4k
```

## Using the CLI

You can start directly from the command line, using the included CLI:
``` bash
python -m newspaper --url="https://edition.cnn.com/2023/11/17/success/job-seekers-use-ai/index.html" --language=en --output-format=json --output-file=article.json

```
More information about the CLI can be found in the [CLI documentation](https://newspaper4k.readthedocs.io/en/latest/user_guide/cli_reference.html).

![cli demo](docs/_static/recording-cli.gif)



## Using the Python API

Alternatively, you can use Newspaper4k in Python:

### Processing one article / url at a time

``` python
import newspaper

article = newspaper.article('https://edition.cnn.com/2023/10/29/sport/nfl-week-8-how-to-watch-spt-intl/index.html')

print(article.authors)
# ['Hannah Brewitt']

print(article.publish_date)
# 2023-10-29 09:00:15.717000+00:00

print(article.text)
# New England Patriots head coach Bill Belichick, right, embraces Buffalo Bills head coach Sean McDermott ...

print(article.top_image)
# https://media.cnn.com/api/v1/images/stellar/prod/231015223702-06-nfl-season-gallery-1015.jpg?c=16x9&q=w_800,c_fill

print(article.movies)
# []

article.nlp()
print(article.keywords)
# ['patrick', 'mahomes', 'history', 'nfl', 'week', 'broncos', 'denver', 'p', 'm', '00', 'pittsburgh',...]


print(article.summary)
# Kevin Sabitus/Getty Images Denver Broncos running back Javonte Williams evades Green Bay Packers safety Darnell Savage, bottom.
# Kathryn Riley/Getty Images Kansas City Chiefs quarterback Patrick Mahomes calls a play during the Chiefs' 19-8 Thursday Night Football win over the Denver Broncos on October 12.
# Paul Sancya/AP New York Jets running back Breece Hall carries the ball during a game against the Denver Broncos.
# The Broncos have not beaten the Chiefs since 2015, and have never beaten Chiefs quarterback Patrick Mahomes.
# Australia: NFL+, ESPN, 7Plus Brazil: NFL+, ESPN Canada: NFL+, CTV, TSN, RDS Germany: NFL+, ProSieben MAXX, DAZN Mexico: NFL+, TUDN, ESPN, Fox Sports, Sky Sports UK: NFL+, Sky Sports, ITV, Channel 5 US: NFL+, CBS, NBC, FOX, ESPN, Amazon Prime

```

![source demo](docs/_static/recording-python.gif)

## Parsing and scraping whole News Sources (websites) using the Source Class

This way you can build a Source object from a newspaper websites. This class will allow you to get all the articles and categories on the website. When you build the source, articles are not yet downloaded. The `build()` call will  parse front page, will detect category links (if possible), get any RSS feeds published by the news site, and will create a list of article links.
You need to call `download_articles()` to download the articles, but note that it can take a significant time.

`download_articles()` will download the articles in a multithreaded fashion using `ThreadPoolExecutor` from the `concurrent` package. The number of concurrent threads can be configured in `Configuration`.`number_threads` or passed as an argument to `build()`.


``` python
import newspaper

cnn_paper = newspaper.build('http://cnn.com', number_threads=3)
print(cnn_paper.category_urls())

# ['https://cnn.com', 'https://money.cnn.com', 'https://arabic.cnn.com',
# 'https://cnnespanol.cnn.com', 'http://edition.cnn.com',
# 'https://edition.cnn.com', 'https://us.cnn.com', 'https://www.cnn.com']

article_urls = [article.url for article in cnn_paper.articles]
print(article_urls[:3])
# ['https://arabic.cnn.com/middle-east/article/2023/10/30/number-of-hostages-held-in-gaza-now-up-to-239-idf-spokesperson',
# 'https://arabic.cnn.com/middle-east/video/2023/10/30/v146619-sotu-sullivan-hostage-negotiations',
# 'https://arabic.cnn.com/middle-east/article/2023/10/29/norwegian-pm-israel-gaza']


article = cnn_paper.articles[0]
article.download()
article.parse()

print(article.title)
# المتحدث باسم الجيش الإسرائيلي: عدد الرهائن المحتجزين في غزة يصل إلى

```
Or if you want to get bulk articles from the website (have in mind that this could take a long time and could get your IP blocked by the newssite):

``` python
import newspaper

cnn_source = newspaper.build('http://cnn.com', number_threads=3)

print(len(newspaper.article_urls))

articles = source.download_articles()

print(len(articles))

print(articles[0].title)
```



## As of version 0.9.3, Newspaper4k supports Google News as a special Source object

First, make sure you have the `google` extra installed, since we rely on the [Gnews package](https://github.com/ranahaani/GNews/) to get the articles from Google News. You can install it using pip like this:

``` bash
pip install newspaper4k[gnews]
```

Then you can use the `GoogleNews` class to get articles from Google News:
``` python
from newspaper.google_news import GoogleNewsSource

source = GoogleNewsSource(
    country="US",
    period="7d",
    max_results=10,
)

source.build(top_news=True)

print(source.article_urls())
# ['https://www.cnn.com/2024/03/18/politics/trump-464-million-dollar-bond/index.html', 'https://www.cnn.com/2024/03/18/politics/supreme-court-new-york-nra/index.html', ...
source.download_articles()
```


## Multilanguage features

Newspaper can extract and detect languages *seamlessly* based on the article meta tags. Additionally, you can specify the language for the website / article.  If no language is specified, Newspaper will attempt to auto detect a language from the available meta data. The fallback language is English.

Language detection is crucial for accurate article extraction. If the wrong language is detected or provided, chances are that no article text will be returned. Before parsing, check that your language is supported by our package.

``` python
from newspaper import Article

article = Article('https://www.bbc.com/zhongwen/simp/chinese-news-67084358')
article.download()
article.parse()

print(article.title)
# 晶片大战：台湾厂商助攻华为突破美国封锁？

if article.config.use_meta_language:
  # If we use the autodetected language, this config attribute will be true
  print(article.meta_lang)
else:
  print(article.config.language)

# zh
```

# Docs

Check out [The Docs](https://newspaper4k.readthedocs.io) for full and
detailed guides using newspaper.

# Features

-   Multi-threaded article download framework
-   Newspaper website category structure detection
-   News url identification
-   Google News integration
-   Text extraction from html
-   Top image extraction from html
-   All image extraction from html
-   Keyword building from the extracted text
-   Automatic article text summarization
-   Author extraction from text
-   Easy to use Command Line Interface (`python -m newspaper....`)
-   Output in various formats (json, csv, text)
-   Works in 80+ languages (English, Chinese, German, Arabic, \...) see [LANGUAGES.md](LANGUAGES.md) for the full list of supported languages.

# Evaluation

## Evaluation Results


Using the dataset from [ScrapingHub](https://github.com/scrapinghub/article-extraction-benchmark) I created an [evaluator script](evaluation/evaluate.py) that compares the performance of newspaper against it's previous versions. This way we can see how newspaper updates improve or worsen the performance of the library.

<h3 align="center">Scraperhub Article Extraction Benchmark</h3>

| Version            | Corpus BLEU Score | Corpus Precision Score | Corpus Recall Score | Corpus F1 Score |
|--------------------|-------------------|------------------------|---------------------|-----------------|
| Newspaper3k 0.2.8  | 0.8660            | 0.9128                 | 0.9071              | 0.9100          |
| Newspaper4k 0.9.0  | 0.9212            | 0.8992                 | 0.9336              | 0.9161          |
| Newspaper4k 0.9.1  | 0.9224            | 0.8895                 | 0.9242              | 0.9065          |
| Newspaper4k 0.9.2  | 0.9426            | 0.9070                 | 0.9087              | 0.9078          |
| Newspaper4k 0.9.3  | 0.9531            | 0.9585                 | 0.9339              | 0.9460          |
| Newspaper4k 0.9.4  | 0.9531            | 0.9585                 | 0.9339              | 0.9460          |
| Newspaper4k 0.9.5  | 0.9531            | 0.9585                 | 0.9339              | 0.9460          |
| Newspaper4k 0.9.6  | 0.9531            | 0.9585                 | 0.9339              | 0.9460          |

Precision, Recall and F1 are computed using overlap of shingles with n-grams of size 4. The corpus BLEU score is computed using the [nltk's bleu_score](https://www.nltk.org/api/nltk.translate.bleu).

We also use our own, newly created dataset, the [Newspaper Article Extraction Benchmark](https://github.com/AndyTheFactory/article-extraction-dataset) (NAEB) which is a collection of over 400 articles from 200 different news sources to evaluate the performance of the library.

<h3 align="center">Newspaper Article Extraction Benchmark</h3>

| Version            | Corpus BLEU Score | Corpus Precision Score | Corpus Recall Score | Corpus F1 Score |
|--------------------|-------------------|------------------------|---------------------|-----------------|
| Newspaper3k 0.2.8  | 0.8445            | 0.8760                 | 0.8556              | 0.8657          |
| Newspaper4k 0.9.0  | 0.8357            | 0.8547                 | 0.8909              | 0.8724          |
| Newspaper4k 0.9.1  | 0.8373            | 0.8505                 | 0.8867              | 0.8682          |
| Newspaper4k 0.9.2  | 0.8422            | 0.8888                 | 0.9240              | 0.9061          |
| Newspaper4k 0.9.3  | 0.8695            | 0.9140                 | 0.8921              | 0.9029          |
| Newspaper4k 0.9.4  | 0.8689            | 0.9140                 | 0.8921              | 0.9029          |
| Newspaper4k 0.9.5  | 0.8689            | 0.9140                 | 0.8921              | 0.9029          |
| Newspaper4k 0.9.6  | 0.8696            | 0.9136                 | 0.8898              | 0.9015          |


## Requirements and dependencies

The package has two kinds of requirements:

- System libraries (needed for `lxml` and image support)
- Python package dependencies (installed via `pip` or a pinned `requirements.txt`)

System packages (common)

- **Pillow**: `libjpeg-dev`, `zlib1g-dev`, `libpng-dev` (or `libpng12-dev` on older systems)
- **lxml**: `libxml2-dev`, `libxslt1-dev`
- Python development headers: `python3-dev`

Debian / Ubuntu (install prerequisites):

        sudo apt-get install python3 python3-dev python3-pip libxml2-dev libxslt1-dev libjpeg-dev zlib1g-dev libpng-dev

macOS (Homebrew):

        brew install libxml2 libxslt
        brew install libtiff libjpeg webp little-cms2

Installing the package (pip)

Basic install:

        pip install newspaper4k

Optional extras

Newspaper4k exposes several optional extras that enable additional features:

- `gnews` — Google News integration (`gnews` package)
- `nlp` — NLP helpers (e.g. `nltk`)
- `cloudflare` — `cloudscraper` for Cloudflare-protected sites
- `zh`, `th`, `ja`, `bn`, `hi`,`np`, `ta` - language-specific NLP support (e.g. `jieba` for Chinese)
- `all` — a convenience extra that installs many language and helper packages

Examples:

        pip install newspaper4k[gnews]
        pip install "newspaper4k[gnews,nlp]"
        pip install newspaper4k[all]

Use whichever extras you need; extras can be combined as shown above.

Install using `uv` (recommended for reproducible, pinned installs)

`uv` can generate a pinned `requirements.txt` from `pyproject.toml` which is
handy for deployments or for reproducible installs.

1. Install `uv` (if you don't have it):

        pip install uv

2. add the newspaper4k package to your project using `uv add` (you must be in a project directory with a `pyproject.toml` file):

        uv add newspaper4k

or if you want to include extras:

        uv add --all-groups newspaper4k
or
        uv add --group gnews newspaper4k

Notes

- If you encounter problems with `libpng12-dev`, try `libpng-dev` instead.
- The optional extras are declared in `pyproject.toml` under
  `[project.optional-dependencies]` (for example `gnews`, `nlp`, `cloudflare`, `all`).


# Contributing

see [CONTRIBUTING.md](CONTRIBUTING.md)

# LICENSE

Authored and maintained by [Andrei Paraschiv](https://github.com/AndyTheFactory).

Newspaper was originally developed by Lucas Ou-Yang ([codelucas](https://codelucas.com/)), the original repository can be found [here](https://github.com/codelucas/newspaper). Newspaper is licensed under the MIT license.

# Credits
Thanks to Lucas Ou-Yang for creating the original Newspaper3k project and to all contributors of the original project.
