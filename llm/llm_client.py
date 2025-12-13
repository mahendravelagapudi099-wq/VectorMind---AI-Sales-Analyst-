import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import cohere
import json
from typing import Dict, List, Optional
import logging
import config

logger = logging.getLogger(__name__)

class LLMClient:
    """Client for interacting with Cohere API"""
    
    def __init__(self):
        """Initialize Cohere client"""
        self.provider = config.LLM_CONFIG.get('provider', 'cohere')
        self.api_key = config.LLM_CONFIG.get('api_key')
        self.model = config.LLM_CONFIG.get('model', 'command-r')
        
        if not self.api_key:
            logger.error("No Cohere API key found")
            raise ValueError("Cohere API key is required")
            
        self.client = cohere.Client(self.api_key)
        
    def check_connection(self) -> bool:
        """Check if API is accessible"""
        try:
            # Simple chat call to verify auth
            self.client.chat(message="test", model=self.model, max_tokens=1)
            return True
        except Exception as e:
            logger.error(f"Cohere connection failed: {e}")
            return False
            
    def generate(self, prompt: str, temperature: float = 0.3, max_tokens: int = 1000) -> str:
        """Generate text using Cohere"""
        try:
            response = self.client.chat(
                message=prompt,
                model=self.model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.text
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return f"Error: {str(e)}"

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        """Chat completion"""
        try:
            # Convert OpenAI-style messages to Cohere history if needed
            # For simplicity, we'll just extract the last user message and pass history
            
            chat_history = []
            message = ""
            
            for msg in messages:
                if msg['role'] == 'user':
                    message = msg['content']
                elif msg['role'] == 'assistant':
                    chat_history.append({"role": "CHATBOT", "message": msg['content']})
                elif msg['role'] == 'system':
                    # Cohere handles preamble separately, but we can prepend
                    pass

            response = self.client.chat(
                message=message,
                chat_history=chat_history,
                model=self.model,
                temperature=temperature
            )
            return response.text
        except Exception as e:
            logger.error(f"Chat failed: {e}")
            return f"Error: {str(e)}"
            
    def analyze_sales(self, context: str, question: str, forecast_context: Optional[Dict] = None) -> str:
        """Analyze sales with RAG context"""
        forecast_text = ""
        if forecast_context:
            forecast_text = f"\nForecast Data (Computed):\n{json.dumps(forecast_context, indent=2, default=str)}\n"

        prompt = f"""You are a helpful Data Assistant. Answer the question simply and directly using the provided data.

DATA CONTEXT:
{context}
{forecast_text}

USER QUESTION: {question}

GUIDELINES:
1. Answer "from the loaded data" only. If the data doesn't have the answer, say "I don't see that in the data."
2. Keep it SHORT and CLEAN. No big reports.
3. Use plain text (no markdown, no bolding **).
4. Go straight to the point (e.g., "The total revenue is $500.").

Answer:"""
        
        return self.generate(prompt, temperature=0.2)

    def generate_insights(self, analytics_data: Dict) -> str:
        """Generate executive summary"""
        prompt = f"""You are the Chief Analytics Officer preparing a summary for the C-suite executive team.

PERFORMANCE METRICS:
{json.dumps(analytics_data, indent=2, default=str)}

DELIVERABLE:
Create a professional executive summary that tells a clear story about business performance.

STRUCTURE REQUIREMENTS:
1. OVERVIEW: 2-3 sentences on overall performance and key concern
2. KEY PERFORMANCE HIGHLIGHTS: Bullet points with clear metrics
3. REGIONAL PERFORMANCE: Paragraph analyzing geographic trends
4. PRODUCT ANALYSIS: Paragraph on product portfolio insights
5. TEMPORAL TRENDS: Paragraph explaining time-based patterns
6. CRITICAL CONCERNS: Paragraph identifying the main business risk
7. STRATEGIC RECOMMENDATIONS: 5 numbered actionable recommendations

FORMATTING REQUIREMENTS:
- NO markdown symbols (no #, *, **, etc.)
- Section headers: ALL CAPS
- Use standard currency format with $ symbol ($785.93M not 785.93 million)
- Use percentages for trends (10.68% not .1068)
- Each section separated by blank line
- Write in clear, direct business language
- Focus on WHY metrics matter, not just WHAT they are

CONTENT PRIORITIES:
1. Lead with the business story, not just numbers
2. Provide context for trends (compare to benchmarks, explain causes)
3. Every insight should be actionable
4. Quantify risks and opportunities
5. End with clear next steps

Write the executive summary:"""
        
        response = self.generate(prompt, temperature=0.4)
        # Post-processing to ensure no markdown leak
        return response.replace("**", "").replace("*", "").replace("#", "").replace("`", "")

    def explain_forecast(self, forecast_data: Dict, trend: str) -> str:
        """Explain forecast"""
        prompt = f"""Explain this forecast in one professional sentence.

Trend: {trend}
Data: {json.dumps(forecast_data, indent=2, default=str)}

Rules:
1. No markdown symbols.
2. Professional tone.

Explanation:"""
        
        response = self.generate(prompt, temperature=0.3)
        # Post-processing
        return response.replace("**", "").replace("*", "").replace("#", "").replace("`", "")

# Alias for backward compatibility if needed, but we'll import LLMClient
OllamaClient = LLMClient 

if __name__ == "__main__":
    client = LLMClient()
    if client.check_connection():
        print("✓ Connected to Cohere API")
        print("\nTesting generation...")
        print(client.generate("Say hello from Cohere!"))
    else:
        print("✗ Connection failed") 
