from playwright.sync_api import sync_playwright
from time import sleep
import asyncio
import aiohttp
import requests
from datetime import date
from pydantic import BaseModel
import json


class Offering(BaseModel):
    crse_offer_nbr: str
    careers: list[str]


class Course(BaseModel):
    acad_career: str
    catalog_nbr: str
    descr: str
    crse_id: str
    crse_offer_nbr: str
    effdt: date
    has_open_terms: bool
    multipleOfferings: bool
    offerings: list[Offering]

async def fetch(session: aiohttp.ClientSession, url):
    async with session.get(url) as response:
        # Use await response.json() if you're hitting an API
        try :
            return await response.json()
        except : 
            print(url)
            return {}

def get_clases():
    URL = "https://sisuva.admin.virginia.edu/psp/ihprd/UVSS/SA/s/WEBLIB_HCX_CM.H_COURSE_CATALOG.FieldFormula.IScript_Main?"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        page = browser.new_page()

        page.goto(URL)

        # Wait for iframe to appear
        sleep(1)

        # Get iframe
        frame = page.frame_locator("#main_iframe")

        frame.locator(".sr-only").first.wait_for()
        subjects = frame.locator(".sr-only").all_text_contents()
        subjects = [s.strip() for s in subjects if s.strip()]

        print(subjects)

        browser.close()

async def fetch_json_data() : 
    subjects = []
    with open("./courses.txt", "r") as file : 
        subjects = file.readlines()

    pending_requests = []
    for subject in subjects:
        topic = subject.split(" - ")[0]

        pending_requests.append(
            "https://sisuva.admin.virginia.edu/psc/ihprd/UVSS/SA/s/WEBLIB_HCX_CM.H_COURSE_CATALOG.FieldFormula.IScript_SubjectCourses?institution=UVA01&subject=" + topic
        )
    
    async with aiohttp.ClientSession() as session: 
        tasks = [fetch(session, req) for req in pending_requests]
        data = await asyncio.gather(*tasks)
    
        for subject, results in zip(subjects, data):
            safe_name = subject.split(" ")[0].strip().replace(" ", "_")
            for ch in "/\\:*?\"<>|":
                safe_name = safe_name.replace(ch, "_")
            with open(f"./raw_json/{safe_name}.json", "w") as file:
                json.dump(results, file, indent=4)

asyncio.run(fetch_json_data())