"""
Seed the database with demo data.
Run inside the backend container:
  python seed.py
"""
import asyncio
import re
from database import engine, AsyncSessionLocal, create_tables, Base
from models.user import User, UserRole
from models.ai_model import AIModel, ModelCategory, ModelStatus
from security import hash_password


def slug(name: str, suffix: str = "") -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"{base}-{suffix}" if suffix else base


USERS = [
    {"email": "admin@demo.com", "username": "admin", "full_name": "Ahmed Abdelmalak",
     "password": "Admin@2026", "role": UserRole.admin},
    {"email": "dev@demo.com", "username": "ai_developer", "full_name": "Ahmed Abdelmalak",
     "password": "Dev@2026", "role": UserRole.developer},
    {"email": "user@demo.com", "username": "regular_user", "full_name": "Ahmed Abdelmalak",
     "password": "User@2026", "role": UserRole.user},
]

MODELS = [
    {
        "name": "GPT-Text Summarizer",
        "short_description": "Blazing-fast abstractive text summarization powered by transformer architecture.",
        "description": "Our GPT-Text Summarizer uses a fine-tuned transformer model to produce concise, accurate summaries of long-form content. Supports up to 10,000 token input and delivers human-quality output in under 500ms.",
        "category": ModelCategory.nlp,
        "tags": ["summarization", "nlp", "transformer", "gpt"],
        "price": 0.0,
        "is_featured": True,
        "tech_stack": ["PyTorch", "Transformers", "FastAPI"],
        "example_input": "The European Space Agency is planning to launch a new Mars mission...",
        "example_output": "ESA plans a Mars mission with advanced robotics to search for water ice.",
        "average_rating": 4.8,
        "rating_count": 243,
        "total_downloads": 15200,
        "license_type": "MIT",
        "version": "2.1.0",
        "free_trial_limit": 10,
    },
    {
        "name": "VisionAI Object Detector",
        "short_description": "Real-time object detection with 98.5% mAP using YOLOv9 architecture.",
        "description": "State-of-the-art object detection supporting 80+ object classes. Optimized for both real-time video streams and batch image processing. Returns bounding boxes, confidence scores, and class labels in JSON format.",
        "category": ModelCategory.vision,
        "tags": ["object-detection", "yolo", "computer-vision", "real-time"],
        "price": 49.99,
        "is_featured": True,
        "tech_stack": ["PyTorch", "CUDA", "OpenCV", "TensorRT"],
        "example_input": "Image of a city street scene",
        "example_output": '{"objects": [{"class": "car", "confidence": 0.97, "bbox": [120, 45, 380, 210]}]}',
        "average_rating": 4.9,
        "rating_count": 187,
        "total_downloads": 8900,
        "license_type": "Commercial",
        "version": "9.0.2",
        "free_trial_limit": 5,
    },
    {
        "name": "CodeGen Pro",
        "short_description": "Write production-ready code in 20+ languages from natural language descriptions.",
        "description": "CodeGen Pro is trained on 50B+ tokens of high-quality code. It handles everything from simple utility functions to complex API integrations, complete with docstrings and unit test generation.",
        "category": ModelCategory.code,
        "tags": ["code-generation", "python", "javascript", "typescript", "rust"],
        "price": 29.99,
        "is_featured": True,
        "tech_stack": ["DeepSeek", "VLLM", "FastAPI"],
        "example_input": "Write a Python async function to fetch weather data from OpenWeatherMap API",
        "example_output": "async def get_weather(city: str, api_key: str) -> dict:\n    async with httpx.AsyncClient() as c:\n        r = await c.get(f'...')\n        return r.json()",
        "average_rating": 4.7,
        "rating_count": 312,
        "total_downloads": 22100,
        "license_type": "Commercial",
        "version": "3.5.0",
        "free_trial_limit": 8,
    },
    {
        "name": "SentimentScope",
        "short_description": "Multi-label sentiment analysis with emotion detection for social media and reviews.",
        "description": "SentimentScope classifies text into positive, negative, and neutral, while also detecting 8 fine-grained emotions. Perfect for brand monitoring, customer feedback analysis, and social media intelligence.",
        "category": ModelCategory.nlp,
        "tags": ["sentiment", "emotion", "classification", "social-media"],
        "price": 0.0,
        "is_featured": False,
        "tech_stack": ["BERT", "HuggingFace", "FastAPI"],
        "example_input": "I absolutely love this product! It changed my life.",
        "example_output": '{"sentiment": "positive", "score": 0.98, "emotions": {"joy": 0.92, "trust": 0.85}}',
        "average_rating": 4.6,
        "rating_count": 129,
        "total_downloads": 34500,
        "license_type": "MIT",
        "version": "1.3.0",
        "free_trial_limit": 20,
    },
    {
        "name": "AudioTranscribe Ultra",
        "short_description": "99.2% accurate speech-to-text with speaker diarization and timestamps.",
        "description": "Powered by Whisper Large V3 with custom fine-tuning, AudioTranscribe Ultra handles accents, technical jargon, and noisy environments. Supports 50+languages and provides word-level timestamps.",
        "category": ModelCategory.audio,
        "tags": ["speech-to-text", "transcription", "whisper", "diarization"],
        "price": 19.99,
        "is_featured": False,
        "tech_stack": ["Whisper", "PyTorch", "CUDA"],
        "example_input": "audio_file.mp3 (45 seconds)",
        "example_output": '{"transcript": "Hello, welcome to...", "segments": [...], "language": "en"}',
        "average_rating": 4.9,
        "rating_count": 98,
        "total_downloads": 7800,
        "license_type": "Commercial",
        "version": "3.0.1",
        "free_trial_limit": 3,
    },
    {
        "name": "DataInsight Analytics",
        "short_description": "Automated EDA, anomaly detection, and predictive analytics for tabular data.",
        "description": "Upload your CSV or connect your database and DataInsight generates automatic exploratory data analysis reports, detects anomalies using isolation forests, and builds predictive models with AutoML.",
        "category": ModelCategory.data,
        "tags": ["analytics", "eda", "anomaly-detection", "automl", "tabular"],
        "price": 39.99,
        "is_featured": False,
        "tech_stack": ["scikit-learn", "Pandas", "AutoML", "FastAPI"],
        "example_input": "CSV with 10,000 rows of sales data",
        "example_output": "Interactive EDA report + anomaly flags + 30-day sales forecast",
        "average_rating": 4.5,
        "rating_count": 67,
        "total_downloads": 4300,
        "license_type": "Commercial",
        "version": "2.0.0",
        "free_trial_limit": 2,
    },
    {
        "name": "MultiModal GPT-Vision",
        "short_description": "Unified text+image understanding: describe, analyze, and question images with AI.",
        "description": "Combining vision encoders with large language models, this multimodal system can answer questions about images, generate detailed captions, compare images, and extract text from photos (OCR).",
        "category": ModelCategory.multimodal,
        "tags": ["vision", "multimodal", "gpt", "ocr", "vqa"],
        "price": 59.99,
        "is_featured": True,
        "tech_stack": ["GPT-4V", "CLIP", "FastAPI"],
        "example_input": "Image of a chart + question: 'What is the highest value in Q3?'",
        "example_output": "The highest value in Q3 is $2.4M, shown in the July column.",
        "average_rating": 4.8,
        "rating_count": 155,
        "total_downloads": 11200,
        "license_type": "Commercial",
        "version": "1.5.0",
        "free_trial_limit": 3,
    },
    {
        "name": "NLP Translator Pro",
        "short_description": "Neural machine translation for 120 languages with domain adaptation.",
        "description": "Enterprise-grade translation model trained on 200B parallel sentence pairs. Supports domain-specific fine-tuning for legal, medical, and technical content. Delivers BLEU scores exceeding Google Translate on specialized domains.",
        "category": ModelCategory.nlp,
        "tags": ["translation", "multilingual", "nmt", "language"],
        "price": 14.99,
        "is_featured": False,
        "tech_stack": ["mBART", "Transformers", "CUDA"],
        "example_input": "Translate to French: The deadline is tomorrow at 5 PM.",
        "example_output": "La date limite est demain à 17h00.",
        "average_rating": 4.4,
        "rating_count": 203,
        "total_downloads": 19800,
        "license_type": "Commercial",
        "version": "4.2.1",
        "free_trial_limit": 15,
    },
]


async def seed():
    await create_tables()

    async with AsyncSessionLocal() as db:
        # Check if already seeded
        from sqlalchemy import select
        existing = await db.execute(select(User).where(User.email == "admin@demo.com"))
        if existing.scalar_one_or_none():
            print("✅ Database already seeded. Skipping.")
            return

        print("🌱 Seeding database...")

        # Create users
        created_users = {}
        for u_data in USERS:
            user = User(
                email=u_data["email"],
                username=u_data["username"],
                full_name=u_data["full_name"],
                hashed_password=hash_password(u_data["password"]),
                role=u_data["role"],
                is_active=True,
                is_verified=True,
            )
            db.add(user)
            created_users[u_data["username"]] = user
        await db.flush()

        developer = created_users["ai_developer"]

        # Create models
        for m_data in MODELS:
            model_slug = slug(m_data["name"], str(developer.id)[:6])
            total_rev = m_data["price"] * m_data["total_downloads"] * 0.3  # simulate

            ai_model = AIModel(
                name=m_data["name"],
                slug=model_slug,
                short_description=m_data["short_description"],
                description=m_data["description"],
                category=m_data["category"],
                tags=m_data["tags"],
                price=m_data["price"],
                is_featured=m_data["is_featured"],
                tech_stack=m_data["tech_stack"],
                example_input=m_data.get("example_input"),
                example_output=m_data.get("example_output"),
                average_rating=m_data["average_rating"],
                rating_count=m_data["rating_count"],
                total_downloads=m_data["total_downloads"],
                total_revenue=round(total_rev, 2),
                license_type=m_data["license_type"],
                version=m_data["version"],
                free_trial_limit=m_data["free_trial_limit"],
                status=ModelStatus.approved,
                developer_id=developer.id,
            )
            db.add(ai_model)

        await db.commit()
        print("✅ Seed complete!")
        print("\nDemo accounts:")
        for u in USERS:
            print(f"  {u['email']} / {u['password']} ({u['role'].value})")


if __name__ == "__main__":
    asyncio.run(seed())
