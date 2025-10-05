from typing import Annotated, Any
from pydantic import BaseModel, ConfigDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class NewsState(BaseModel):
    """뉴스 처리 상태를 관리하는 데이터 모델"""
    # 1. Pydantic이 모르는 타입을 허용 (arbitrary_types_allowed 인자)
    model_config = ConfigDict(arbitrary_types_allowed=True)
    # 2. 대화의 히스토리 저장을 위한 필드
    # add_messages라는 리듀서의 역할: 랭그래프 노드에 새로운 값이 return되면 일반적으로는 덮어쓰지만, 
    # 리듀서가 동작함으로써 기존 메시지에 append 해준다.
    messages: Annotated[list[BaseModel], add_messages] = [] 
    raw_news: list[dict[str,Any]] = [] # 3. RSS 피드에서 수집한 뉴스 데이터 저장
    summarized_news: list[dict[str, Any]] = [] # 4. AI가 요약한 뉴스 데이터 저장
    # 5. 카테고리별 뉴스 저장
    categorized_news: dict[str, list[dict[str,Any]]] = {}
    final_report: str = "" # 6. 리포트를 문자열로 저장
    error_log: list[str] = [] # 7. 에러를 기록
