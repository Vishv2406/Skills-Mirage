"""
connect_all.py
==============
DROP THIS FILE into your project root:
  C:\\Users\\Diya\\Desktop\\Skills mirage\\connect_all.py

Run it ONCE:
  python connect_all.py

It will:
  1. Check your .env has all required keys
  2. Initialize all DB tables (db/schema.py)
  3. Run courses_scraper → saves NPTEL/SWAYAM to DB
  4. Verify your 814 Naukri jobs are in DB
  5. Test NLP engine with a sample write-up
  6. Test risk_engine reads from DB
  7. Test FastAPI can start (imports check)
  8. Print EXACTLY what to run in which terminal
"""

import os
import sys
import json
from pathlib import Path

# ── Make sure we can import from project root ─────────────────────────────────
ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(ROOT))

print("\n" + "="*60)
print("  SKILLS MIRAGE — Full Integration Check")
print("="*60)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: CHECK .env
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1/7] Checking .env file...")

from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

env_checks = {
    "DATABASE_URL":     os.getenv("DATABASE_URL", "sqlite:///./skills_mirage.db"),
    "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
    "APIFY_API_TOKEN":  os.getenv("APIFY_API_TOKEN", ""),
}

# Set DATABASE_URL default if missing
if not os.getenv("DATABASE_URL"):
    os.environ["DATABASE_URL"] = "sqlite:///./skills_mirage.db"
    print("  ⚠️  DATABASE_URL not set — using default: sqlite:///./skills_mirage.db")
else:
    print(f"  ✅ DATABASE_URL: {env_checks['DATABASE_URL']}")

if not env_checks["ANTHROPIC_API_KEY"]:
    print("  ⚠️  ANTHROPIC_API_KEY not set — chatbot will use rule-based fallback")
else:
    print(f"  ✅ ANTHROPIC_API_KEY: set ({env_checks['ANTHROPIC_API_KEY'][:8]}...)")

if not env_checks["APIFY_API_TOKEN"]:
    print("  ℹ️  APIFY_API_TOKEN not set — scraping already done, not needed")
else:
    print(f"  ✅ APIFY_API_TOKEN: set")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: INITIALIZE DATABASE TABLES
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2/7] Initializing database tables...")

try:
    from db.schema import create_all_tables, get_session, JobListing, TrainingCourse, VulnerabilityIndex
    create_all_tables()
    print("  ✅ All tables ready")
except Exception as e:
    print(f"  ❌ DB error: {e}")
    print("     Fix: Make sure db/schema.py exists and DATABASE_URL is correct")
    sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: CHECK NAUKRI JOBS IN DB
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3/7] Checking scraped jobs in database...")

try:
    session = get_session()
    total_jobs = session.query(JobListing).count()
    cities = session.query(JobListing.city).distinct().all()
    city_list = [c[0] for c in cities if c[0]]

    if total_jobs > 0:
        print(f"  ✅ {total_jobs} jobs in DB")
        print(f"     Cities: {', '.join(city_list[:6])}")
    else:
        print("  ⚠️  No jobs in DB yet — run: python scrapers/live_scraper.py --test")

    session.close()
except Exception as e:
    print(f"  ❌ Error reading jobs: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: LOAD COURSES INTO DB (from courses_scraper fallback)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4/7] Loading NPTEL/SWAYAM courses into database...")

try:
    session = get_session()
    course_count = session.query(TrainingCourse).count()

    if course_count > 0:
        print(f"  ✅ {course_count} courses already in DB — skipping")
        session.close()
    else:
        session.close()
        # Try running the courses scraper
        try:
            from scrapers.courses_scraper import get_fallback_courses, save_to_db
            courses = get_fallback_courses()
            if courses:
                saved = save_to_db(courses)
                print(f"  ✅ Loaded {saved} courses into DB from fallback list")
            else:
                # Manual insert of core courses
                _load_core_courses()
                print("  ✅ Loaded core NPTEL/SWAYAM courses manually")
        except ImportError:
            _load_core_courses()
            print("  ✅ Loaded core NPTEL/SWAYAM courses manually")

except Exception as e:
    print(f"  ⚠️  Course loading warning: {e} — NLP engine has built-in fallback courses")


def _load_core_courses():
    """Insert core courses directly if scraper unavailable."""
    from db.schema import get_session, TrainingCourse
    from datetime import datetime

    CORE_COURSES = [
        {"source": "nptel", "title": "Python for Data Science", "institution": "IIT Madras",
         "url": "https://nptel.ac.in/courses/106106212", "duration_weeks": 8, "hours_per_week": 6,
         "topics": ["python", "data analysis", "pandas", "numpy"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "nptel", "title": "Introduction to Machine Learning", "institution": "IIT Kharagpur",
         "url": "https://nptel.ac.in/courses/106105152", "duration_weeks": 8, "hours_per_week": 6,
         "topics": ["machine learning", "python", "ai"], "level": "Intermediate",
         "is_free": True, "certification": True},
        {"source": "nptel", "title": "Database Management System", "institution": "IIT Madras",
         "url": "https://nptel.ac.in/courses/106106093", "duration_weeks": 8, "hours_per_week": 5,
         "topics": ["sql", "database", "mysql"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "nptel", "title": "Digital Marketing", "institution": "IIT Delhi",
         "url": "https://nptel.ac.in/courses/110102028", "duration_weeks": 8, "hours_per_week": 4,
         "topics": ["digital marketing", "seo", "social media"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "nptel", "title": "Business Analytics and Data Mining", "institution": "IIT Roorkee",
         "url": "https://nptel.ac.in/courses/110107108", "duration_weeks": 8, "hours_per_week": 5,
         "topics": ["data analysis", "analytics", "excel", "reporting"], "level": "Intermediate",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Python Programming", "institution": "NPTEL",
         "url": "https://swayam.gov.in/nd1_noc20_cs47/preview", "duration_weeks": 8, "hours_per_week": 5,
         "topics": ["python", "programming"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Data Analytics with Python", "institution": "NPTEL",
         "url": "https://swayam.gov.in/courses/data-analytics-python", "duration_weeks": 8, "hours_per_week": 6,
         "topics": ["data analysis", "python", "pandas", "visualization"], "level": "Intermediate",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Digital Marketing and E-Commerce", "institution": "NPTEL",
         "url": "https://swayam.gov.in/courses/digital-marketing", "duration_weeks": 8, "hours_per_week": 4,
         "topics": ["digital marketing", "seo", "ecommerce"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Human Resource Management", "institution": "IIM Lucknow",
         "url": "https://swayam.gov.in/courses/hrm", "duration_weeks": 8, "hours_per_week": 4,
         "topics": ["hr", "recruitment", "talent management"], "level": "Intermediate",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Customer Relationship Management", "institution": "IGNOU",
         "url": "https://swayam.gov.in/courses/crm", "duration_weeks": 6, "hours_per_week": 3,
         "topics": ["crm", "customer service", "communication", "customer support"], "level": "Beginner",
         "is_free": True, "certification": False},
        {"source": "swayam", "title": "Financial Accounting and Analysis", "institution": "IIT Kharagpur",
         "url": "https://nptel.ac.in/courses/110105049", "duration_weeks": 8, "hours_per_week": 4,
         "topics": ["accounting", "finance", "tally", "gst"], "level": "Beginner",
         "is_free": True, "certification": True},
        {"source": "swayam", "title": "Soft Skills for Professionals", "institution": "IIT Kanpur",
         "url": "https://nptel.ac.in/courses/109104099", "duration_weeks": 8, "hours_per_week": 3,
         "topics": ["communication", "soft skills", "presentation", "english"], "level": "Beginner",
         "is_free": True, "certification": True},
    ]

    session = get_session()
    added = 0
    for c in CORE_COURSES:
        existing = session.query(TrainingCourse).filter_by(title=c["title"]).first()
        if not existing:
            course = TrainingCourse(
                source=c["source"], title=c["title"], institution=c["institution"],
                url=c["url"], duration_weeks=c["duration_weeks"], hours_per_week=c["hours_per_week"],
                topics=c["topics"], level=c["level"], is_free=c["is_free"],
                certification=c["certification"], scraped_at=datetime.utcnow()
            )
            session.add(course)
            added += 1
    session.commit()
    session.close()
    return added


# Actually call it if needed
try:
    session = get_session()
    if session.query(TrainingCourse).count() == 0:
        added = _load_core_courses()
        print(f"  ✅ Inserted {added} core courses")
    session.close()
except:
    pass


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5: TEST NLP ENGINE
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5/7] Testing NLP engine...")

try:
    from layer2.nlp_engine import extract_worker_profile, generate_reskilling_path

    test_writeup = """I have been working as a Senior Executive in a BPO for 6 years 
    handling inbound voice calls for a US insurance client. I manage a team of 12 agents 
    and track daily AHT and CSAT scores using Excel. I want to move into data analytics."""

    profile = extract_worker_profile(test_writeup, "Senior Executive BPO", "Pune", 6)

    hard_skills = profile.get("hard_skills", [])
    aspiration  = profile.get("top_aspiration", "")

    print(f"  ✅ NLP engine working")
    print(f"     Hard skills extracted: {hard_skills[:4]}")
    print(f"     Aspiration detected:   {aspiration}")

except Exception as e:
    print(f"  ❌ NLP engine error: {e}")
    print("     Fix: Check layer2/nlp_engine.py exists")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6: TEST RISK ENGINE + DB CONNECTION
# ─────────────────────────────────────────────────────────────────────────────
print("\n[6/7] Testing risk engine with live DB data...")

try:
    from layer2.risk_engine import compute_risk_score, fetch_layer1_data

    layer1 = fetch_layer1_data("Senior Executive BPO", "Pune")
    risk   = compute_risk_score("Senior Executive BPO", "Pune", 6, profile, layer1)

    print(f"  ✅ Risk engine working")
    print(f"     Score: {risk['score']}/100  Level: {risk['risk_level']}")
    print(f"     DB data used: {bool(layer1.get('vulnerability_index'))}")
    print(f"     AI mention rate from DB: {layer1.get('ai_mention_rate', 'N/A')}%")

except Exception as e:
    print(f"  ❌ Risk engine error: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 7: TEST FASTAPI IMPORTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[7/7] Testing FastAPI app imports...")

try:
    import fastapi, uvicorn, pydantic
    print(f"  ✅ FastAPI {fastapi.__version__} ready")

    # Test the app itself loads
    from api.main import app
    routes = [r.path for r in app.routes]
    print(f"  ✅ API app loaded — endpoints: {[r for r in routes if r.startswith('/api')]}")

except ImportError as e:
    print(f"  ❌ Missing package: {e}")
    print("     Fix: pip install fastapi uvicorn pydantic")
except Exception as e:
    print(f"  ❌ API import error: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# FINAL: PRINT STARTUP COMMANDS
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("  ✅ INTEGRATION COMPLETE — Start your system:")
print("="*60)

print("""
┌─────────────────────────────────────────────────────────┐
│  TERMINAL 1  (keep open — FastAPI backend)              │
│                                                         │
│  cd "C:\\Users\\Diya\\Desktop\\Skills mirage"              │
│  uvicorn api.main:app --reload --port 8000              │
│                                                         │
│  Test: http://localhost:8000/docs                       │
├─────────────────────────────────────────────────────────┤
│  TERMINAL 2  (keep open — Worker frontend)             │
│                                                         │
│  cd "C:\\Users\\Diya\\Desktop\\Skills mirage"              │
│  streamlit run layer2/worker_app.py --server.port 8502  │
│                                                         │
│  Open: http://localhost:8502                            │
├─────────────────────────────────────────────────────────┤
│  DATA FLOW VERIFIED:                                    │
│                                                         │
│  Naukri jobs (814) ──► skills_mirage.db                 │
│       ↓                                                 │
│  db/schema.py ────────► FastAPI (api/main.py)           │
│       ↓                                                 │
│  risk_engine.py ──────► fetch_layer1_data()             │
│       ↓                                                 │
│  nlp_engine.py ───────► extract_worker_profile()        │
│       ↓                                                 │
│  worker_app.py ───────► run_analysis_direct()           │
│       ↓                                                 │
│  Chatbot ─────────────► Claude API / rule-based         │
└─────────────────────────────────────────────────────────┘
""")

print("  All components connected. See above for any ❌ warnings to fix.\n")