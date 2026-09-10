"""
네이버 뉴스 검색 API
- NAVER_CLIENT_ID, NAVER_CLIENT_SECRET 환경변수 필요
- 한국 증시 관련 뉴스 수집 (Google News 보완)
- 본문 스크래핑 기능 포함
"""

from typing import Optional
from langchain_core.tools import tool
import json
import os
import re
import time
from bs4 import BeautifulSoup
import requests


import requests


def _scrape_article_content(url: str, max_retries: int = 2) -> Optional[str]:
    """
    뉴스 기사 본문 스크래핑 (베스트 에포트).
    
    Args:
        url: 기사 URL
        max_retries: 최대 재시도 횟수
    
    Returns:
        기사 본문 텍스트 또는 None
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                continue
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 네이버 뉴스 본문 추출 (newsct_article, article_body 등)
            article_body = None
            
            # 패턴 1: 네이버 뉴스 본문
            article_body = soup.find('article', id='dic_area')
            if not article_body:
                article_body = soup.find('div', {'id': 'articleBodyContents'})
            if not article_body:
                article_body = soup.find('div', {'class': 'newsct_article'})
            if not article_body:
                article_body = soup.find('div', {'id': 'newsct_article'})
            
            # 패턴 2: 일반 뉴스 사이트
            if not article_body:
                article_body = soup.find('div', class_=re.compile(r'article|content|body', re.I))
            
            if article_body:
                # 스크립트, 스타일 태그 제거
                for tag in article_body.find_all(['script', 'style', 'iframe', 'aside']):
                    tag.decompose()
                
                # 텍스트 추출 및 정리
                text = article_body.get_text(separator='\n', strip=True)
                
                # 빈 줄 제거 및 정리
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                text = '\n'.join(lines)
                
                # 최소 길이 체크 (너무 짧으면 실패)
                if len(text) > 100:
                    return text
            
            # 실패하면 재시도
            time.sleep(0.5)
            
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(0.5)
                continue
            return None
    
    return None


@tool
def get_naver_news(query: str = "증시", display: int = 20, sort: str = "date") -> str:
    """
    네이버 뉴스 검색 API로 한국 뉴스 수집.
    
    Args:
        query: 검색어 (기본: "증시")
        display: 결과 개수 (최대 100, 기본 20)
        sort: 정렬 방식 (date: 최신순, sim: 관련도순)
    
    Returns:
        JSON 형식 뉴스 목록
    """
    client_id = os.getenv("NAVER_CLIENT_ID")
    client_secret = os.getenv("NAVER_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        return json.dumps({
            "query": query,
            "error": "NAVER_CLIENT_ID 또는 NAVER_CLIENT_SECRET 없음"
        }, ensure_ascii=False, indent=2)
    
    try:
        # 네이버 검색 API (뉴스)
        url = "https://openapi.naver.com/v1/search/news.json"
        headers = {
            "X-Naver-Client-Id": client_id,
            "X-Naver-Client-Secret": client_secret
        }
        params = {
            "query": query,
            "display": min(display, 100),
            "sort": sort
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code != 200:
            return json.dumps({
                "query": query,
                "error": f"API 호출 실패 (Status: {response.status_code})"
            }, ensure_ascii=False, indent=2)
        
        data = response.json()
        
        # HTML 태그 제거 및 정리
        import re
        
        articles = []
        for item in data.get("items", []):
            # HTML 태그 제거
            title = re.sub(r'<[^>]+>', '', item.get("title", ""))
            description = re.sub(r'<[^>]+>', '', item.get("description", ""))
            
            articles.append({
                "title": title,
                "description": description,
                "link": item.get("originallink", item.get("link", "")),
                "pub_date": item.get("pubDate", ""),
                "source": "Naver News API"
            })
        
        result = {
            "query": query,
            "total": data.get("total", 0),
            "display": data.get("display", 0),
            "articles": articles
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    except Exception as e:
        return json.dumps({
            "query": query,
            "error": f"get_naver_news 실패: {str(e)}"
        }, ensure_ascii=False, indent=2)


@tool
def get_naver_stock_news(keywords: Optional[list] = None, fetch_full_content: bool = True) -> str:
    """
    주식 관련 네이버 뉴스 검색 (여러 키워드).
    
    Args:
        keywords: 검색 키워드 리스트 (기본: ["증시", "코스피", "반도체", "외국인"])
        fetch_full_content: 전체 기사 본문 스크래핑 여부 (기본: True)
    
    Returns:
        JSON 형식 통합 뉴스
    """
    if keywords is None:
        keywords = ["증시", "코스피", "반도체", "외국인 순매수"]
    
    all_articles = []
    
    for keyword in keywords:
        try:
            result_str = get_naver_news.invoke({"query": keyword, "display": 10})
            result = json.loads(result_str)
            
            if "articles" in result:
                for article in result["articles"]:
                    article["keyword"] = keyword
                    all_articles.append(article)
        except:
            continue
    
    # 중복 제거 (링크 기준)
    seen_links = set()
    unique_articles = []
    
    for article in all_articles:
        link = article.get("link", "")
        if link and link not in seen_links:
            seen_links.add(link)
            unique_articles.append(article)
    
    # 최신순 정렬 (pub_date 기준)
    unique_articles.sort(key=lambda x: x.get("pub_date", ""), reverse=True)
    
    # 상위 기사만 선택
    top_articles = unique_articles[:15]
    
    # 전체 본문 가져오기 (옵션)
    if fetch_full_content:
        print(f"  📰 상위 {len(top_articles)}개 기사 본문 수집 중...")
        for i, article in enumerate(top_articles):
            try:
                full_content = _scrape_article_content(article["link"])
                if full_content:
                    article["full_content"] = full_content
                    article["content_length"] = len(full_content)
                    print(f"    {i+1}. ✅ {article['title'][:40]}... ({len(full_content)} chars)")
                else:
                    print(f"    {i+1}. ⚠️ {article['title'][:40]}... (본문 없음)")
                
                # Rate limiting
                time.sleep(0.5)
            except:
                continue
    
    result = {
        "keywords": keywords,
        "total_articles": len(unique_articles),
        "articles": top_articles
    }
    
    return json.dumps(result, ensure_ascii=False, indent=2)
