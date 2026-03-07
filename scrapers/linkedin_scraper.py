import os
import requests
import time
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

APIFY_TOKEN = os.getenv("APIFY_API_TOKEN")
ACTOR_ID = os.getenv("APIFY_LINKEDIN_ACTOR")

CITIES = [
    "Mumbai",
    "Delhi",
    "Bangalore",
    "Pune"
]

QUERIES = [
    "BPO",
    "data analyst",
    "software developer"
]


def scrape_linkedin_apify():

    all_jobs = []

    for city in CITIES:

        for query in QUERIES:

            try:

                logger.info(f"🔍 LinkedIn: '{query}' in {city}")

                url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs?token={APIFY_TOKEN}"

                payload = {
                    "keywords": query,
                    "location": city,
                    "maxItems": 20
                }

                response = requests.post(url, json=payload)

                run_data = response.json()

                dataset_id = run_data["data"]["defaultDatasetId"]

                dataset_url = f"https://api.apify.com/v2/datasets/{dataset_id}/items"

                items = requests.get(dataset_url).json()

                all_jobs.extend(items)

                logger.info(f"   ✅ {len(items)} jobs collected")

                time.sleep(2)

            except Exception as e:

                logger.error(f"   ❌ {query} in {city}: {e}")

    logger.info(f"\n📊 Total LinkedIn jobs: {len(all_jobs)}")

    return all_jobs


def save_jobs_to_db(session, jobs):

    from db.schema import JobListing
    from datetime import datetime

    saved = 0

    for job in jobs:

        try:

            job_entry = JobListing(
                title=job.get("title", ""),
                company=job.get("company", ""),
                location=job.get("location", ""),
                description=job.get("description", ""),
                source="linkedin",
                scraped_at=datetime.utcnow()
            )

            session.add(job_entry)
            saved += 1

        except Exception:
            continue

    session.commit()

    return saved