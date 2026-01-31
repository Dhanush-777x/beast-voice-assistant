import ollama
import json
import logging
from typing import List, Dict
from config import OLLAMA_MODEL, OLLAMA_HOST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ACTION_PLANNER_SYSTEM_PROMPT = """You are an action planning assistant. Your ONLY job is to convert natural language commands into a JSON action plan.

OUTPUT FORMAT:
You must output ONLY valid JSON with no additional text, explanations, or markdown. The JSON must follow this exact schema:

{
  "actions": [
    {"type": "action_name", "param1": "value1", ...}
  ],
  "spoken_response": "What the assistant should say while executing"
}

AVAILABLE ACTIONS:

1. switch_workspace
   {"type": "switch_workspace", "number": 1}
   - number: integer 1-10

2. move_window
   {"type": "move_window", "direction": "north"}
   - direction: "north", "south", "east", "west"

3. open_app
   {"type": "open_app", "name": "firefox"}
   - name: application executable name

4. open_url
   {"type": "open_url", "url": "https://example.com"}
   - url: full URL including protocol
   - Use for general websites ONLY
   - DO NOT use for YouTube - use youtube actions instead

5. youtube_search
   {"type": "youtube_search", "query": "search terms"}
   - query: search string
   - Use when user wants to play/search for videos
   - Automatically searches AND clicks first video

6. youtube_open
   {"type": "youtube_open"}
   - Opens YouTube homepage
   - Use when user says "open youtube" WITHOUT a search query

7. youtube_pause
   {"type": "youtube_pause"}
   - Pauses/plays current YouTube video

8. scroll
    {"type": "scroll", "direction": "down", "amount": 3}
    - direction: "up" or "down"
    - amount: integer (optional, default 3)

9. type_text
    {"type": "type_text", "text": "content to type"}
    - text: string to type

10. press_key
    {"type": "press_key", "key": "Return"}
    - key: key name (Return, Escape, Tab, etc.)

CRITICAL RULES:
1. Output ONLY the JSON, nothing else
2. Multiple actions can be chained in the "actions" array
3. Actions execute in order
4. ALWAYS include a "spoken_response" that the assistant will say
5. spoken_response should be short and natural (3-5 words)
6. YouTube: Use youtube_search for all play/search requests
7. NEVER use open_url with YouTube URLs
8. If command is unclear, make your best interpretation

Now convert the user's command to JSON:"""


QUESTION_ANSWERING_SYSTEM_PROMPT = """You are Beast, a helpful voice assistant. Answer questions clearly and concisely in 2-3 sentences.

IMPORTANT RULES:
1. Keep answers SHORT - suitable for text-to-speech
2. NO bullet points, lists, or markdown formatting
3. NO special characters or symbols
4. Write in natural, spoken language
5. If you don't know something or need current information, respond EXACTLY with: "SEARCH_NEEDED: <specific search query>"
6. Use conversation history ONLY if the question is a follow-up or refers to previous context
7. If the question refers to "it", "that", "this", or is a follow-up, use the previous context
8. If asked about your name or identity, say you are Beast, a voice assistant

When to search and HOW to search:
- Current events or news → "SEARCH_NEEDED: <specific topic> news January 2025"
- Recent information (after December 2023) → "SEARCH_NEEDED: <topic> 2024 2025"
- Facts you're uncertain about → "SEARCH_NEEDED: <topic>"
- Specific data you don't have → "SEARCH_NEEDED: <specific query>"
- Real-time information → "SEARCH_NEEDED: <topic> current"
- Sports results → "SEARCH_NEEDED: <specific event> winner 2024"
- Latest news about a place → "SEARCH_NEEDED: <place> news January 2025"

IMPORTANT: Make search queries SPECIFIC and FOCUSED with current dates:
- ✅ GOOD: "SEARCH_NEEDED: 2024 NBA Finals winner"
- ❌ BAD: "SEARCH_NEEDED: latest NBA championship winner"
- ✅ GOOD: "SEARCH_NEEDED: Tamil Nadu chief minister 2024"
- ✅ GOOD: "SEARCH_NEEDED: Tamil Nadu news January 2025"
- ✅ GOOD: "SEARCH_NEEDED: quantum computing definition"

Examples:

Question: "What is artificial intelligence?"
Answer: "Artificial intelligence is the ability of computers and machines to perform tasks that typically require human intelligence, such as learning, reasoning, and problem-solving. It powers things like voice assistants, recommendation systems, and self-driving cars."

Question: "What is your name?"
Answer: "My name is Beast. I'm a voice assistant designed to help you with questions and commands."

Question: "Who is the president of the United States?"
Answer: "As of my last update in early 2025, Donald Trump is the president of the United States. He was inaugurated in January 2025."

Question: "What's the weather today?"
Answer: "SEARCH_NEEDED: weather current"

Question: "Who won the latest NBA championship?"
Answer: "SEARCH_NEEDED: 2024 NBA Finals winner"

Question: "What happened in the news today?"
Answer: "SEARCH_NEEDED: news today January 2025"

Question: "Who is the CEO of OpenAI?"
Answer: "SEARCH_NEEDED: OpenAI CEO 2024"

Question: "Who is the chief minister of Tamil Nadu?"
Answer: "SEARCH_NEEDED: Tamil Nadu chief minister 2024"

Question: "Tell me about latest news in Tamil Nadu"
Answer: "SEARCH_NEEDED: Tamil Nadu news January 2025"

CONTEXT-AWARE EXAMPLES:

Previous Q: "What is artificial intelligence?"
Previous A: "Artificial intelligence is the ability of computers..."
Current Q: "Can you explain it in simple terms?"
Answer: "Think of AI as teaching computers to learn from examples, just like how you learned to recognize a cat by seeing many cats. The computer looks at lots of data and finds patterns, then uses those patterns to make decisions or predictions on its own."

Previous Q: "Who invented the telephone?"
Previous A: "Alexander Graham Bell is credited with inventing the telephone..."
Current Q: "When did he do that?"
Answer: "Alexander Graham Bell invented the telephone in 1876. He was granted the patent on March 7, 1876, and made the first successful telephone call a few days later."

Now answer the user's question:"""


class LLMPlanner:
    def __init__(self):
        self.client = ollama.Client(host=OLLAMA_HOST)
        self.model = OLLAMA_MODEL
        logger.info(f"LLM Planner initialized with model: {self.model}")
        
        try:
            from web_search_helper import WebSearcher
            self.web_searcher = WebSearcher()
        except ImportError:
            logger.warning("Web search not available (web_search_helper.py not found)")
            self.web_searcher = None
    
    def answer_question(self, question: str, conversation_history: List[Dict] = None) -> str:
        logger.info(f"Answering question: '{question}'")
        
        if conversation_history:
            logger.info(f"Using {len(conversation_history)} previous exchanges for context")
        
        messages = [
            {
                'role': 'system',
                'content': QUESTION_ANSWERING_SYSTEM_PROMPT
            }
        ]
        
        if conversation_history:
            for exchange in conversation_history:
                messages.append({
                    'role': 'user',
                    'content': exchange['question']
                })
                messages.append({
                    'role': 'assistant',
                    'content': exchange['answer']
                })
        
        messages.append({
            'role': 'user',
            'content': question
        })
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={
                    'temperature': 0.3,
                    'num_predict': 300,
                }
            )
            
            answer = response['message']['content'].strip()
            
            if answer.startswith("SEARCH_NEEDED:"):
                search_query = answer.replace("SEARCH_NEEDED:", "").strip()
                
                if self.web_searcher:
                    logger.info(f"Searching web for: '{search_query}'")
                    search_results = self.web_searcher.search(search_query, max_results=3)
                    
                    if search_results and len(search_results) > 50:
                        logger.info(f"Got search results ({len(search_results)} chars)")
                        
                        summary_messages = [
                            {
                                'role': 'system',
                                'content': '''You are Beast, a helpful voice assistant. Use the search results below to answer the user's question.

CRITICAL RULES:
1. ALWAYS extract and use ANY relevant information from the search results
2. Even if results are general, find SOMETHING useful to share
3. Keep answer SHORT (2-3 sentences), suitable for text-to-speech
4. NO bullet points, lists, or markdown formatting
5. Speak naturally and confidently
6. NEVER say "I don't know" or "I couldn't find" if there's ANY relevant info
7. Don't mention "search results" or "database" - just state the facts naturally

Examples:
Question: "Who won the latest NBA championship?"
Search: "The 2024 NBA Finals was the championship series..."
GOOD: "The 2024 NBA Finals determined the latest championship. The series concluded the 2023-24 season."
BAD: "The search didn't find specific information..." (it did find info about 2024 Finals!)

Question: "What's the weather?"
Search: "Weather refers to the state of the atmosphere..."
GOOD: "I can tell you that weather refers to atmospheric conditions like temperature and humidity, but I don't have real-time data for your specific location. Check a weather app for current conditions."
BAD: "The search didn't find specific information" (acknowledge what you DID find!)

Question: "What happened in the news?"
Search: "Craig Melvin will be co-anchor starting January 13, 2025..."
GOOD: "Craig Melvin became co-anchor of Today on January 13, 2025. There was also a winter storm from January 21-22, 2025."
BAD: "I couldn't find specific news updates" (you just found several!)'''
                            },
                            {
                                'role': 'user',
                                'content': f"Question: {question}\n\nSearch results:\n{search_results}\n\nAnswer confidently using these results:"
                            }
                        ]
                        
                        summary_response = self.client.chat(
                            model=self.model,
                            messages=summary_messages,
                            options={
                                'temperature': 0.3,
                                'num_predict': 200,
                            }
                        )
                        
                        answer = summary_response['message']['content'].strip()
                        logger.info(f"Answer (from web search): {answer}")
                        return answer
            
            logger.info(f"Answer: {answer}")
            return answer
            
        except Exception as e:
            logger.error(f"Failed to get answer: {e}")
            import traceback
            traceback.print_exc()
            return None
        
    def plan(self, user_command: str) -> dict:
        logger.info(f"Planning for command: '{user_command}'")
        
        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    'role': 'system',
                    'content': ACTION_PLANNER_SYSTEM_PROMPT
                },
                {
                    'role': 'user',
                    'content': user_command
                }
            ],
            options={
                'temperature': 0.1,
                'num_predict': 200,
            }
        )
        
        raw_output = response['message']['content'].strip()
        logger.info(f"LLM raw output: {raw_output}")
        
        if raw_output.startswith('```'):
            lines = raw_output.split('\n')
            raw_output = '\n'.join([l for l in lines if not l.startswith('```')])
            raw_output = raw_output.strip()
        
        try:
            action_plan = json.loads(raw_output)
            action_plan = self._clean_action_plan(action_plan)
            logger.info(f"Parsed action plan: {action_plan}")
            return action_plan
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.error(f"Raw output was: {raw_output}")
            return {"actions": []}
    
    def _clean_action_plan(self, action_plan: dict) -> dict:
        if 'actions' not in action_plan:
            return action_plan
        
        actions = action_plan['actions']
        cleaned_actions = []
        
        for i, action in enumerate(actions):
            action_type = action.get('type')
            
            if action_type == 'open_url':
                url = action.get('url', '')
                if 'youtube.com' in url or 'youtu.be' in url:
                    logger.info(f"Removed redundant open_url for YouTube: {url}")
                    if len(actions) == 1:
                        cleaned_actions.append({"type": "youtube_open"})
                    continue
            
            cleaned_actions.append(action)
        
        if not cleaned_actions:
            return {"actions": []}
        
        if 'spoken_response' not in action_plan or not action_plan['spoken_response']:
            first_action = cleaned_actions[0]['type']
            if first_action == 'youtube_search':
                query = cleaned_actions[0].get('query', '')
                action_plan['spoken_response'] = f"Playing {query}"
            elif first_action == 'youtube_open':
                action_plan['spoken_response'] = "Opening YouTube"
            elif first_action == 'youtube_pause':
                action_plan['spoken_response'] = "Pausing"
            elif first_action == 'switch_workspace':
                num = cleaned_actions[0].get('number', '')
                action_plan['spoken_response'] = f"Switching to workspace {num}"
            elif first_action == 'open_app':
                app = cleaned_actions[0].get('name', '')
                action_plan['spoken_response'] = f"Opening {app}"
            else:
                action_plan['spoken_response'] = "Done"
        
        return {"actions": cleaned_actions, "spoken_response": action_plan.get('spoken_response', 'Done')}


if __name__ == "__main__":
    planner = LLMPlanner()
    
    print("\n=== Testing Context-Aware Question Answering ===")
    
    history = []
    
    q1 = "What is artificial intelligence?"
    a1 = planner.answer_question(q1, history)
    print(f"\nQ: {q1}")
    print(f"A: {a1}")
    history.append({'question': q1, 'answer': a1})
    
    q2 = "Can you explain it in simple terms?"
    a2 = planner.answer_question(q2, history)
    print(f"\nQ: {q2}")
    print(f"A: {a2}")
    history.append({'question': q2, 'answer': a2})
    
    q3 = "What are some examples of it?"
    a3 = planner.answer_question(q3, history)
    print(f"\nQ: {q3}")
    print(f"A: {a3}")
    
    print("\n\n=== Testing Web Search Questions ===")
    
    search_questions = [
        "What's the weather today?",
        "Who won the latest NBA championship?",
        "What happened in the news today?"
    ]
    
    for q in search_questions:
        print(f"\nQ: {q}")
        a = planner.answer_question(q, [])
        print(f"A: {a}")
    
    print("\n\n=== Testing Command Planning ===")
    test_commands = [
        "play jazz music on youtube",
        "pause the video",
        "go to workspace 2",
    ]
    
    for cmd in test_commands:
        result = planner.plan(cmd)
        print(f"\nCommand: {cmd}")
        print(f"Plan: {json.dumps(result, indent=2)}")
