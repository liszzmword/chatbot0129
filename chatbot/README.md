# 뉴스 요약 챗봇

키워드로 **구글 뉴스** 10건을 검색하고, **재미나이(Gemini) API**로 요약·대화하며, 검색 결과를 **저장**하는 웹 챗봇입니다.

## 기능

1. **뉴스 검색** – 키워드로 구글 뉴스 10건 수집
2. **AI 요약** – 수집한 뉴스를 재미나이(Gemini) API로 한 번에 요약
3. **뉴스와 대화** – 같은 뉴스 맥락으로 질문/답변 (Gemini API)
4. **저장** – 키워드와 수집한 뉴스(및 요약)를 자동 저장·조회

## 설치

```bash
cd chatbot
pip install -r requirements.txt
```

(웹 + Gemini만 사용할 경우 `pip install flask`만 있어도 됩니다. 뉴스 검색은 표준 라이브러리로 동작합니다.)

## API 키 (재미나이 / Gemini)

- 기본 API 키는 코드에 포함되어 있습니다.
- 다른 키를 쓰려면 환경변수로 지정하세요: `set GEMINI_API_KEY=your_key` (Windows) / `export GEMINI_API_KEY=your_key` (Mac/Linux)
- 키 발급: [Google AI Studio](https://aistudio.google.com/apikey)

## 실행

### 웹에서 사용 (권장)

```bash
python app.py
```

또는 `py app.py` 실행 후 브라우저에서 **http://127.0.0.1:5000** 에 접속합니다.

- **검색** → 키워드 입력 후 검색하면 뉴스 10건 + AI 요약 + 자동 저장
- **뉴스와 대화하기** → 같은 화면에서 질문 입력 후 전송
- **저장된 검색** 탭 → 과거 키워드·뉴스·요약 조회

### 터미널에서 사용

```bash
python news_bot.py
```

프롬프트에 키워드를 입력하면 구글 뉴스 10건이 출력됩니다. 종료는 `q` 또는 `quit`.

## 동작 방식

- **구글 뉴스 RSS**로 키워드별 최신 뉴스 10건 수집
- **Gemini API**로 전체 뉴스 요약 생성 및 뉴스 맥락 대화
- **저장**은 프로젝트 내 `data/saved_searches.json`에 키워드·뉴스·요약 저장

## 요구 사항

- Python 3.10+
- 인터넷 연결
- (웹) Flask, (요약/대화) Gemini API 키

## 라이선스

MIT
