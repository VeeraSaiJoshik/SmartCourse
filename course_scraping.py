from playwright.sync_api import sync_playwright
from time import sleep
import asyncio
import aiohttp
import requests
from datetime import date
from models import CourseDetails
import json
import os
from tqdm import tqdm

async def fetch(session: aiohttp.ClientSession, url):
    async with session.get(url) as response:
        # Use await response.json() if you're hitting an API
        try :
            return await response.json()
        except Exception as e: 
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

async def fetch_class_json():
    def get_specific_url(course_id, subj, catalog_number, dte):
        return f"https://sisuva.admin.virginia.edu/psc/ihprd/UVSS/SA/s/WEBLIB_HCX_CM.H_COURSE_CATALOG.FieldFormula.IScript_CatalogCourseDetails?institution=UVA01&course_id={course_id}&use_catalog_print=Y&effdt={dte}&crse_offer_nbr=1&subject={subj}&catalog_nbr={catalog_number}"
    json_data = []
    for file in os.listdir("./raw_json") : 
        with open(f"./raw_json/{file}", "r") as json_file : 
            data = json.load(json_file)
            if "courses" not in data.keys() : 
                print(file)
                continue
            json_data.append((file, data["courses"]))
    
    final_courses = []
    
    failed = []
    passed = []

    for subj, courses in tqdm(json_data):
        async with aiohttp.ClientSession() as session : 
            tasks = []
            crses = []
            urls = []
            for request in courses : 
                url = get_specific_url(request["crse_id"], subj.replace(".json", ""), request["catalog_nbr"], request["effdt"])
                data = fetch(session=session, url=url)
                tasks.append(data)
                crses.append(request["catalog_nbr"])
                urls.append(url)
            
            data = await asyncio.gather(*tasks)
            for raw_json, crse, url in zip(data, crses, urls) :
                try:
                    course = CourseDetails.model_validate(raw_json["course_details"])
                    final_courses.append(course)
                    passed.append(crse)
                except Exception as e:
                    print(f"Validation failed: {crse} Data: {raw_json} Url: {url} {len(failed)/(len(failed) + len(passed))}")
                    failed.append(url)
    
    print(f"Failed: {failed}\nPassed: {passed}")
    with open("./failed.txt", "w") as file :
        file.write("\n".join(failed))
    with open("./final_courses.json", "w") as file:
        json.dump([c.model_dump(mode="json") for c in final_courses], file, indent=4)

asyncio.run(fetch_class_json())