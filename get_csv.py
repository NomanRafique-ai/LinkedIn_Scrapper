import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import random
import pandas as pd
import time
from selenium import webdriver
import os
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import csv
from login_driver import login_to_google

# Gmail and YouTube URLs
google_login_url = "https://accounts.google.com/"
youtube_url = "https://www.youtube.com/"
sales_nav_url = "https://www.linkedin.com/sales/home"
linkdin_url = "https://www.linkedin.com/"
saved_search_url ="https://www.linkedin.com/sales/search/people?savedSearchId=1870691809&sessionId=%2B4OnnPLAR4ecxD8gUaXVxw%3D%3D&lipi=urn%3Ali%3Apage%3Ad_sales2_search_people_saved_all%3BxLneAyhATi6GZcYZ3pHA2A%3D%3D&snfl=fSD1QaLQS6K3GrFwh7uMSg%3D%3D"

# Login credentials
email = "fatimasarwar.ai@gmail.com"
password = "#.Insert3434.#"


options = uc.ChromeOptions()
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.190 Safari/537.36")
#options.add_argument("--headless")
driver = uc.Chrome(options=options)
driver.get(google_login_url)


login_to_google(driver,google_login_url, email, password)
time.sleep(random.randint(5, 15))
driver.get(linkdin_url)
time.sleep(random.randint(7, 15))
driver.get(sales_nav_url)
time.sleep(random.randint(10, 15))
driver.get(saved_search_url)


time.sleep(7)

scrollable_section = driver.find_element(By.CSS_SELECTOR, "#search-results-container")  # Replace with the correct CSS selector for the right section

# Scroll within the right section
while True:
    # Scroll by a random height
    scroll_height = random.randint(200, 800)
    driver.execute_script("arguments[0].scrollBy(0, arguments[1]);", scrollable_section, scroll_height)

    # Wait randomly to mimic human behavior
    time.sleep(random.uniform(1, 5))

    # Get current scroll position
    scroll_position = driver.execute_script("return arguments[0].scrollTop + arguments[0].offsetHeight;", scrollable_section)
    total_scroll_height = driver.execute_script("return arguments[0].scrollHeight;", scrollable_section)

    # Check if the bottom is reached
    if scroll_position >= total_scroll_height:
        break

# Scroll back to the top of the section
driver.execute_script("arguments[0].scrollTo(0, 0);", scrollable_section)
time.sleep(2)


# Create an empty DataFrame to store the data
data = {
    "Name": [],
    "Title": [],
    "Company Name": [],
    "Company URL": [],
    "Location": [],
    "Profile Link": [],
    "Insights": [],
    "Years in Role": [],
    "Years in Company": [],
    "Lead Saved": []  # Add "Lead Saved" column
}

# Iterate through the list items
ordered_list = driver.find_elements(By.CSS_SELECTOR, "ol.artdeco-list > li")
for item in ordered_list:
    try:
        # Extract Name, Title, Company, and Location
        name = item.find_element(By.CSS_SELECTOR, "span[data-anonymize='person-name']").text
        title = item.find_element(By.CSS_SELECTOR, "span[data-anonymize='title']").text
        company = item.find_element(By.CSS_SELECTOR, "a[data-anonymize='company-name']")
        company_name = company.text
        company_href = company.get_attribute("href")
        location = item.find_element(By.CSS_SELECTOR, "span[data-anonymize='location']").text

        # Extract Profile Link
        try:
            profile_link = item.find_element(By.CSS_SELECTOR, "a[data-lead-search-result^='profile-link']").get_attribute("href")
        except Exception:
            profile_link = "Profile link not found"

        # Extract Insights Section
        insights = item.find_elements(By.CSS_SELECTOR, "ol.flex.flex-wrap.align-items-center.list-style-none > li")
        insights_text = [insight.text for insight in insights]

        # Extract "Years in Role" and "Years in Company"
        try:
            # Locate the div containing tenure metadata
            tenure_metadata = item.find_element(By.CSS_SELECTOR, "div.artdeco-entity-lockup__metadata[data-anonymize='job-title']").text.strip()
            
            # Split based on the format ("X years Y months in role | X years Y months in company")
            if "in role" in tenure_metadata and "in company" in tenure_metadata:
                parts = tenure_metadata.split("in role")
                years_in_role = parts[0].strip()
                years_in_company = parts[1].replace("in company", "").strip()
            else:
                years_in_role, years_in_company = "Not found", "Not found"
        except Exception:
            years_in_role, years_in_company = "Not found", "Not found"

        # Determine if the lead is saved
        try:
            save_button = item.find_element(By.CSS_SELECTOR, "button[data-anchor-save-lead]")
            lead_saved = save_button.find_element(By.CSS_SELECTOR, "span._text_1ijxyl").text.strip()
            lead_saved_status = "Saved" if lead_saved == "Saved" else "Not Saved"
        except Exception:
            lead_saved_status = "Not Saved"

        # Append data to the DataFrame dictionary
        data["Name"].append(name)
        data["Profile Link"].append(profile_link)
        data["Title"].append(title)
        data["Company Name"].append(company_name)
        data["Company URL"].append(company_href)
        data["Location"].append(location)
        data["Insights"].append(", ".join(insights_text))
        data["Years in Role"].append(years_in_role)
        data["Years in Company"].append(years_in_company)
        data["Lead Saved"].append(lead_saved_status)  # Append lead saved status

    except Exception as e:
        print(f"Error processing item: {e}")

# Create a DataFrame
df = pd.DataFrame(data)

# Save to a CSV file if needed
csv_file = "linkedin_sales_nav_data_2.csv"
df.to_csv(csv_file, index=False)
print(f"Data saved to {csv_file}")
