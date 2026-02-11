from emergentintegrations.llm.chat import LlmChat, UserMessage
import os
import json
from typing import Dict, Any, List
from models import UserProfile, Scheme, Recommendation
import logging

logger = logging.getLogger(__name__)

class VoiceInputAgent:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.system_message = """You are a voice input processor for a women's welfare scheme recommendation system.
Your task is to:
1. Extract user information from voice/text input
2. Identify user intent and needs
3. Extract demographic details (age, income, employment, location, category)
4. Determine if clarification is needed

Respond with a JSON object containing:
- intent: the user's primary intent
- extracted_info: dict with age, income, employment, state, category if mentioned
- needs_clarification: boolean
- clarification_question: if needed"""

    async def process(self, voice_text: str, language: str = "en") -> Dict[str, Any]:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id="voice_agent",
                system_message=self.system_message
            ).with_model("gemini", "gemini-3-flash-preview")
            
            message = UserMessage(text=f"Process this input in {language}: {voice_text}")
            response = await chat.send_message(message)
            
            # Parse JSON response
            try:
                parsed = json.loads(response)
                return parsed
            except:
                # Fallback parsing
                return {
                    "intent": "find_schemes",
                    "extracted_info": {},
                    "needs_clarification": False
                }
        except Exception as e:
            logger.error(f"Voice agent error: {e}")
            return {
                "intent": "find_schemes",
                "extracted_info": {},
                "needs_clarification": False
            }

class UserProfilingAgent:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.system_message = """You are a user profiling specialist for welfare schemes.
Based on input information, create a complete user profile.

Return JSON with:
- name: user's name or "User"
- age: integer
- income_bracket: "0-50000", "50000-100000", "100000-200000", "200000+"
- employment_status: "employed", "unemployed", "self-employed", "student", "retired"
- state: Indian state name
- category: "general", "sc", "st", "obc", "minority"
- language: language code"""

    async def process(self, extracted_info: Dict, voice_text: str) -> UserProfile:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id="profiling_agent",
                system_message=self.system_message
            ).with_model("gemini", "gemini-3-flash-preview")
            
            message = UserMessage(
                text=f"Create profile from: {voice_text}\nExtracted: {json.dumps(extracted_info)}"
            )
            response = await chat.send_message(message)
            
            profile_data = json.loads(response)
            return UserProfile(**profile_data)
        except Exception as e:
            logger.error(f"Profiling agent error: {e}")
            # Fallback profile
            return UserProfile(
                name=extracted_info.get("name", "User"),
                age=extracted_info.get("age", 30),
                income_bracket="50000-100000",
                employment_status="employed",
                language="en"
            )

class SchemeRetrievalAgent:
    def __init__(self, db):
        self.db = db
        self.api_key = os.getenv("EMERGENT_LLM_KEY")

    async def process(self, user_profile: UserProfile, intent: str) -> List[Scheme]:
        try:
            # Query MongoDB for relevant schemes
            query = {
                "$or": [
                    {"age_range.min": {"$lte": user_profile.age}, "age_range.max": {"$gte": user_profile.age}},
                    {"age_range": {"$exists": False}}
                ],
                "$or": [
                    {"location": {"$in": [user_profile.state, "All India"]}},
                    {"location": {"$exists": False}}
                ]
            }
            
            schemes_cursor = self.db.schemes.find(query, {"_id": 0}).limit(10)
            schemes_list = await schemes_cursor.to_list(length=10)
            
            schemes = [Scheme(**scheme) for scheme in schemes_list]
            return schemes
        except Exception as e:
            logger.error(f"Retrieval agent error: {e}")
            return []

class EligibilityAgent:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.system_message = """You are an eligibility assessment specialist.
Evaluate user eligibility for each scheme.

Return JSON array with:
- scheme_id
- eligible: boolean
- eligibility_score: 0-100
- passing_criteria: list of met criteria
- failing_criteria: list of unmet criteria"""

    async def process(self, user_profile: UserProfile, schemes: List[Scheme]) -> Dict[str, Dict]:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id="eligibility_agent",
                system_message=self.system_message
            ).with_model("gemini", "gemini-3-flash-preview")
            
            schemes_data = [{
                "scheme_id": s.scheme_id,
                "scheme_name": s.scheme_name,
                "age_range": s.age_range,
                "income_limit": s.income_limit,
                "target_group": s.target_group
            } for s in schemes]
            
            message = UserMessage(
                text=f"User: age={user_profile.age}, income={user_profile.income_bracket}, employment={user_profile.employment_status}\nSchemes: {json.dumps(schemes_data)}"
            )
            response = await chat.send_message(message)
            
            results = json.loads(response)
            return {r["scheme_id"]: r for r in results}
        except Exception as e:
            logger.error(f"Eligibility agent error: {e}")
            return {}

class RecommendationAgent:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.system_message = """You are a benefits recommendation specialist.
Rank and recommend the most suitable schemes.

Return JSON array of top 5 recommendations with:
- scheme_id
- scheme_name
- confidence_score: 0-1
- reason: why suitable
- next_steps: list of actions"""

    async def process(self, user_profile: UserProfile, schemes: List[Scheme], eligibility: Dict) -> List[Recommendation]:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id="recommendation_agent",
                system_message=self.system_message
            ).with_model("gemini", "gemini-3-flash-preview")
            
            eligible_schemes = [
                s for s in schemes 
                if eligibility.get(s.scheme_id, {}).get("eligible", False)
            ]
            
            if not eligible_schemes:
                return []
            
            schemes_data = [{
                "scheme_id": s.scheme_id,
                "scheme_name": s.scheme_name,
                "benefits": s.benefits,
                "documents_required": s.documents_required,
                "eligibility_score": eligibility.get(s.scheme_id, {}).get("eligibility_score", 0)
            } for s in eligible_schemes]
            
            message = UserMessage(
                text=f"User: {user_profile.name}, {user_profile.age} years\nEligible Schemes: {json.dumps(schemes_data)}"
            )
            response = await chat.send_message(message)
            
            recs = json.loads(response)
            recommendations = []
            for rec in recs[:5]:
                scheme = next((s for s in schemes if s.scheme_id == rec["scheme_id"]), None)
                if scheme:
                    recommendations.append(Recommendation(
                        scheme_id=rec["scheme_id"],
                        scheme_name=rec["scheme_name"],
                        confidence_score=rec.get("confidence_score", 0.8),
                        eligibility_score=eligibility.get(rec["scheme_id"], {}).get("eligibility_score", 80),
                        reason=rec.get("reason", ""),
                        next_steps=rec.get("next_steps", []),
                        benefits=scheme.benefits,
                        documents_required=scheme.documents_required
                    ))
            
            return recommendations
        except Exception as e:
            logger.error(f"Recommendation agent error: {e}")
            return []

class ExplanationAgent:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.system_message = """You are a benefits counselor. Explain recommendations in simple, encouraging language.
Avoid jargon. Be warm and empowering. Support multiple Indian languages."""

    async def process(self, recommendations: List[Recommendation], user_profile: UserProfile, language: str) -> str:
        try:
            chat = LlmChat(
                api_key=self.api_key,
                session_id="explanation_agent",
                system_message=self.system_message
            ).with_model("gemini", "gemini-3-flash-preview")
            
            if not recommendations:
                return "Based on your profile, I couldn't find schemes you're currently eligible for. However, there may be upcoming opportunities."
            
            recs_data = [{
                "name": r.scheme_name,
                "benefits": r.benefits[:3],
                "reason": r.reason
            } for r in recommendations]
            
            message = UserMessage(
                text=f"Explain in {language} to {user_profile.name}: {json.dumps(recs_data)}"
            )
            response = await chat.send_message(message)
            
            return response
        except Exception as e:
            logger.error(f"Explanation agent error: {e}")
            return "We found some schemes that may benefit you. Please review the recommendations."