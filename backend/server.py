from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from models import *
from agents import *
import asyncio
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="NariShakti - Women Welfare Scheme Platform", version="1.0.0")
api_router = APIRouter(prefix="/api")

# Initialize agents
voice_agent = VoiceInputAgent()
profiling_agent = UserProfilingAgent()
eligibility_agent = EligibilityAgent()
recommendation_agent = RecommendationAgent()
explanation_agent = ExplanationAgent()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Health Check
@api_router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "services": {
            "database": "connected",
            "ai_agents": "ready"
        }
    }

# Main Voice Processing Endpoint
@api_router.post("/process_voice", response_model=RecommendationResponse)
async def process_voice_input(input_data: VoiceInput):
    """Process voice input and return personalized scheme recommendations"""
    try:
        logger.info(f"Processing voice input: {input_data.voice_text[:50]}...")
        
        # Step 1: Voice Input Agent
        voice_result = await voice_agent.process(input_data.voice_text, input_data.language)
        logger.info(f"Voice processing complete: {voice_result.get('intent')}")
        
        # Step 2: User Profiling Agent
        user_profile = await profiling_agent.process(
            voice_result.get('extracted_info', {}),
            input_data.voice_text
        )
        user_profile.language = input_data.language
        logger.info(f"Profile created: {user_profile.name}, {user_profile.age} years")
        
        # Step 3: Scheme Retrieval Agent
        retrieval_agent = SchemeRetrievalAgent(db)
        schemes = await retrieval_agent.process(user_profile, voice_result.get('intent', 'find_schemes'))
        logger.info(f"Retrieved {len(schemes)} schemes")
        
        # Step 4: Eligibility Agent
        eligibility_results = await eligibility_agent.process(user_profile, schemes)
        logger.info(f"Eligibility assessed for {len(eligibility_results)} schemes")
        
        # Step 5: Recommendation Agent
        recommendations = await recommendation_agent.process(user_profile, schemes, eligibility_results)
        logger.info(f"Generated {len(recommendations)} recommendations")
        
        # Step 6: Explanation Agent
        explanation = await explanation_agent.process(recommendations, user_profile, input_data.language)
        
        # Save session
        session = Session(
            session_id=input_data.session_id or str(uuid.uuid4()),
            user_id=input_data.user_id,
            voice_input_text=input_data.voice_text,
            user_profile=user_profile,
            recommendations=recommendations,
            explanation_text=explanation,
            language=input_data.language,
            status="completed"
        )
        
        session_dict = session.model_dump()
        session_dict['created_at'] = session_dict['created_at'].isoformat()
        session_dict['updated_at'] = session_dict['updated_at'].isoformat()
        if session_dict.get('user_profile'):
            session_dict['user_profile']['created_at'] = session_dict['user_profile']['created_at'].isoformat()
        
        await db.sessions.insert_one(session_dict)
        
        # Track analytics
        await db.analytics.insert_one({
            "event_type": "voice_processed",
            "session_id": session.session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metadata": {
                "language": input_data.language,
                "recommendations_count": len(recommendations)
            }
        })
        
        return RecommendationResponse(
            session_id=session.session_id,
            recommendations=recommendations,
            explanation=explanation,
            status="success",
            user_profile=user_profile
        )
    
    except Exception as e:
        logger.error(f"Error processing voice input: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

# Chat Endpoint
@api_router.post("/chat")
async def chat(request: ChatRequest):
    """Chat interface for follow-up questions"""
    try:
        chat_llm = LlmChat(
            api_key=os.getenv("EMERGENT_LLM_KEY"),
            session_id=request.session_id or str(uuid.uuid4()),
            system_message="You are a helpful assistant for women's welfare schemes in India. Provide clear, simple answers."
        ).with_model("gemini", "gemini-3-flash-preview")
        
        message = UserMessage(text=f"In {request.language}: {request.message}")
        response = await chat_llm.send_message(message)
        
        return {
            "response": response,
            "session_id": request.session_id
        }
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Scheme CRUD Operations
@api_router.get("/schemes", response_model=List[Scheme])
async def get_schemes(skip: int = 0, limit: int = 20, category: Optional[str] = None):
    """Get all schemes with optional filtering"""
    try:
        query = {}
        if category:
            query["category"] = {"$in": [category]}
        
        schemes_cursor = db.schemes.find(query, {"_id": 0}).skip(skip).limit(limit)
        schemes_list = await schemes_cursor.to_list(length=limit)
        
        for scheme in schemes_list:
            if isinstance(scheme.get('created_at'), str):
                scheme['created_at'] = datetime.fromisoformat(scheme['created_at'])
        
        return [Scheme(**scheme) for scheme in schemes_list]
    except Exception as e:
        logger.error(f"Error fetching schemes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/schemes/{scheme_id}", response_model=Scheme)
async def get_scheme(scheme_id: str):
    """Get a specific scheme by ID"""
    try:
        scheme = await db.schemes.find_one({"scheme_id": scheme_id}, {"_id": 0})
        if not scheme:
            raise HTTPException(status_code=404, detail="Scheme not found")
        
        if isinstance(scheme.get('created_at'), str):
            scheme['created_at'] = datetime.fromisoformat(scheme['created_at'])
        
        return Scheme(**scheme)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching scheme: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/schemes", response_model=Scheme)
async def create_scheme(scheme_data: SchemeCreate):
    """Create a new scheme (Admin only)"""
    try:
        scheme = Scheme(**scheme_data.model_dump())
        
        scheme_dict = scheme.model_dump()
        scheme_dict['created_at'] = scheme_dict['created_at'].isoformat()
        
        await db.schemes.insert_one(scheme_dict)
        
        return scheme
    except Exception as e:
        logger.error(f"Error creating scheme: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.put("/schemes/{scheme_id}", response_model=Scheme)
async def update_scheme(scheme_id: str, scheme_data: SchemeCreate):
    """Update an existing scheme (Admin only)"""
    try:
        scheme = Scheme(scheme_id=scheme_id, **scheme_data.model_dump())
        
        scheme_dict = scheme.model_dump()
        scheme_dict['created_at'] = scheme_dict['created_at'].isoformat()
        
        result = await db.schemes.update_one(
            {"scheme_id": scheme_id},
            {"$set": scheme_dict}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Scheme not found")
        
        return scheme
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating scheme: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/schemes/{scheme_id}")
async def delete_scheme(scheme_id: str):
    """Delete a scheme (Admin only)"""
    try:
        result = await db.schemes.delete_one({"scheme_id": scheme_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Scheme not found")
        
        return {"message": "Scheme deleted successfully", "scheme_id": scheme_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting scheme: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Session Management
@api_router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Retrieve session details"""
    try:
        session = await db.sessions.find_one({"session_id": session_id}, {"_id": 0})
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics
@api_router.get("/analytics/overview")
async def get_analytics_overview():
    """Get analytics overview (Admin only)"""
    try:
        total_sessions = await db.sessions.count_documents({})
        total_schemes = await db.schemes.count_documents({})
        
        # Get recent sessions
        recent_sessions_cursor = db.sessions.find({}, {"_id": 0}).sort("created_at", -1).limit(10)
        recent_sessions = await recent_sessions_cursor.to_list(length=10)
        
        # Language distribution
        language_pipeline = [
            {"$group": {"_id": "$language", "count": {"$sum": 1}}}
        ]
        language_dist = await db.sessions.aggregate(language_pipeline).to_list(length=100)
        
        return {
            "total_sessions": total_sessions,
            "total_schemes": total_schemes,
            "recent_sessions": recent_sessions[:5],
            "language_distribution": language_dist
        }
    except Exception as e:
        logger.error(f"Error fetching analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Speech-to-Text endpoint using OpenAI Whisper
@api_router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...), language: str = "en"):
    """Transcribe audio file to text using OpenAI Whisper"""
    try:
        from emergentintegrations.llm.openai import OpenAISpeechToText
        
        stt = OpenAISpeechToText(api_key=os.getenv("EMERGENT_LLM_KEY"))
        
        # Read file content
        audio_content = await file.read()
        
        # Save temporarily
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            f.write(audio_content)
        
        # Transcribe
        with open(temp_path, "rb") as audio_file:
            response = await stt.transcribe(
                file=audio_file,
                model="whisper-1",
                response_format="json",
                language=language if language != "en" else None
            )
        
        # Clean up
        os.remove(temp_path)
        
        return {
            "text": response.text,
            "language": language
        }
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")

# Initialize sample schemes
@api_router.post("/admin/init_schemes")
async def initialize_sample_schemes():
    """Initialize database with sample schemes"""
    try:
        sample_schemes = [
            {
                "scheme_name": "Pradhan Mantri Matru Vandana Yojana (PMMVY)",
                "scheme_type": "Maternity Benefit",
                "target_group": "Pregnant Women and Lactating Mothers",
                "age_range": {"min": 19, "max": 45},
                "income_limit": None,
                "location": ["All India"],
                "education_requirement": None,
                "category": ["Health", "Maternity"],
                "documents_required": ["Aadhar Card", "Bank Account", "MCP Card"],
                "benefits": ["Rs. 5000 cash benefit", "Nutritional support", "Institutional delivery"],
                "application_process": "Apply through Anganwadi Centers or online portal",
                "deadline": None,
                "ministry": "Ministry of Women and Child Development",
                "tags": ["maternity", "health", "cash_benefit"],
                "language_support": ["Hindi", "English", "Regional Languages"],
                "description": "Cash benefit for pregnant and lactating mothers for first live birth"
            },
            {
                "scheme_name": "Beti Bachao Beti Padhao",
                "scheme_type": "Girl Child Education",
                "target_group": "Girl Children and Parents",
                "age_range": {"min": 0, "max": 21},
                "income_limit": None,
                "location": ["All India"],
                "education_requirement": None,
                "category": ["Education", "Girl Child"],
                "documents_required": ["Birth Certificate", "Aadhar Card", "School Enrollment"],
                "benefits": ["Education grants", "Awareness campaigns", "Financial incentives"],
                "application_process": "Register at birth and enroll in educational institutions",
                "deadline": None,
                "ministry": "Ministry of Women and Child Development",
                "tags": ["girl_child", "education", "empowerment"],
                "language_support": ["Hindi", "English", "Regional Languages"],
                "description": "Campaign to address declining Child Sex Ratio and promote girls' education"
            },
            {
                "scheme_name": "Mahila Shakti Kendra",
                "scheme_type": "Women Empowerment",
                "target_group": "Women in Rural Areas",
                "age_range": {"min": 18, "max": 60},
                "income_limit": None,
                "location": ["All India"],
                "education_requirement": None,
                "category": ["Empowerment", "Skill Development"],
                "documents_required": ["Aadhar Card", "Address Proof"],
                "benefits": ["Skill training", "Employment support", "Community engagement"],
                "application_process": "Contact local Mahila Shakti Kendra",
                "deadline": None,
                "ministry": "Ministry of Women and Child Development",
                "tags": ["empowerment", "skill_development", "rural_women"],
                "language_support": ["Hindi", "English", "Regional Languages"],
                "description": "Empower rural women through community participation and skill development"
            },
            {
                "scheme_name": "Sukanya Samriddhi Yojana",
                "scheme_type": "Savings Scheme",
                "target_group": "Girl Children",
                "age_range": {"min": 0, "max": 10},
                "income_limit": None,
                "location": ["All India"],
                "education_requirement": None,
                "category": ["Finance", "Girl Child"],
                "documents_required": ["Birth Certificate", "Aadhar Card", "Parent ID"],
                "benefits": ["High interest rate", "Tax benefits", "Long-term savings"],
                "application_process": "Open account at Post Office or authorized banks",
                "deadline": None,
                "ministry": "Ministry of Finance",
                "tags": ["savings", "girl_child", "financial_security"],
                "language_support": ["Hindi", "English", "Regional Languages"],
                "description": "Small deposit scheme for the girl child offering high interest rates"
            },
            {
                "scheme_name": "Support to Training and Employment Programme (STEP)",
                "scheme_type": "Skill Training",
                "target_group": "Women in Traditional Sectors",
                "age_range": {"min": 18, "max": 55},
                "income_limit": 200000,
                "location": ["All India"],
                "education_requirement": None,
                "category": ["Skill Development", "Employment"],
                "documents_required": ["Aadhar Card", "Income Certificate", "Address Proof"],
                "benefits": ["Skill training", "Employment opportunities", "Market linkages"],
                "application_process": "Apply through implementing organizations",
                "deadline": None,
                "ministry": "Ministry of Women and Child Development",
                "tags": ["skill_training", "employment", "traditional_sectors"],
                "language_support": ["Hindi", "English", "Regional Languages"],
                "description": "Upgrade skills and provide employment to women in traditional sectors"
            }
        ]
        
        for scheme_data in sample_schemes:
            scheme = Scheme(**scheme_data)
            scheme_dict = scheme.model_dump()
            scheme_dict['created_at'] = scheme_dict['created_at'].isoformat()
            
            # Check if scheme already exists
            existing = await db.schemes.find_one({"scheme_name": scheme.scheme_name})
            if not existing:
                await db.schemes.insert_one(scheme_dict)
        
        return {"message": f"Initialized {len(sample_schemes)} sample schemes", "count": len(sample_schemes)}
    except Exception as e:
        logger.error(f"Error initializing schemes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include router in app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
