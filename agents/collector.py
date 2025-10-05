import json
import re
import asyncio
from typing import Optional

import httpx # requests와 비슷한데, 비동기 요청까지 지원하는 라이브러리
import feedparser
import trafilatura
from bs4 import BeautifulSoup
from utils import convert_gmt_to_kst
from state import NewsState

# 1. 구글 뉴스 API 관련 상수 정의
GOOGLE_NEWS_BASE_URL = "https://news.google.com"
GOOGLE_NEWS_API_URL = f"{GOOGLE_NEWS_BASE_URL}/_/DotsSplashUi/data/batchexecute"
KOREA_PARAMS = "&hl=ko&gl=KR&ceid=KR:ko"

class RSSCollectorAgent:
    """RSS 피드를 수집하는 에이전트"""

    def __init__(self):
        self.name = "RSS Collector"
        # 2. 한국 구글 뉴스 RSS 피드 URL 구성
        self.rss_url = f"{GOOGLE_NEWS_BASE_URL}/rss?{KOREA_PARAMS[1:]}"
        self.feed = None
    
    def load_feed(self) -> None:
        """RSS 피드를 로드합니다"""
        # 3. feedparser를 사용하여 RSS XML 파싱
        self.feed = feedparser.parse(self.rss_url)

    @staticmethod # cls, instance attr 모두 접근 불가. ClassName.method(), instance.method()로 사용 가능
    def extract_chosun_content(html_content):
        """조선일보 기사 내용을 특별 처리합니다.
        다른 페이지는 텍스트로 이루어져있어 trafilatura로 처리가 가능한데,
        조선일보 페이지는 react 기반의 Fusion 프레임워크로 이루어져 있기 때문"""
        # 4. 조선일보는 Fusion.globalContent에서 기사 추출
        pattern = r"Fusion\.globalContent\s*=\s*({.*?});"
        match = re.search(pattern, html_content, re.DOTALL)

        if match:
            try:
                content_data = json.loads(match.group(1)) # 첫번째 매칭 그룹을 반환
                texts = []
                # 5. content_elements 배열에서 텍스트 타입 요소만 추출
                if "content_elements" in content_data:
                    for element in content_data["content_elements"]:
                        if element.get("type") == "text" and "content" in element:
                            texts.append(element["content"])
                return "\n\n".join(texts)
            except json.JSONDecodeError:
                pass
        return ""
    
    async def extract_article_url(self, google_news_url: str) -> Optional[str]:
        """
        Stack Overflow 솔루션 활용
        참조: https://stackoverflow.com/questions/79388897/how-to-scrape-google-rssfeed-links/79388987#79388987
        Google News는 JavaScript를 사용하여 페이지를 리다이렉션 시키므로 내부 API를 직접 호출하여 우회.
        이 방법 외에 playwright나 selenium을 사용할 수도 있음.
        """
        async with httpx.AsyncClient() as client:
            try:
                # 7. 구글 뉴스 페이지에서 c-wiz 컴포넌트 데이터 추출
                response = await client.get(google_news_url)
                soup = BeautifulSoup(response.text, "html.parser")

                # c-wiz 태그에서 데이터 추출
                data_element = soup.select_one("c-wiz[data-p]")
                if not data_element:
                    return None
                
                # 8. 구글 내부 API 호출을 위한 페이로드 구성
                raw_data = data_element.get("data-p")
                json_data = json.loads(raw_data.replace("%.@.", '["garturlreq",'))
                payload = {
                    "f.req": json.dumps(
                        [
                            [
                                [
                                    "Fbv4je",
                                    json.dumps(json_data[:-6] + json_data[-2:]),
                                    "null",
                                    "generic",
                                ]
                            ]
                        ]
                    )
                }

                headers = {
                    "content-type": "application/x-www-form-urlencoded;charset=UTF-8",
                    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                }

                # 9. Google 내부 API 호출하여 실제 기사 URL 추출
                api_response = await client.post(
                    GOOGLE_NEWS_API_URL, headers=headers, data=payload
                )
                cleaned_response = api_response.text.replace(")]}'", "")
                response_data = json.loads(cleaned_response)
                article_url = json.loads(response_data[0][2])[1]
                return article_url
            except Exception:
                return None
    
    async def parse_entry(self, entry) -> dict[str, Optional[str]]:
        """RSS 피드 항목을 파싱"""
        # 10. 구글 뉴스 URL에 한국 파라미터 추가
        google_news_url = entry.link + KOREA_PARAMS

        # 11. 실제 기사 URL 추출 및 내용 수집
        original_url = await self.extract_article_url(google_news_url)
        content = ""

        if original_url:
            # 12. trafilatura를 사용하여 웹페이지 다운
            downloaded = trafilatura.fetch_url(original_url)

            if downloaded:
                if "chosun.com" in original_url:
                    # 13. 조선일보는 특별한 파싱 로직 적용
                    content = self.extract_chosun_content(downloaded)
                else:
                    # 14. trafilatura로 일반 기사 추출(한국어 최적화)
                    content = trafilatura.extract(
                        downloaded,
                        include_comments=False, # 댓글 제외
                        include_images=False, # 이미지 제외
                        include_links=False, # 링크 제외
                        target_language="ko", # 한국어 최적화
                    )
        return {
            "title": entry.title,
            "published_kst": convert_gmt_to_kst(entry.published),
            "source": entry.source.get("title", "Unknown"),
            "google_news_url": google_news_url,
            "original_url": original_url,
            "content": content or "",
        }
    
    async def collect_rss(self, state: NewsState) -> NewsState:
        """RSS 피드를 수집하고 상태를 업데이트"""
        print("---RSS 피드 수집 시작---")
        try:
            if not self.feed:
                self.load_feed()
            
            # 15. 비동기로 모든 엔트리 동시 처리 (성능 최적화)
            tasks = [self.parse_entry(entry) for entry in self.feed.entries]
            raw_news = await asyncio.gather(*tasks) # *는 tasks 리스트를 풀어서 인자 전달

            # 16. 수집된 뉴스를 상태 객체에 저장
            state.raw_news = raw_news
            print(f"총 {len(raw_news)}개의 뉴스 기사 수집 완료")

        except Exception as e:
            print(f"RSS 피드 수집 중 오류 발생: {e}")
            state.error_log.append(f"RSSCollectorAgent: {str(e)}")

        return state