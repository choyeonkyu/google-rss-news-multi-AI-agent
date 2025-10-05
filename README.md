# Google RSS News AI Multi-Agent System  
**RSS 수집 → AI 요약 → 카테고리 분류 → 리포트 생성**

> 구글 뉴스 RSS 데이터를 자동으로 수집하고, LLM 기반 에이전트들이 뉴스를 요약·분류하여  
> 일일 리포트를 생성하는 **AI 멀티에이전트 뉴스 요약 시스템**입니다.

---

## 🚀 프로젝트 개요

이 프로젝트는 **Google News RSS 피드**를 자동으로 수집하고,  
AI 에이전트들이 다음과 같은 순서로 뉴스를 처리합니다:

1. 📰 **RSS 수집 (Collector Agent)**  
   - `feedparser`와 `trafilatura`를 이용해 뉴스 피드를 파싱하고  
     원문 텍스트를 자동으로 추출합니다.

2. ✍️ **AI 요약 (Summarizer Agent)**  
   - LLM을 활용해 기사 내용을 간결하고 자연스럽게 요약합니다.  
   - `LangChain` + `LangGraph` 기반으로 요약 워크플로우를 구성합니다.

3. 🗂 **카테고리 분류 (Organizer Agent)**  
   - 요약된 기사 제목과 내용을 기반으로 자동 카테고리 분류 수행  
   - 정치 / 경제 / 사회 / IT / 스포츠 / 연예 등 주요 섹션별 정리

4. 📊 **리포트 생성 (Report Generator Agent)**  
   - 각 카테고리별 주요 뉴스를 마크다운 형식으로 정리  
   - 뉴스 통계(카테고리별 비율, 처리된 뉴스 수) 포함  
   - 최종 보고서 자동 생성 및 로그 출력

---

## 🏗 시스템 아키텍처

```mermaid
graph LR
    A[Google News RSS] -->|feedparser| B[Collector Agent]
    B -->|원문 텍스트| C[Summarizer Agent]
    C -->|AI 요약 결과| D[Organizer Agent]
    D -->|카테고리별 분류| E[Report Generator Agent]
    E -->|Markdown Report| F[📄 최종 리포트 출력]
````

---

## 의존성

| 라이브러리              | 용도                              |
| ------------------ | ------------------------------- |
| **feedparser**     | RSS/Atom 뉴스 피드 데이터 파싱           |
| **trafilatura**    | 뉴스 원문 텍스트 추출 (웹 스크래핑 특화)        |
| **py3langid**      | 한국어 텍스트 감지 (trafilatura와 함께 사용) |
| **beautifulsoup4** | HTML, XML 파싱                    |
| **pydantic**       | 상태 데이터 유효성 검증                   |
| **langchain_core** | LLM 프롬프트/메시지 관리                 |
| **langgraph**      | 워크플로우 구성 및 상태 관리                |
| **python-dotenv**  | 환경 변수 관리                        |

설치 명령어

```bash
pip install feedparser trafilatura py3langid beautifulsoup4 pydantic langchain_core langgraph python-dotenv
```

---

## 프로젝트 구조

```text
multi-news-agent/
├─ agents/
│  ├─ __init__.py
│  ├─ collector.py       # RSS 뉴스 수집 에이전트
│  ├─ summarizer.py      # AI 요약 에이전트
│  ├─ organizer.py       # 카테고리 분류 에이전트
│  └─ reporter.py        # 보고서 생성 에이전트
│
├─ config.py             # 프로젝트 설정 관리
├─ state.py              # LangGraph 상태 정의 (NewsState)
├─ utils.py              # 공통 유틸 함수 모음
├─ workflow.py           # 전체 뉴스 처리 워크플로우 정의
└─ main.py               # 프로젝트 실행 진입점
```

---

## ⚙️ 실행 방법

1. **환경 설정**

   ```bash
   python -m venv multi-news-agent
   multi-news-agent\Scripts\activate
   ```

2. **실행**

   ```bash
   python main.py
   ```

3. **결과 확인**

   * 콘솔에 에이전트별 진행 로그가 출력됩니다.
   * `outputs/news_report_<생성일시>`에 마크다운 형태의 최종 보고서가 생성됩니다.

---

## 샘플 출력 (요약)

```
# Google News 한국 뉴스 AI 요약 리포트

## 기본 정보
- 수집 시간: 2025년 10월 05일 15:30:12
- RSS 소스: Google News Korea
- 수집 뉴스: 120건
- 처리 완료: 115건

## 카테고리별 뉴스 분포
| 카테고리 | 뉴스 수 | 비율 |
|-----------|----------|------|
| 경제 | 35건 | 30.4% |
| 사회 | 28건 | 24.3% |
| IT/과학 | 22건 | 19.1% |
| 정치 | 18건 | 15.6% |
| 스포츠 | 12건 | 10.4% |
```

---

## 기술 포인트

* **LangGraph 기반 멀티 에이전트 오케스트레이션**
* **LLM 활용 뉴스 요약 및 카테고리 자동 분류**
* **비동기(async) 처리로 RSS 수집 및 텍스트 정제**
* **자동화된 보고서 생성 파이프라인**

---

## 향후 확장 계획

* [ ] 조선일보 外 요약 안되는 신문사 파악 및 예외 Case 처리
* [ ] crontab 활용 매일 지정된 시간에 뉴스 수집 및 요약
* [ ] outputs 폴더 內 요약 보고서 - 메일 전송 기능 개발

---

## 👨‍💻 Author

**조연규 (Data Engineer @ Samsung Electronics Logitech)**

---