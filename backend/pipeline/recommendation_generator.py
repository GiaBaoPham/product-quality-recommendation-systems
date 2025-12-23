import requests
import json
from typing import List, Dict
import logging
import os
import time
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

class RecommendationGenerator:
    """Generate recommendations using Coze AI API"""
    
    def __init__(self, coze_api_key: str = None, bot_id: str = None):
        self.api_key = coze_api_key or os.getenv('COZE_API_KEY')
        self.bot_id = bot_id or os.getenv('COZE_BOT_ID', '7586187612831498293')
        self.api_url = "https://api.coze.com/v3/chat"
        
        if not self.api_key:
            logger.warning("⚠️  COZE_API_KEY not set, will use fallback recommendations")
        
        logger.info(f"✅ RecommendationGenerator initialized with bot_id: {self.bot_id}")
        
    def generate(
        self,
        product_id: str,
        product_name: str,
        negative_comments: List[str],
        positive_comments: List[str],
        neutral_comments: List[str],
        total_reviews: int,
        avg_rating: float
    ) -> List[str]:
        """Generate product improvement recommendations using Coze AI"""
        
        user_message = self._build_prompt(
            product_name,
            negative_comments,
            positive_comments,
            neutral_comments,
            total_reviews,
            avg_rating
        )
        
        if not self.api_key:
            logger.warning("⚠️  No API key, using fallback recommendations")
            return self._fallback_recommendations(negative_comments)
        
        try:
            logger.info(f"📞 Calling Coze API for product: {product_name}")
            
            response = requests.post(
                self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "bot_id": self.bot_id,
                    "user_id": "123456789",
                    "stream": True,
                    "additional_messages": [
                        {
                            "content": user_message,
                            "content_type": "text",
                            "role": "user",
                            "type": "question"
                        }
                    ],
                    "parameters": {}
                },
                timeout=60,
                stream=True
            )
            
            logger.info(f"📡 Coze API response status: {response.status_code}")
            
            if response.status_code == 200:
                recommendations = self._parse_streaming_response(response)
                
                if recommendations:
                    logger.info(f"✅ Got {len(recommendations)} recommendations from Coze")
                    return recommendations
                else:
                    logger.warning("⚠️  No recommendations in response, using fallback")
                    return self._fallback_recommendations(negative_comments)
            else:
                logger.error(f"❌ Coze API error: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return self._fallback_recommendations(negative_comments)
        
        except requests.exceptions.Timeout:
            logger.error("⏰ Coze API timeout")
            return self._fallback_recommendations(negative_comments)
        except Exception as e:
            logger.error(f"❌ Error calling Coze API: {e}")
            return self._fallback_recommendations(negative_comments)
    
    def _parse_streaming_response(self, response) -> List[str]:
        """
        Parse streaming response từ Coze API
        
        Format từ Coze API:
        data: {"id": "...", "role": "assistant", "type": "answer", "content": "text chunk"}
        data: [DONE]
        """
        full_content = ""
        
        try:
            for line in response.iter_lines():
                if not line:
                    continue
                
                line = line.decode('utf-8').strip()
                
                # Skip event lines
                if line.startswith('event:'):
                    continue
                
                # Parse data lines
                if line.startswith('data:'):
                    data_str = line.split(':', 1)[1].strip()
                    
                    # FIX: Skip [DONE] marker (it's a string, not JSON)
                    if not data_str or data_str == '[DONE]':
                        logger.debug("Received [DONE] marker, ending stream")
                        break
                    
                    try:
                        # Parse JSON
                        data = json.loads(data_str)
                        
                        # FIX: Validate data type
                        if not isinstance(data, dict):
                            logger.debug(f"⚠️  Data is not dict: {type(data)}")
                            continue
                        
                        # Extract content from response
                        if 'content' in data:
                            content = data['content']
                            
                            # Validate content is string
                            if not isinstance(content, str):
                                logger.debug(f"⚠️  Content is not string: {type(content)}")
                                continue
                            
                            # Check if this is an assistant answer
                            if data.get('role') == 'assistant' and data.get('type') == 'answer':
                                full_content += content
                                logger.debug(f"📝 Received chunk ({len(content)} chars)")
                        
                        # Also support event-based format (backward compatible)
                        elif 'event' in data:
                            event = data.get('event')
                            
                            if event == 'conversation.message.delta':
                                content = data.get('content', '')
                                if content:
                                    full_content += content
                            
                            elif event == 'conversation.message.completed':
                                content = data.get('content', '')
                                if content:
                                    full_content = content
                                logger.info(f"✅ Received complete message")
                            
                            elif event == 'conversation.chat.completed':
                                logger.info(f"✅ Chat completed")
                                break
                    
                    except json.JSONDecodeError as e:
                        # Skip invalid JSON (could be plain text or [DONE])
                        logger.debug(f"JSON decode error (skipping): {data_str[:50]}")
                        continue
            
            if full_content:
                logger.info(f"📝 Full response length: {len(full_content)} chars")
                logger.info(f"Response preview: {full_content[:200]}...")
                return self._extract_recommendations(full_content)
            else:
                logger.warning("⚠️  No content received from streaming response")
                return []
        
        except Exception as e:
            logger.error(f"❌ Error parsing streaming response: {e}")
            logger.exception("Full traceback:")
            return []
    
    def _extract_recommendations(self, content: str) -> List[str]:
        """
        Extract recommendations from bot response text
        Supports multiple formats:
        - Bullet points: - Recommendation
        - Numbered: 1. Recommendation
        - Headings: ## Recommendation
        """
        recommendations = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Match bullet points (-, •, *)
            if line.startswith(('-', '•', '*')):
                rec = line.lstrip('-•*').strip()
                if len(rec) > 10:
                    recommendations.append(rec)
            
            # Match numbered lists (1. 2. 3.)
            elif len(line) > 0 and line[0].isdigit() and '.' in line:
                parts = line.split('.', 1)
                if len(parts) == 2:
                    rec = parts[1].strip()
                    if len(rec) > 10:
                        recommendations.append(rec)
            
            # Match markdown headings (##, ###)
            elif line.startswith('#'):
                rec = line.lstrip('#').strip()
                if len(rec) > 10 and not rec.lower().startswith(('khuyến nghị', 'recommendation', 'đề xuất')):
                    recommendations.append(rec)
        
        # Fallback: if no structured format found, split by paragraphs
        if len(recommendations) == 0:
            recommendations = [
                line.strip() 
                for line in lines 
                if len(line.strip()) > 20 and not line.strip().startswith(('**', '#'))
            ]
        
        # Return top 5
        return recommendations[:100]
    
    def _build_prompt(
        self,
        product_name: str,
        negative_comments: List[str],
        positive_comments: List[str],
        neutral_comments: List[str],
        total_reviews: int,
        avg_rating: float
    ) -> str:
        """Build prompt for AI"""
        
        neg_sample = "\n".join([f"- {c}" for c in negative_comments[:10]])
        pos_sample = "\n".join([f"- {c}" for c in positive_comments[:5]])
        neu_sample = "\n".join([f"- {c}" for c in neutral_comments[:5]])
        
        prompt = f"""
Bạn là chuyên gia phân tích sản phẩm. Dựa trên đánh giá của khách hàng, hãy đưa ra 5 khuyến nghị cụ thể để cải thiện sản phẩm.

**Sản phẩm:** {product_name}
**Tổng đánh giá:** {total_reviews} reviews
**Điểm trung bình:** {avg_rating}/5

**Nhận xét tiêu cực:**
{neg_sample}

**Nhận xét tích cực:**
{pos_sample}

**Nhận xét trung tính:**
{neu_sample}

Hãy đưa ra 5 khuyến nghị cải tiến cụ thể, có thể thực hiện được, theo format:
- Khuyến nghị 1
- Khuyến nghị 2
- ...
"""
        return prompt
    
    def _fallback_recommendations(self, negative_comments: List[str]) -> List[str]:
        """Fallback if API fails - simple keyword-based recommendations"""
        
        recommendations = []
        text = " ".join(negative_comments).lower()
        
        if any(word in text for word in ['vải', 'chất liệu', 'bền']):
            recommendations.append("Cải thiện chất lượng vải và độ bền sản phẩm")
        
        if any(word in text for word in ['kiểu dáng', 'form', 'thiết kế']):
            recommendations.append("Nâng cấp thiết kế và kiểu dáng sản phẩm")
        
        if any(word in text for word in ['phản hồi chậm', 'không đúng mẫu', 'rep lâu', 'trả lời chậm']):
            recommendations.append("Cải thiện chất lượng chăm sóc khách hàng và thời gian phản hồi")
        
        if any(word in text for word in ['giá', 'đắt', 'price']):
            recommendations.append("Xem xét điều chỉnh giá cả phù hợp hơn với thị trường")
        
        if any(word in text for word in ['giao hàng chậm', 'giao sai', 'hư hỏng']):
            recommendations.append("Tối ưu quy trình và tốc độ giao hàng")
        
        if len(recommendations) == 0:
            recommendations = [
                "Cải thiện chất lượng sản phẩm tổng thể",
                "Tăng cường dịch vụ hỗ trợ khách hàng",
                "Nâng cấp thiết kế và trải nghiệm người dùng"
            ]
        
        return recommendations[:100]
