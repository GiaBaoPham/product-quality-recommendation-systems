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
        Extract recommendations from bot response text.
        Prioritizes JSON parsing (including inside markdown blocks), falls back to text parsing.
        """
        content = content.strip()
        
        # 1. Try to find and parse JSON list
        try:
            import re
            # Try to match markdown code block first: ```json [...] ```
            markdown_match = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', content, re.DOTALL)
            
            json_str = None
            if markdown_match:
                json_str = markdown_match.group(1)
            else:
                # Fallback: look for generic [...] pattern
                # Use non-greedy match for content between brackets to avoid spanning too far
                # But lists can be nested or contain strings with brackets. 
                # For safety, let's assume the outer brackets define the list.
                # A simple recursive parser is overkill, let's try a regex that matches balanced brackets roughly
                # or just find the first [ and last ]
                start_idx = content.find('[')
                end_idx = content.rfind(']')
                if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                    json_str = content[start_idx:end_idx+1]
            
            if json_str:
                # Cleanup potential syntax errors (like trailing commas)
                json_str = re.sub(r',\s*\]', ']', json_str)
                
                try:
                    data = json.loads(json_str)
                except json.JSONDecodeError:
                    # Retry with python eval if simple json fail (e.g. single quotes)
                    # SAFE because we only process trusted internal model output? 
                    # No, eval is dangerous. Let's try to replace single quotes.
                    fixed_json = json_str.replace("'", '"')
                    data = json.loads(fixed_json)

                if isinstance(data, list):
                    # Filter strings only and cleanup
                    valid_recs = [
                        str(r).strip() for r in data 
                        if r and len(str(r)) > 5
                    ]
                    if valid_recs:
                        return valid_recs[:15]
        except Exception as e:
            logger.debug(f"Failed to parse JSON from content: {e}")
            
            # 1.5. Manual Regex Parsing (Last Resort for Broken JSON)
            # Sometimes AI returns valid-looking JSON but with minor syntax errors (e.g. unescaped quotes)
            # We try to extract everything between double quotes that looks like an item
            try:
                # content usually looks like: [ "Item 1...", "Item 2..." ]
                if content.strip().startswith('[') and content.strip().endswith(']'):
                    # Simple regex to capture content between quotes, assuming separation by commas
                    # This is naive but works for the majority of simple string lists
                    matches = re.findall(r'"([^"]{10,}.*?)"(?:,|$|\n)', content)
                    if matches:
                        return matches[:15]
            except Exception as e2:
                logger.debug(f"Failed manual regex parsing: {e2}")

        # 2. Advanced Text Parsing (Fallback)
        recommendations = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line: 
                continue
                
            # Filter out headers and verbose intros
            if any(x in line.lower() for x in ['phân tích', 'nguyên nhân', 'tham chiếu', 'chiến lược', 'chào bạn', 'here are', 'actionable']):
                continue
                
            # Capture bold headers as recommendations e.g. "**Thu thập thêm phản hồi:**"
            # Remove the bold markers and colons
            if line.startswith('**'):
                clean_line = line.replace('**', '').strip(': ').strip()
                if len(clean_line) > 10:
                    recommendations.append(clean_line)
                    continue

            # Capture bullet points
            if line.startswith(('-', '•', '*', '1.', '2.', '3.', '4.', '5.')):
                # Cleanup: "- **Title**: Content" -> "Title: Content"
                clean_line = re.sub(r'^[\-\•\*\d\.]+\s*', '', line)
                clean_line = clean_line.replace('**', '')
                if len(clean_line) > 10:
                    recommendations.append(clean_line)

        # 3. Final cleanup if list is empty or too chunks
        if not recommendations:
             # Just split by double newlines and take sensible chunks
             chunks = content.split('\n\n')
             recommendations = [c.strip() for c in chunks if len(c.strip()) > 20]

        return recommendations[:10]
    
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
        
        prompt = f"""
Bạn là chuyên gia chiến lược sản phẩm cao cấp. Hãy phân tích sâu và đưa ra 5 chiến lược cải thiện toàn diện cho sản phẩm.

Sản phẩm: {product_name}
Điểm: {avg_rating}/5 ({total_reviews} reviews)

Vấn đề (Negative):
{neg_sample}

Tích cực (Positive):
{pos_sample}

YÊU CẦU BẮT BUỘC:
1. Trả về kết quả dưới dạng JSON ARRAY (Danh sách chuỗi).
2. Dùng dấu gạch đứng "||" để ngăn cách giữa VẤN ĐỀ và GIẢI PHÁP.
   Format: "**Tên Vấn Đề:** Mô tả ngắn || **Giải pháp:** Mô tả chi tiết..."
3. Nội dung CẦN CHI TIẾT, SÂU SẮC.
4. KHÔNG đánh số thứ tự đầu dòng trong luồng text.

Ví dụ Output mong muốn:
[
  "**Độ bền đường may kém:** Khách hàng phàn nàn bung chỉ sau khi giặt || **Giải pháp:** Rà soát quy trình may, chuyển sang chỉ polyester cường lực cao và tăng cường KCS.",
  "**Form áo quá nhỏ:** Kích thước thực tế nhỏ hơn bảng size chuẩn || **Giải pháp:** Cập nhật lại thông số size chart trên website và cân nhắc nới rộng form vai 1-2cm."
]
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
