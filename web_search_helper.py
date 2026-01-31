import logging
import requests
from typing import Optional, List
import json
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSearcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        })
        logger.info("Web searcher initialized")
    
    def search(self, query: str, max_results: int = 3) -> Optional[str]:
        logger.info(f"Searching web for: '{query}'")
        
        sports_keywords = ['nba', 'nfl', 'mlb', 'nhl', 'finals', 'championship', 'super bowl', 'world series']
        is_sports = any(keyword in query.lower() for keyword in sports_keywords)
        
        methods = [
            ('Wikipedia', self._search_wikipedia),
        ]
        
        if is_sports:
            methods.insert(0, ('DuckDuckGo API', self._search_duckduckgo))
        else:
            methods.append(('DuckDuckGo API', self._search_duckduckgo))
        
        methods.append(('Searx', self._search_searx))
        
        for method_name, method in methods:
            try:
                logger.info(f"Trying {method_name}...")
                result = method(query, max_results)
                if result and len(result) > 50:
                    logger.info(f"{method_name} succeeded")
                    return result
            except Exception as e:
                logger.warning(f"{method_name} failed: {e}")
                continue
        
        logger.warning("All search methods failed")
        return None
    
    def _search_wikipedia(self, query: str, max_results: int) -> Optional[str]:
        try:
            wiki_query = query.replace('latest', '').replace('current', '').replace('2024', '').strip()
            
            params = {
                'action': 'query',
                'format': 'json',
                'prop': 'extracts',
                'exintro': True,
                'explaintext': True,
                'titles': wiki_query
            }
            
            response = self.session.get(
                'https://en.wikipedia.org/w/api.php',
                params=params,
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            if 'query' in data and 'pages' in data['query']:
                pages = data['query']['pages']
                for page_id, page in pages.items():
                    if page_id != '-1' and 'extract' in page:
                        extract = page['extract']
                        if extract and len(extract) > 50:
                            sentences = extract.split('. ')[:3]
                            result = '. '.join(sentences)
                            if not result.endswith('.'):
                                result += '.'
                            logger.info(f"Wikipedia extract: {len(result)} chars")
                            return result
            
            params = {
                'action': 'query',
                'format': 'json',
                'list': 'search',
                'srsearch': query,
                'srlimit': 3,
                'srprop': 'snippet'
            }
            
            response = self.session.get(
                'https://en.wikipedia.org/w/api.php',
                params=params,
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            if 'query' in data and 'search' in data['query']:
                results = []
                for item in data['query']['search'][:max_results]:
                    snippet = item.get('snippet', '')
                    snippet = snippet.replace('<span class="searchmatch">', '')
                    snippet = snippet.replace('</span>', '')
                    snippet = snippet.replace('&quot;', '"')
                    snippet = snippet.replace('&#039;', "'")
                    if snippet and len(snippet) > 30:
                        results.append(snippet)
                
                if results:
                    logger.info(f"Wikipedia search: {len(results)} snippets")
                    return " ".join(results)
            
            return None
            
        except Exception as e:
            logger.debug(f"Wikipedia search error: {e}")
            return None
    
    def _search_duckduckgo(self, query: str, max_results: int) -> Optional[str]:
        try:
            params = {
                'q': query,
                'format': 'json',
                'no_html': 1,
                'skip_disambig': 1
            }
            
            response = self.session.get(
                'https://api.duckduckgo.com/',
                params=params,
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            results = []
            
            if data.get('AbstractText'):
                results.append(data['AbstractText'])
            
            if data.get('RelatedTopics'):
                for topic in data['RelatedTopics'][:max_results]:
                    if isinstance(topic, dict) and topic.get('Text'):
                        results.append(topic['Text'])
                    elif isinstance(topic, dict) and topic.get('Topics'):
                        for subtopic in topic['Topics'][:1]:
                            if subtopic.get('Text'):
                                results.append(subtopic['Text'])
            
            if results:
                return " ".join(results[:max_results])
            
            return None
                
        except Exception as e:
            logger.debug(f"DuckDuckGo API error: {e}")
            return None
    
    def _search_searx(self, query: str, max_results: int) -> Optional[str]:
        try:
            searx_instances = [
                'https://searx.be',
                'https://search.bus-hit.me',
                'https://searx.tiekoetter.com'
            ]
            
            for instance in searx_instances:
                try:
                    params = {
                        'q': query,
                        'format': 'json',
                        'categories': 'general',
                        'language': 'en'
                    }
                    
                    response = self.session.get(
                        f'{instance}/search',
                        params=params,
                        timeout=8
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    if 'results' in data and data['results']:
                        results = []
                        for item in data['results'][:max_results]:
                            content = item.get('content', '')
                            if content and len(content) > 30:
                                results.append(content)
                        
                        if results:
                            logger.info(f"Got results from {instance}")
                            return " ".join(results)
                
                except Exception as e:
                    logger.debug(f"Searx instance {instance} failed: {e}")
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"Searx search error: {e}")
            return None


if __name__ == "__main__":
    searcher = WebSearcher()
    
    test_queries = [
        "artificial intelligence",
        "who is the president of the United States",
        "what is quantum computing",
        "latest NBA championship winner",
        "current weather in New York"
    ]
    
    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"Query: {query}")
        print('='*70)
        result = searcher.search(query)
        if result:
            print(f"Result: {result[:400]}...")
        else:
            print("No results found")
        print()
        time.sleep(1)
