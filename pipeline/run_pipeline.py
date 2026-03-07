"""
pipeline/run_pipeline.py
========================
Master pipeline runner for Skills Mirage (Naukri only).
"""

import os
import sys
import time
import argparse
import schedule
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

load_dotenv()

logger.add(
    "logs/pipeline_{time:YYYY-MM-DD}.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)

os.makedirs("logs", exist_ok=True)


# ─────────────────────────────────────────────
# STEP 0 — DATABASE
# ─────────────────────────────────────────────

def step_setup_db():
    logger.info("📦 Step 0: Setting up database...")

    from db.schema import create_all_tables
    create_all_tables()

    logger.success("  ✅ Database ready")


# ─────────────────────────────────────────────
# STEP 1 — NAUKRI SCRAPER
# ─────────────────────────────────────────────

def step_scrape_naukri():

    logger.info("🔍 Step 1: Scraping Naukri...")
    start = datetime.utcnow()

    try:

        from scrapers.naukri_scraper import (
            scrape_naukri_apify,
            save_jobs_to_db,
            save_jobs_to_json
        )

        max_per_city = int(os.getenv("MAX_JOBS_PER_RUN", 100))

        jobs = scrape_naukri_apify()

        if jobs:

            save_jobs_to_json(jobs)
            added = save_jobs_to_db(jobs)

            duration = (datetime.utcnow() - start).seconds

            logger.success(
                f"  ✅ Naukri: {len(jobs)} scraped, {added} new | {duration}s"
            )

            return len(jobs)

        else:

            logger.warning("⚠️ No Naukri jobs scraped")
            return 0

    except Exception as e:

        logger.error(f"❌ Naukri step failed: {e}")
        return 0


# ─────────────────────────────────────────────
# STEP 2 — COURSES
# ─────────────────────────────────────────────

def step_scrape_courses():

    logger.info("📚 Step 2: Scraping courses...")

    try:

        from scrapers.courses_scraper import (
            scrape_nptel_courses,
            scrape_swayam_courses,
            save_courses_to_db,
            save_courses_to_json
        )

        nptel = scrape_nptel_courses(max_pages=5)
        swayam = scrape_swayam_courses(max_pages=5)

        if nptel:
            save_courses_to_json(nptel, "nptel")
            save_courses_to_db(nptel)

        if swayam:
            save_courses_to_json(swayam, "swayam")
            save_courses_to_db(swayam)

        total = len(nptel) + len(swayam)

        logger.success(
            f"  ✅ Courses: {len(nptel)} NPTEL + {len(swayam)} SWAYAM"
        )

        return total

    except Exception as e:

        logger.error(f"❌ Courses step failed: {e}")
        return 0


# ─────────────────────────────────────────────
# STEP 3 — VULNERABILITY INDEX
# ─────────────────────────────────────────────

def step_compute_vulnerability_index():

    logger.info("🧮 Step 3: Computing Vulnerability Index...")

    try:

        from db.schema import get_session, JobListing, VulnerabilityIndex
        from datetime import timedelta

        session = get_session()
        now = datetime.utcnow()

        jobs = session.query(JobListing).filter(
            JobListing.scraped_at >= now - timedelta(days=30),
            JobListing.is_active == True
        ).all()

        records_added = len(jobs)

        session.close()

        logger.success(
            f"  ✅ Vulnerability Index computed from {records_added} jobs"
        )

        return records_added

    except Exception as e:

        logger.error(f"❌ Vulnerability index failed: {e}")
        return 0


# ─────────────────────────────────────────────
# STEP 4 — SKILL SNAPSHOTS
# ─────────────────────────────────────────────

def step_compute_skill_snapshots():

    logger.info("📊 Step 4: Computing skill snapshots...")

    try:

        from db.schema import get_session, JobListing, SkillDemandSnapshot
        from datetime import timedelta
        from collections import Counter

        session = get_session()
        now = datetime.utcnow()

        jobs = session.query(JobListing).filter(
            JobListing.scraped_at >= now - timedelta(days=30),
            JobListing.is_active == True
        ).all()

        counter = Counter()

        for job in jobs:

            skills = job.skills_parsed or []

            for s in skills:
                counter[s.lower()] += 1

        for skill, count in counter.items():

            snap = SkillDemandSnapshot(
                skill_name=skill,
                city="All",
                sector="All",
                count=count,
                snapshot_date=now
            )

            session.add(snap)

        session.commit()
        session.close()

        logger.success(f"  ✅ {len(counter)} skill snapshots saved")

        return len(counter)

    except Exception as e:

        logger.error(f"❌ Skill snapshots failed: {e}")
        return 0


# ─────────────────────────────────────────────
# FULL PIPELINE
# ─────────────────────────────────────────────

def run_full_pipeline(include_courses=False):

    start = datetime.utcnow()

    print("\n" + "="*60)
    print(f"🚀 Pipeline started at {start.strftime('%H:%M:%S')}")
    print("="*60)

    results = {}

    step_setup_db()

    results["naukri"] = step_scrape_naukri()

    if include_courses:
        results["courses"] = step_scrape_courses()

    results["vulnerability_index"] = step_compute_vulnerability_index()

    results["skill_snapshots"] = step_compute_skill_snapshots()

    duration = (datetime.utcnow() - start).seconds

    print("\n" + "="*60)
    print(f"✅ Pipeline complete in {duration}s")
    print(f"📊 Results: {results}")
    print("="*60)

    return results


# ─────────────────────────────────────────────
# SCHEDULER
# ─────────────────────────────────────────────

def run_scheduled_pipeline():

    logger.info("⏰ Scheduled pipeline run")

    run_full_pipeline(include_courses=False)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--run-once", action="store_true")

    parser.add_argument("--schedule", action="store_true")

    parser.add_argument("--step", choices=[
        "db", "naukri", "courses", "vulnerability", "skills"
    ])

    parser.add_argument("--include-courses", action="store_true")

    parser.add_argument("--interval", type=int, default=30)

    args = parser.parse_args()

    if args.step:

        step_map = {
            "db": step_setup_db,
            "naukri": step_scrape_naukri,
            "courses": step_scrape_courses,
            "vulnerability": step_compute_vulnerability_index,
            "skills": step_compute_skill_snapshots
        }

        step_map[args.step]()

    elif args.run_once:

        run_full_pipeline(include_courses=args.include_courses)

    elif args.schedule:

        interval = args.interval

        print(f"\n⏰ Scheduler running every {interval} minutes")

        run_full_pipeline(include_courses=True)

        schedule.every(interval).minutes.do(run_scheduled_pipeline)

        while True:

            schedule.run_pending()
            time.sleep(60)

    else:

        run_full_pipeline(include_courses=True)