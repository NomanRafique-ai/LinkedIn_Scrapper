import os
import csv
import json
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from openai import OpenAI
import csv
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.webdriver import WebDriver
from bs4 import BeautifulSoup
from openai import OpenAI
import csv
import os
import re
import pandas as pd
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque



def visit_profile(driver,row_number, csv_file):
    df = pd.read_csv(csv_file)

    if row_number < len(df):
        profile_link = df.iloc[row_number]["Profile Link"]

        if profile_link != "Profile link not found":  # Ensure ChromeDriver is installed and in PATH
            driver.get(profile_link)
            time.sleep(5)  # Adjust as needed
            print(f"Visited profile: {profile_link}")
        else:
            print("Profile link not found for the specified row.")
    else:
        print("Row number out of range.")


def extract_profile_data(driver):
    data = {}
    try:
        data["Profile Image"] = driver.find_element(By.CSS_SELECTOR, "div.presence-entity--size-8 img").get_attribute("src")
    except Exception:
        data["Profile Image"] = "Not found"

    try:
        data["Name"] = driver.find_element(By.CSS_SELECTOR, "h1[data-x--lead--name]").text.strip()
    except Exception:
        data["Name"] = "Not found"

    try:
        data["Pronouns"] = driver.find_element(By.CSS_SELECTOR, "span._name-sublabel--no-pronunciation_sqh8tm span").text.strip()
    except Exception:
        data["Pronouns"] = "Not found"

    try:
        data["Connection Level"] = driver.find_element(By.CSS_SELECTOR, "span._name-sublabel--no-pronunciation_sqh8tm span:nth-child(3)").text.strip()
    except Exception:
        data["Connection Level"] = "Not found"

    try:
        data["Headline"] = driver.find_element(By.CSS_SELECTOR, "span[data-anonymize='headline']").text.strip()
    except Exception:
        data["Headline"] = "Not found"

    try:
        data["Location"] = driver.find_element(By.CSS_SELECTOR, "div.uOvRLqVnQbupTeMgqUfuEMgfppAyNYfuEYTvQ").text.strip()
    except Exception:
        data["Location"] = "Not found"

    try:
        data["Connections"] = driver.find_elements(By.CSS_SELECTOR, "div.uOvRLqVnQbupTeMgqUfuEMgfppAyNYfuEYTvQ")[1].text.strip()
    except Exception:
        data["Connections"] = "Not found"

    try:
        data["Last Interaction"] = driver.find_element(By.CSS_SELECTOR, "div._latest-touch-point_2crzfo span").text.strip()
    except Exception:
        data["Last Interaction"] = "Not found"

    return data


def append_to_csv(csv_file, profile_info, row_number):
    if os.path.exists(csv_file):
        df = pd.read_csv(csv_file)
        for key in profile_info.keys():
            if key not in df.columns:
                df[key] = None

        if row_number < len(df):
            for key, value in profile_info.items():
                if key in df.columns:
                    df.at[row_number, key] = value
        else:
            new_row = {col: profile_info.get(col, None) for col in df.columns}
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([profile_info])

    df.to_csv(csv_file, index=False)
    print(f"Data successfully handled and saved to {csv_file}")


def generate_account_summary(row_number, csv_file_path):
    client = OpenAI()

    with open(csv_file_path, mode="r", encoding="utf-8") as infile:
        csv_reader = csv.DictReader(infile)
        rows = list(csv_reader)

    if row_number < 1 or row_number > len(rows):
        raise ValueError(f"Row {row_number} is out of bounds.")

    row = rows[row_number - 1]
    messages = [
        {
            "role": "system",
            "content": """You are an expert summarizer specializing in professional profiles. Use the provided details to craft a concise, engaging summary."""
        },
        {
            "role": "user",
            "content": f"""Generate a professional summary for the following individual:
            Name: {row.get("Name", "N/A")}
            Title: {row.get("Title", "N/A")}
            Company: {row.get("Company Name", "N/A")}
            Location: {row.get("Location", "N/A")}
            Headline: {row.get("Headline", "N/A")}
            Current Roles: {row.get("Current Roles", "N/A")}
            Also Worked At: {row.get("Also Worked At Companies", "N/A")}
            About Section Content: {row.get("About Section Content", "N/A")}"""
        }
    ]

    response = client.chat.completions.create(model="gpt-4o", messages=messages, temperature=0.5)
    summary = response.choices[0].message.content.strip()
    print(f"Account Summary for Row {row_number}:\n{summary}")
    return summary


def append_account_profile_summary(row_number, account_summary, csv_file):
    with open(csv_file, mode="r", encoding="utf-8") as infile:
        rows = list(csv.reader(infile))

    if "Account Profile Summary" not in rows[0]:
        rows[0].append("Account Profile Summary")

    if row_number < 1 or row_number >= len(rows):
        print(f"Row {row_number} is out of bounds.")
        return

    serialized_account_summary = json.dumps(account_summary, indent=2)

    if len(rows[row_number]) < len(rows[0]):
        rows[row_number].extend([""] * (len(rows[0]) - len(rows[row_number])))
    rows[row_number][rows[0].index("Account Profile Summary")] = serialized_account_summary

    with open(csv_file, mode="w", newline="", encoding="utf-8") as outfile:
        writer = csv.writer(outfile)
        writer.writerows(rows)

    print(f"Account Profile Summary added to Row {row_number}.")


def open_company_url(driver,csv_file_path, row_number):
    try:
        # Read the CSV file
        with open(csv_file_path, mode="r", encoding="utf-8") as infile:
            csv_reader = csv.DictReader(infile)
            rows = list(csv_reader)

        #Validate row number
        if row_number < 1 or row_number > len(rows):
            raise ValueError(f"Row {row_number} is out of bounds.")

        # Extract the Company URL for the specified row
        row = rows[row_number - 1]
        company_url = row.get("Company URL", None)
        
        if not company_url:
            print(f"No Company URL found for row {row_number}.")
            return

        # Navigate to the company URL
        driver.get(company_url)
        print(f"Navigated to: {company_url}")

        # Wait for the page to load
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        print("Page fully loaded.")

        # Check for "Switch to classic layout" button and click it if present
        try:
            switch_button = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, "//button[@aria-label='Switch to classic layout']"))
            )
            if switch_button:
                print("Switch to classic layout button found. Clicking it...")
                switch_button.click()

                # Wait for the page to load again after switching layouts
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                print("Page fully loaded after switching to classic layout.")
        except Exception:
            print("Switch to classic layout button not found. Proceeding with the current layout.")

    except Exception as e:
        print(f"Error: {e}")

def extract_html_content(driver):
    # Get HTML content of the page
    return driver.page_source

def safe_extract(soup, selector, attributes=None):
    try:
        if attributes:
            element = soup.find(selector, attributes)
        else:
            element = soup.find(selector)
        return element.get_text(strip=True) if element else "Not Available"
    except Exception as e:
        return f"Error extracting {selector}: {e}"

def extract_company_info(html_content):
    soup = BeautifulSoup(html_content, "html.parser")

    # Safely extract the relevant information
    company_name = safe_extract(soup, "div", {"class": "artdeco-entity-lockup__title"})
    industry = safe_extract(soup, "span", {"data-anonymize": "industry"})
    company_size = safe_extract(soup, "span", {"data-anonymize": "company-size"})
    revenue = safe_extract(soup, "span", {"data-anonymize": "revenue"})
    location = safe_extract(soup, "div", {"data-anonymize": "location"})

    return company_name, industry, company_size, revenue, location

def click_view_more_details(driver):
    try:
        print("Waiting for the actions more options button...")
        overflow_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='More options']"))
        )
        print("Located. Clicking it...")
        overflow_button.click()

        print("Waiting for the 'View More details' button...")
        connect_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//div[text()='View more details']]"))
        )
        print("button located. Clicking it...")
        connect_button.click()
        print("Clicked .")
    except Exception as e:
        print(f"Error in click_connect_button: {e}")

def extract_company_details(driver):
    try:
        # Wait for the company details container to appear
        details_container = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'ember-panel__content')]"))
        )

        # Use JavaScript to get the container's inner HTML
        details_html = driver.execute_script("return arguments[0].innerHTML;", details_container)

        # Parse the content with BeautifulSoup
        soup = BeautifulSoup(details_html, "html.parser")

        # Extract the relevant information dynamically, with fallback values if not found
        overview = soup.find("p", {"class": "company-details-panel-description"})
        overview = overview.get_text(strip=True) if overview else "Not Available"

        website = soup.find("a", {"class": "company-details-panel-website"})
        website = website.get("href") if website else "Not Available"

        headquarters = soup.find("dd", {"class": "company-details-panel-headquarters"})
        headquarters = headquarters.get_text(strip=True) if headquarters else "Not Available"

        company_type = soup.find("dd", {"class": "company-details-panel-type"})
        company_type = company_type.get_text(strip=True) if company_type else "Not Available"

        founded = soup.find("dd", {"class": "company-details-panel-founded"})
        founded = founded.get_text(strip=True) if founded else "Not Available"

        specialties = soup.find("dd", {"class": "company-details-panel-specialties"})
        specialties = specialties.get_text(strip=True) if specialties else "Not Available"

        return {
            "Overview": overview,
            "Website": website,
            "Headquarters": headquarters,
            "Type": company_type,
            "Founded": founded,
            "Specialties": specialties
        }
    except Exception as e:
        print(f"Error extracting company details: {e}")
        return None

def update_csv_with_new_data(csv_file_path, row_number, new_data):
    import pandas as pd
    
    # Load the existing CSV file
    existing_data = pd.read_csv(csv_file_path)

    # Check if the required headers exist, add them if not
    for key in new_data.keys():
        if key not in existing_data.columns:
            existing_data[key] = None  # Add new column with default None values

    # Update the specific row with the new data
    if row_number < len(existing_data):
        for key, value in new_data.items():
            existing_data.at[row_number, key] = value
    else:
        print(f"Error: Row {row_number} does not exist in the dataset.")

    # Save the updated CSV file
    existing_data.to_csv(csv_file_path, index=False)
    print(f"Row {row_number} updated in {csv_file_path}.")

def generate_company_summary(row_number, csv_file):
    client = OpenAI(api_key="")

    try:
        # Read the company data from the CSV
        with open(csv_file, mode="r", encoding="utf-8") as infile:
            csv_reader = csv.DictReader(infile)
            rows = list(csv_reader)

        # Validate the row number
        if row_number < 0 or row_number >= len(rows):
            raise ValueError(f"Row {row_number} is out of bounds.")

        # Get the company data for the specified row
        row = rows[row_number]
        company_name = row.get("Company Name", "Not Available")
        print(f"Company Name: {company_name}")
        industry = row.get("Industry", "Not Available")
        print(f"Industry: {industry}")
        company_size = row.get("Company Size", "Not Available")
        revenue = row.get("Revenue", "Not Available")
        location = row.get("Location", "Not Available")
        overview = row.get("Overview", "Not Available")
        website = row.get("Website", "Not Available")
        headquarters = row.get("Headquarters", "Not Available")
        company_type = row.get("Type", "Not Available")
        founded = row.get("Founded", "Not Available")
        specialties = row.get("Specialties", "Not Available")

        # Get the company data for the specified row
        # Generate the summary using OpenAI
        response = client.chat.completions.create(
            model="gpt-4o",
            messages = [
                        {
                            "role": "system",
                            "content": """You are an expert summarizer with a focus on business and technology. Given the following company details, generate a professional, concise summary that includes:

                    1. **Company Overview**: Briefly describe the company, its industry, and what it specializes in.
                    2. **Tech Stack**: Highlight the technologies the company uses (if mentioned).
                    3. **Company Size**: Mention the number of employees or the company size category.
                    4. **Specialties**: Emphasize the key domains and services the company specializes in (e.g., Artificial Intelligence, cloud computing, software development).
                    5. **Headquarters**: Include the company's location or headquarters."""
                        },
                        {
                            "role": "user",
                            "content": f"""
                    The summary should be precise, engaging, and informative, presenting the company as innovative and capable. Below are the company details:

                    - **Name**: {company_name}
                    - **Industry**: {industry}
                    - **Company Size**: {company_size}
                    - **Revenue**: {revenue}
                    - **Location**: {location}
                    - **Overview**: {overview}
                    - **Website**: {website}
                    - **Headquarters**: {headquarters}
                    - **Type**: {company_type}
                    - **Founded**: {founded}
                    - **Specialties**: {specialties}

                    Generate the summary in 3-5 well-structured sentences.
                    """
                        }
                    ],
                    temperature=0.5
        )
        # Get the summary content
        company_summary = response.choices[0].message.content

        print(f"Generated Summary:\n{company_summary}")
        return company_summary

    except Exception as e:
        print(f"Error generating company summary: {e}")
        return None


def append_company_account_summary(csv_file, row_number, company_account_summary):
    try:
        # Read the CSV file
        with open(csv_file, mode="r", encoding="utf-8") as infile:
            rows = list(csv.reader(infile))

        # Ensure the header has "Company Account Summary"
        if "Company Account Summary" not in rows[0]:
            rows[0].append("Company Account Summary")

        # Validate the row number
        if row_number < 1 or row_number >= len(rows):
            print(f"Row {row_number} is out of bounds.")
            return

        # Serialize the company account summary
        serialized_company_account_summary = json.dumps(company_account_summary, indent=2)

        # Add data to the specified row
        if len(rows[row_number]) < len(rows[0]):  # Fill any missing columns
            rows[row_number].extend([""] * (len(rows[0]) - len(rows[row_number])))
        rows[row_number][rows[0].index("Company Account Summary")] = serialized_company_account_summary

        # Write back to the CSV file
        with open(csv_file, mode="w", newline="", encoding="utf-8") as outfile:
            writer = csv.writer(outfile)
            writer.writerows(rows)

        print(f"Company Account Summary added to Row {row_number}.")

    except Exception as e:
        print(f"Error: {e}")


client = OpenAI()

# Function to get the summaries from a specific row
def get_summaries_from_csv(row_number, csv_file):
    print(row_number)
    try:
        with open(csv_file, mode="r", encoding="utf-8") as infile:
            csv_reader = csv.DictReader(infile)
            rows = list(csv_reader)
        
        if row_number < 1 or row_number > len(rows):
            raise ValueError(f"Row {row_number} is out of bounds.")
        
        account_profile_summary = rows[row_number - 1].get("Account Profile Summary", "No data available")
        company_profile_summary = rows[row_number - 1].get("Company Account Summary", "No data available")
        
        return account_profile_summary, company_profile_summary
    except Exception as e:
        print(f"Error reading from CSV: {e}")
        return None, None

# Function to call OpenAI API
def generate_tech_alignment(row_number, csv_file):
    account_profile_summary, company_profile_summary = get_summaries_from_csv(row_number+1, csv_file)
    
    if not account_profile_summary or not company_profile_summary:
        print("Failed to retrieve summaries. Cannot proceed.")
        return
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": """You are an expert summarizer with a focus on business, technology, and strategic alignment. Given the following details:

                1. Tech Alignment: Based on the summaries, identify the two most relevant technology domains for alignment with the company and user's profile from the following options:
                    - UnrealGames
                    - AI
                    - EdTech
                    - Web
                    - Others (specify)
                2. Justification: Provide a concise and clear justification for why each of the chosen domains is the best fit, considering the company’s focus and the user's expertise. Number the alignments and justifications as follows:
                
                    1. [First domain] \n [justification]
                    2. [Second domain]\n [justification]
                """
            },
            {
                "role": "user",
                "content": "Given the following details:\n\nUser Profile:\n" 
                           + account_profile_summary + "\n\n"
                           + "Company Profile:\n" 
                           + company_profile_summary + "\n\n"
                           + "Determine 2 of the best alignments and provide your reasoning without using asterisks, numbering them as 1. and 2."
            }
        ],
        temperature=0.1
    )
    
    alignment_summary = response.choices[0].message.content
    print("-----------------------")
    print(alignment_summary)
    print("-----------------------")
    print(row_number)
    return alignment_summary

# Function to split and store the response
def split_and_store(input_text):
    variables = {}
    sections = re.split(r"\n(?=\d\.)", input_text.strip())

    for idx, section in enumerate(sections, start=1):
        lines = section.strip().split("\n", 1)
        tech_key = f"techalignment{idx}"
        justification_key = f"justification{idx}"
        tech_value = lines[0].split('. ')[1].strip() if len(lines[0].split('. ')) > 1 else lines[0].strip()
        justification_value = lines[1].strip() if len(lines) > 1 else ""
        variables[tech_key] = tech_value
        variables[justification_key] = justification_value

    globals().update(variables)
    return variables

# Function to read files based on tech alignment
def read_file_based_on_techalignment(techalignment):
    file_map = {
        "AI": "ai.txt",
        "Web": "others.txt",
        "Unreal": "unrealgames.txt",
        "EdTech": "edtech.txt",
        "Overall": "others.txt"
    }
    if techalignment in file_map:
        file_path = os.path.join(os.getcwd(), file_map[techalignment])
        if os.path.exists(file_path):
            with open(file_path, "r") as file:
                content = file.read()
            return content
        else:
            return f"File not found for techalignment: {techalignment}"
    else:
        return f"Techalignment '{techalignment}' not recognized."

# Function to append tech alignments and messages to CSV
def append_techalignment_and_messages(row_number, techalignment1, techalignment2, justification1, justification2, csv_file):
    try:
        with open(csv_file, mode="r", encoding="utf-8") as infile:
            csv_reader = csv.DictReader(infile)
            rows = list(csv_reader)

        if row_number < 1 or row_number > len(rows):
            raise ValueError(f"Row {row_number} is out of bounds.")

        messages_1 = [
            {
                "role": "system",
                "content": """You are Esra Ahmed, a professional message crafter for AB {Ark}, with expertise in creating personalized and impactful outreach messages. Your goal is to attract the recipient to explore opportunities with AB {Ark} by aligning the company's portfolio with their individual expertise. Use the provided portfolio and justification to craft a professional, concise (2-4 lines) message that directly addresses the recipient's interests and demonstrates how AB {Ark} can complement their work. The message should convey both admiration for their expertise and enthusiasm for collaboration."""
            },
            {
                "role": "user",
                "content": f"Given the following:\n\n"
                        f"Company Portfolio: {techalignment1}\n"
                        f"Justification: {justification1}\n\n"
                        "Write a 2-4 line message that highlights how AB {Ark}'s expertise aligns with the recipient's specific skills and achievements, and encourages them to engage with us."
            }
        ]

        messages_2 = [
                {
                    "role": "system",
                    "content": """You are Esra Ahmed, a professional message crafter for AB {Ark}, with expertise in crafting personalized and impactful outreach messages. Your goal is to attract the recipient's company to become a client by showcasing how AB {Ark}'s portfolio aligns with their company's mission and strengths. Use the provided portfolio and justification to craft a professional, concise (2-4 lines) message that appeals to both the recipient's expertise and their company's strategic objectives. The message should demonstrate a clear alignment between AB {Ark}'s offerings and the recipient's company's focus areas, while expressing enthusiasm for collaboration."""
                },
                {
                    "role": "user",
                    "content": f"Given the following:\n\n"
                            f"Company Portfolio: {techalignment2}\n"
                            f"Justification: {justification2}\n\n"
                            "Write a 2-4 line message that highlights how AB {Ark}'s expertise can support the recipient's company in achieving its goals, while aligning with their professional vision."
                }
        ]

        response_1 = client.chat.completions.create(
            model="gpt-4o",
            messages=messages_1,
            temperature=0.7
        )

        response_2 = client.chat.completions.create(
            model="gpt-4o",
            messages=messages_2,
            temperature=0.7
        )

        message1 = response_1.choices[0].message.content
        message2 = response_2.choices[0].message.content
        print(message1, message2)

        headers = list(rows[0].keys())
        additional_headers = ["Tech Alignment 1", "Message 1", "Tech Alignment 2", "Message 2"]
        for header in additional_headers:
            if header not in headers:
                headers.append(header)

        row = rows[row_number - 1]
        row["Tech Alignment 1"] = techalignment1
        row["Message 1"] = message1
        row["Tech Alignment 2"] = techalignment2
        row["Message 2"] = message2

        with open(csv_file, mode="w", newline="", encoding="utf-8") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

        print(f"Row {row_number} updated successfully with tech alignments and messages.")

    except Exception as e:
        print(f"Error: {e}")



def summarize_from_csv(csv_path, row_index, max_urls=15):
    def get_all_pages(start_url, max_urls):
        visited = set()
        pages = []
        queue = deque([start_url])

        while queue and len(pages) < max_urls:
            current_url = queue.popleft()
            if current_url in visited:
                continue

            try:
                response = requests.get(current_url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "html.parser")

                visited.add(current_url)
                pages.append(current_url)

                for link in soup.find_all("a", href=True):
                    full_url = urljoin(current_url, link['href'])
                    if urlparse(full_url).netloc == urlparse(start_url).netloc:
                        queue.append(full_url)
            except requests.RequestException as e:
                print(f"Failed to fetch {current_url}: {e}")

        return pages

    # Read the CSV and extract the URL from the specified row
    try:
        df = pd.read_csv(csv_path)
        website_url = df.loc[row_index, 'Website']
    except KeyError:
        raise ValueError("CSV must contain a 'Website' column.")
    except IndexError:
        raise ValueError(f"Row {row_index} is out of range in the provided CSV.")

    # Crawl and summarize the website
    try:
        all_pages = get_all_pages(website_url, max_urls)
    except Exception as e:
        return f"Failed to crawl {website_url}: {e}"

    # LLM for summarization using modern LangChain (`langchain-openai`)
    llm = ChatOpenAI(
        temperature=0,
        model_name="gpt-4o",
        api_key="")
    )

    per_page_prompt = PromptTemplate.from_template(
        """You are an expert web content summarizer.
Given the following page content, write a concise summary in 3–5 sentences,
explicitly mentioning any important projects or products if they appear.

PAGE CONTENT:
{text}

SUMMARY:"""
    )

    combined_prompt = PromptTemplate.from_template(
        """You are an expert at synthesizing multiple page-level summaries into a single,
coherent website-level summary. Using the summaries below, write a concise overview
of the company and its work, explicitly mentioning their key projects.

PAGE SUMMARIES:
{text}

WEBSITE SUMMARY:"""
    )

    all_summaries = []

    for page in all_pages:
        try:
            loader = WebBaseLoader(page)
            docs = loader.load()

            if not docs:
                print(f"No content loaded for {page}")
                all_summaries.append(f"Summary for {page}:\nNo content available to summarize.")
                continue

            page_text = "\n\n".join(doc.page_content for doc in docs if getattr(doc, "page_content", "").strip())
            if not page_text:
                print(f"Empty content for {page} after processing.")
                all_summaries.append(f"Summary for {page}:\nNo content available to summarize.")
                continue

            per_page_prompt_formatted = per_page_prompt.format(text=page_text)
            page_summary_msg = llm.invoke(per_page_prompt_formatted)
            page_summary = getattr(page_summary_msg, "content", str(page_summary_msg))

            all_summaries.append(f"Summary for {page}:\n{page_summary}")
        except Exception as e:
            print(f"Error processing {page}: {e}")
            all_summaries.append(
                f"Summary for {page}:\nNo summary could be extracted due to an error: {e}"
            )

    if not all_summaries:
        return f"No pages could be summarized for {website_url}."

    combined_text = "\n\n".join(all_summaries)
    combined_prompt_formatted = combined_prompt.format(text=combined_text)
    combined_summary_msg = llm.invoke(combined_prompt_formatted)
    combined_summary = getattr(combined_summary_msg, "content", str(combined_summary_msg))

    return combined_summary



def store_summary_to_csv(file_path, column_name, final_summary, row_number):
    """
    Stores a value to a specific row and column in a CSV file. 
    Creates the file or column if they don't exist.

    Args:
    - file_path (str): Path to the CSV file.
    - column_name (str): Name of the column to store the data in.
    - final_summary (str): Value to store in the cell.
    - row_number (int): Row index where the value should be stored.
    """
    # Load or create the DataFrame
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
    else:
        df = pd.DataFrame()

    # Add the column if it doesn't exist
    if column_name not in df.columns:
        df[column_name] = None

    # Ensure the DataFrame has enough rows
    while len(df) <= row_number:
        df = pd.concat([df, pd.DataFrame([{column_name: None}])], ignore_index=True)

    # Assign the value to the specified cell
    df.at[row_number, column_name] = final_summary

    # Save the DataFrame back to the file
    df.to_csv(file_path, index=False)


def process_connection_request_and_save(csv_file, row_number):
    try:
        # Read the CSV file
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if row_number < 0 or row_number >= len(rows):
            raise IndexError("Row number out of range.")

        # Extract data from the specified row
        row = rows[row_number]
        account_profile_summary = row.get('Account Profile Summary', '')
        company_profile_summary = row.get('Company Account Summary', '')
        website_summary = row.get('Website Summary', '')

        # AB Ark Summary
        ab_ark_summary = """AB Ark is a digital transformation company founded in 2023, offering a wide range of services and solutions to enhance digital experiences for clients worldwide. With a 99% job success rate and over 8000 hours of work, we have served 265+ satisfied clients with a team of 80+ professionals. Our services include web development, mobile app development, UI/UX design, data science, AI solutions, and game development. We take pride in innovative products like Ontezo, an AI-powered project management system, and Vocaliv, a 24/7 AI-powered teacher for personalized learning."""

        # Create system and user prompts
        system_prompt = {
            "role": "system",
            "content": """You are a senior marketing specialist with expertise in creating personalized and impactful outreach messages. Your goal is to impress the recipient by showing interest in their website and briefly introducing AB {Ark}. Use the provided details to craft a short, engaging, and professional message."""
        }

        user_prompt = {
            "role": "user",
            "content": f"Given the following:\n\n"
                       f"Account Profile Summary: {account_profile_summary}\n"
                       f"Company Profile Summary: {company_profile_summary}\n"
                       f"website Summary: {website_summary}\n\n"
                       f"AB Ark Summary: {ab_ark_summary}\n\n"
                       "Write a max 280 characters connection request message that starts with just hello, then shows mainly genuine interest in the recipient's website, highlights how AB Ark aligns with their expertise, and briefly introduces AB Ark."
        }

        messages = [system_prompt, user_prompt]

        # Send the request to OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.9
        )

        # Extract the response content
        response_message = response.choices[0].message.content.strip()

        # Check if the "Connection Request Message" header exists
        if "Connection Request Message" not in rows[0]:
            # Add the header to all rows if not present
            for r in rows:
                r["Connection Request Message"] = ""

        # Update the specific row
        rows[row_number]["Connection Request Message"] = response_message

        # Write the updated rows back to the CSV
        with open(csv_file, 'w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        print(f"Message saved to row {row_number + 1}: {response_message}")

    except Exception as e:
        print(f"An error occurred: {e}")


def visit_profile_to_send_connection(row_number, csv_file, driver):
    try:
        df = pd.read_csv(csv_file)

        if row_number < len(df):
            # Ensure the "Connection Request Sent" column exists
            if "Connection Request Sent" not in df.columns:
                print("'Connection Request Sent' column does not exist in the CSV. Adding it with default values.")
                df["Connection Request Sent"] = "Not Sent"
                df.to_csv(csv_file, index=False)

            # Check if the connection request is already sent
            status = df.iloc[row_number]["Connection Request Sent"]
            if pd.isna(status) or status == "Not Sent":  # Proceed only if "Not Sent" or empty
                profile_link = df.iloc[row_number]["Profile Link"]

                if profile_link != "Profile link not found":  # Ensure the link is valid
                    driver.get(profile_link)
                    time.sleep(7)  # Adjust as needed
                    print(f"Visited profile: {profile_link}")
                    return True
                else:
                    print("Profile link not found for the specified row.")
                    return False
            else:
                print(f"Message already sent for row {row_number}.")
                return False
        else:
            print("Row number out of range.")
            return False
    except Exception as e:
        print(f"Error in visit_profile_to_send_connection: {e}")
        return False


def click_connect_button(driver):
    try:
        print("Waiting for the actions overflow menu button...")
        overflow_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Open actions overflow menu']"))
        )
        print("Actions overflow menu button located. Clicking it...")
        overflow_button.click()

        print("Waiting for the 'Connect' button...")
        connect_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//div[text()='Connect']]"))
        )
        print("Connect button located. Clicking it...")
        connect_button.click()
        print("Clicked on 'Connect'.")
    except Exception as e:
        print(f"Error in click_connect_button: {e}")


def send_connect_message_from_csv(driver, row_index, csv_file_path):
    try:
        print(f"Loading messages from CSV: {csv_file_path}")
        df = pd.read_csv(csv_file_path)
        if "Connection Request Message" not in df.columns:
            print("The column 'Connection Request Message' does not exist in the CSV file.")
            return False

        if row_index >= len(df) or row_index < 0:
            print("Invalid row index. Exiting.")
            return False
        message_to_send = df.loc[row_index, "Connection Request Message"]
        print(f"Message to send: {message_to_send}")

        print("Waiting for the textarea...")
        textarea = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "connect-cta-form__invitation"))
        )
        print("Textarea located. Entering message...")
        textarea.clear()
        print("Typing message with human-like behavior...")
        for char in message_to_send:
            textarea.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))

        print("Waiting for the 'Send' button...")
        send_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'connect-cta-form__send')]"))
        )
        send_button.click()
        print("Clicked 'Send' button.")
        return True
    except Exception as e:
        print(f"Error in send_connect_message_from_csv: {e}")
        return False


def update_csv_status(csv_file_path, row_index):
    try:
        status = "Sent"
        print(f"Loading CSV: {csv_file_path}")
        df = pd.read_csv(csv_file_path)

        if "Connection Request Sent" not in df.columns:
            print("'Connection Request Sent' column does not exist. Adding it with default values.")
            df["Connection Request Sent"] = "Not Sent"

        if row_index >= len(df) or row_index < 0:
            print(f"Invalid row index: {row_index}. No updates made.")
            return False

        print(f"Updating row {row_index} to '{status}'.")
        df.loc[row_index, "Connection Request Sent"] = status
        df.to_csv(csv_file_path, index=False)
        print(f"Updated CSV: Marked row {row_index} as '{status}'.")
        return True
    except Exception as e:
        print(f"Error in update_csv_status: {e}")
        return False


# Main function to integrate all steps
def process_connection_request(row_number, csv_file_path, driver):
    if visit_profile_to_send_connection(row_number, csv_file_path, driver):
        click_connect_button(driver)
        if send_connect_message_from_csv(driver, row_number, csv_file_path):
            update_csv_status(csv_file_path, row_number)


def send_message(driver, csv_file_path, row_number):
    if not isinstance(driver, WebDriver):
        print(f"Invalid driver passed: {type(driver)}. Ensure it's a Selenium WebDriver instance.")
        return
    try:
        # Wait for the "Message" button to become clickable
        message_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, '_message-cta_1xow7n')]//span[text()='Message']"))
        )
        if message_button:
            message_button.click()
            print("Clicked on the 'Message' button.")
        else:
            print("Message button not found or not clickable.")
    except Exception as e:
        print(f"Error clicking 'Message' button: {e}")
        return

    subject_text = "Does this seem interesting to you?"
    
    try:
        # Wait for the subject input field to become interactable
        subject_field = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@aria-label='Subject (required)']"))
        )
        subject_field.click()
        subject_field.send_keys(subject_text)
        print("Subject text entered successfully.")
    except Exception as e:
        print(f"Error entering subject text: {e}")
        return

    try:
        # Read the message from the CSV
        data = pd.read_csv(csv_file_path)
        message_column = "Message 1"  # Replace with the actual column name in your CSV
        message_to_send = data.loc[row_number, message_column]

        # Wait for the text area to become interactable
        message_box = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//textarea[@aria-label='Type your message here…']"))
        )
        message_box.click()

        # Type the message slowly
        for char in message_to_send:
            message_box.send_keys(char)
            time.sleep(0.1)  # Adjust typing speed

        print("Message typed successfully.")
    except Exception as e:
        print(f"Error typing message: {e}")
        return

    try:
        # Wait for the "Send" button to become clickable
        send_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='button' and .//span[text()='Send']]"))
        )
        send_button.click()
        print("Clicked on the 'Send' button.")
    except Exception as e:
        print(f"Error clicking 'Send' button: {e}")

