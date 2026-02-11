from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

class UserProfile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    age: int
    income_bracket: str
    employment_status: str
    state: Optional[str] = None
    category: Optional[str] = None
    existing_schemes: List[str] = []
    preferences: Dict[str, Any] = {}
    language: str = "en"
    created_at: datetime = Field(default_factory=datetime.now)

class Scheme(BaseModel):
    model_config = ConfigDict(extra="ignore")
    scheme_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scheme_name: str
    scheme_type: str
    target_group: str
    age_range: Dict[str, int]
    income_limit: Optional[int] = None
    location: List[str]
    education_requirement: Optional[str] = None
    category: List[str]
    documents_required: List[str]
    benefits: List[str]
    application_process: str
    deadline: Optional[str] = None
    ministry: str
    tags: List[str]
    language_support: List[str]
    description: str
    created_at: datetime = Field(default_factory=datetime.now)

class Recommendation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    scheme_id: str
    scheme_name: str
    confidence_score: float
    eligibility_score: float
    reason: str
    next_steps: List[str]
    benefits: List[str]
    documents_required: List[str]

class Session(BaseModel):
    model_config = ConfigDict(extra="ignore")
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    voice_input_text: Optional[str] = None
    user_profile: Optional[UserProfile] = None
    recommendations: List[Recommendation] = []
    explanation_text: Optional[str] = None
    language: str = "en"
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class VoiceInput(BaseModel):
    voice_text: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    language: str = "en"

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    language: str = "en"

class RecommendationResponse(BaseModel):
    session_id: str
    recommendations: List[Recommendation]
    explanation: str
    status: str
    user_profile: Optional[UserProfile] = None

class SchemeCreate(BaseModel):
    scheme_name: str
    scheme_type: str
    target_group: str
    age_range: Dict[str, int]
    income_limit: Optional[int] = None
    location: List[str]
    education_requirement: Optional[str] = None
    category: List[str]
    documents_required: List[str]
    benefits: List[str]
    application_process: str
    deadline: Optional[str] = None
    ministry: str
    tags: List[str]
    language_support: List[str]
    description: str

class AnalyticsEvent(BaseModel):
    model_config = ConfigDict(extra="ignore")
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str
    session_id: str
    user_id: Optional[str] = None
    agent_name: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = {}