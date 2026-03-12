# import time
# import random
# import time
# import random
# from openai import OpenAI
# import csv
# import undetected_chromedriver as uc
# from webdriver_manager.chrome import ChromeDriverManager
# import os
# import csv
# import json
# import time
# import pandas as pd
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from openai import OpenAI
# import csv
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from bs4 import BeautifulSoup
# from openai import OpenAI
# import csv
# import os
# import re
# import pandas as pd
# from langchain.chains.summarize import load_summarize_chain
# from langchain_community.document_loaders import WebBaseLoader
# from langchain_openai import ChatOpenAI
# from langchain.chains.combine_documents.stuff import StuffDocumentsChain
# from langchain.chains.llm import LLMChain
# from langchain_core.prompts import PromptTemplate
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin, urlparse
# from collections import deque
# from login_driver import login_to_google
# from scrape_everything import visit_profile, extract_profile_data, append_to_csv, generate_account_summary, append_account_profile_summary, open_company_url, extract_html_content, extract_company_info, click_view_more_details, extract_company_details, update_csv_with_new_data, generate_company_summary, append_company_account_summary, generate_tech_alignment, split_and_store, read_file_based_on_techalignment, append_techalignment_and_messages, summarize_from_csv, store_summary_to_csv, process_connection_request_and_save,process_connection_request,send_message

# # Gmail and YouTube URLs
# google_login_url = "https://accounts.google.com/"
# linkdin_url = "https://www.linkedin.com/"
# sales_nav_url = "https://www.linkedin.com/sales/home"
# saved_search_url = "https://www.linkedin.com/sales/search/people?savedSearchId=1872533282"

# # Login credentials
# email = "fatimasarwar.ai@gmail.com"
# password = "#.Insert3434.#"
# def process_chunk(start_row, chunk_size, csv_file, driver):
#     import pandas as pd
#     import time
#     import random

#     df = pd.read_csv(csv_file)
#     end_row = min(start_row + chunk_size, len(df))

#     # Loop through the chunk
#     rows_processed = 0
#     for row_number in range(start_row, end_row):
#         print(f"Processing row {row_number}...")

#         # Check if "Lead Saved" is set to "Saved"
#         if df.loc[row_number, "Lead Saved"] == "Saved":
#             print(f"Row {row_number} is already saved. Skipping...")
#             continue

#         rows_processed += 1

#         # Step 1: Visit the profile
#         visit_profile(driver, row_number, csv_file)

#         # Step 2: Extract profile data
#         time.sleep(random.randint(5, 20))
#         profile_data = extract_profile_data(driver)
#         print(profile_data)

#         # Step 3: Append profile data to CSV
#         append_to_csv(csv_file, profile_data, row_number)

#         # Step 4: Generate account profile summary
#         account_summary = generate_account_summary(row_number + 1, csv_file)

#         # Step 5: Append account profile summary to CSV
#         append_account_profile_summary(row_number + 1, account_summary, csv_file)

#         # Step 6: Open the company URL
#         open_company_url(driver, csv_file, row_number + 1)
#         time.sleep(random.randint(5, 12))

#         # Step 7: Extract HTML content
#         html_content = extract_html_content(driver)

#         # Step 8: Extract basic company information
#         company_name, industry, company_size, revenue, location = extract_company_info(html_content)
#         time.sleep(5)

#         # Step 9: Click "View More Details" if available
#         click_view_more_details(driver)

#         # Step 10: Extract detailed company information
#         detailed_info = extract_company_details(driver)

#         # Step 11: Update CSV with extracted information
#         if detailed_info:
#             new_data = {
#                 "Company Name": company_name,
#                 "Industry": industry,
#                 "Company Size": company_size,
#                 "Revenue": revenue,
#                 "Location": location,
#                 **detailed_info  # Include detailed company information
#             }
#             update_csv_with_new_data(csv_file, row_number, new_data)

#         # Step 12: Generate company account summary
#         company_account_summary = generate_company_summary(row_number, csv_file)

#         # Step 13: Append company account summary to CSV
#         append_company_account_summary(csv_file, row_number + 1, company_account_summary)

#         # Step 14: Generate tech alignment summaries
#         response_content = generate_tech_alignment(row_number, csv_file)
#         variables = split_and_store(response_content)

#         # Step 15: Read portfolios for tech alignments
#         techalignment1_portfolio = read_file_based_on_techalignment(variables["techalignment1"])
#         techalignment2_portfolio = read_file_based_on_techalignment(variables["techalignment2"])

#         # Step 16: Append tech alignments and messages to CSV
#         append_techalignment_and_messages(
#             row_number + 1,
#             variables["techalignment1"],
#             variables["techalignment2"],
#             variables["justification1"],
#             variables["justification2"],
#             csv_file
#         )

#         # Step 17: Summarize content from CSV
#         final_summary = summarize_from_csv(csv_file, row_number)
#         print(final_summary)

#         # Step 18: Store website summary to CSV
#         store_summary_to_csv(csv_file, "Website Summary", final_summary, row_number)

#         # Step 19: Process connection request and save response to CSV
#         process_connection_request_and_save(csv_file, row_number)
#         process_connection_request(row_number, csv_file, driver)

#         # Step 20: Send message to the user
#         send_message(driver, csv_file, row_number)

#         print(f"Completed processing row {row_number}.")

#     if rows_processed == 0:
#         print(f"No rows processed in this chunk (rows {start_row} to {end_row - 1}). All were marked as saved.")
#     else:
#         print(f"Processing completed for rows {start_row} to {end_row - 1}.")

# def main():

#     csv_file = "/media/abark/2fce48c5-6aff-4b5d-8579-0b1d2b28aefa/projects/eman/linked-scrapper/sales.csv"
#     chunk_size = 30

#     # Read the CSV to find the last processed row
#     processed_marker_file = "processed_marker.txt"

#     if os.path.exists(processed_marker_file):
#         with open(processed_marker_file, "r") as f:
#             last_processed_row = int(f.read().strip())
#     else:
#         last_processed_row = 0

#     # Configure undetected_chromedriver
#     options = uc.ChromeOptions()
#     options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.190 Safari/537.36")
#     driver = uc.Chrome(options=options)
#     login_to_google(driver, google_login_url, email, password)
    
#     # Navigate through various URLs
#     time.sleep(random.randint(5, 15))
#     driver.get(linkdin_url)
#     time.sleep(random.randint(7, 15))
#     driver.get(sales_nav_url)

#     # Process the chunk
#     process_chunk(last_processed_row, chunk_size, csv_file, driver)

#     # Update the marker file
#     with open(processed_marker_file, "w") as f:
#         f.write(str(last_processed_row + chunk_size))

#     driver.quit()

# if __name__ == "__main__":
#     main()









import os
import random
import time
import pandas as pd
import undetected_chromedriver as uc
from login_driver import login_to_google
from scrape_everything import (
    visit_profile,
    extract_profile_data,
    append_to_csv,
    generate_account_summary,
    append_account_profile_summary,
    open_company_url,
    extract_html_content,
    extract_company_info,
    click_view_more_details,
    extract_company_details,
    update_csv_with_new_data,
    generate_company_summary,
    append_company_account_summary,
    generate_tech_alignment,
    split_and_store,
    read_file_based_on_techalignment,
    append_techalignment_and_messages,
    summarize_from_csv,
    store_summary_to_csv,
    process_connection_request_and_save,
    process_connection_request,
    send_message,
)

# URLs and credentials
google_login_url = "https://accounts.google.com/"
linkdin_url = "https://www.linkedin.com/"
sales_nav_url = "https://www.linkedin.com/sales/home"
email = "fatimasarwar.ai@gmail.com"
password = "#.Insert3434.#"

def log_error(message):
    """Log errors to a debugging file with a timestamp."""
    with open("debugging_log.txt", "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

def process_chunk(start_row, chunk_size, csv_file, driver):
    """Process a chunk of rows from the CSV file."""
    df = pd.read_csv(csv_file)
    end_row = min(start_row + chunk_size, len(df))
    rows_processed = 0

    for row_number in range(start_row, end_row):
        print(f"Processing row {row_number}...")
        try:
            # Skip if "Lead Saved" is already set to "Saved"
            # if df.loc[row_number, "Lead Saved"] == "Saved":
            #     print(f"Row {row_number} is already saved. Skipping...")
            #     continue

            rows_processed += 1
            # visit_profile(driver, row_number, csv_file)
            # time.sleep(random.randint(5, 20))
            # profile_data = extract_profile_data(driver)
            # append_to_csv(csv_file, profile_data, row_number)

            # account_summary = generate_account_summary(row_number + 1, csv_file)
            # append_account_profile_summary(row_number + 1, account_summary, csv_file)

            # open_company_url(driver, csv_file, row_number + 1)
            # time.sleep(random.randint(5, 12))
            # html_content = extract_html_content(driver)

            # company_name, industry, company_size, revenue, location = extract_company_info(html_content)
            # click_view_more_details(driver)
            # detailed_info = extract_company_details(driver)

            # if detailed_info:
            #     new_data = {
            #         "Company Name": company_name,
            #         "Industry": industry,
            #         "Company Size": company_size,
            #         "Revenue": revenue,
            #         "Location": location,
            #         **detailed_info,
            #     }
            #     update_csv_with_new_data(csv_file, row_number, new_data)

            # company_account_summary = generate_company_summary(row_number, csv_file)
            # append_company_account_summary(csv_file, row_number + 1, company_account_summary)

            # response_content = generate_tech_alignment(row_number, csv_file)
            # variables = split_and_store(response_content)
            # techalignment1_portfolio = read_file_based_on_techalignment(variables["techalignment1"])
            # techalignment2_portfolio = read_file_based_on_techalignment(variables["techalignment2"])

            # append_techalignment_and_messages(
            #     row_number + 1,
            #     variables["techalignment1"],
            #     variables["techalignment2"],
            #     variables["justification1"],
            #     variables["justification2"],
            #     csv_file,
            # )

            # final_summary = summarize_from_csv(csv_file, row_number)
            # store_summary_to_csv(csv_file, "Website Summary", final_summary, row_number)

            process_connection_request_and_save(csv_file, row_number)
            process_connection_request(row_number, csv_file, driver)
            # send_message(driver, csv_file, row_number)

            print(f"Completed processing row {row_number}.")
        except Exception as e:
            log_error(f"Error processing row {row_number}: {e}")

    print(f"Processed {rows_processed} rows in chunk ({start_row} to {end_row - 1}).")
    return rows_processed

def main():
    csv_file = "/media/abark/2fce48c5-6aff-4b5d-8579-0b1d2b28aefa/projects/eman/linked-scrapper/sales.csv"
    chunk_size = 50
    processed_marker_file = "processed_marker.txt"

    # Read the last processed row
    if os.path.exists(processed_marker_file):
        with open(processed_marker_file, "r") as f:
            last_processed_row = int(f.read().strip())
    else:
        last_processed_row = 0

    options = uc.ChromeOptions()
    options.add_argument("--remote-debugging-port=9224")  # Specify alternate port
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.190 Safari/537.36")
    driver = uc.Chrome(options=options)

    try:
        login_to_google(driver, google_login_url, email, password)
        time.sleep(random.randint(5, 15))
        driver.get(linkdin_url)
        time.sleep(random.randint(7, 15))
        driver.get(sales_nav_url)

        while True:
            rows_processed = process_chunk(last_processed_row, chunk_size, csv_file, driver)

            # Increment last processed row based on rows processed
            last_processed_row += chunk_size

            # Update the marker file
            with open(processed_marker_file, "w") as f:
                f.write(str(last_processed_row))

            print(f"Updated processed marker to row {last_processed_row}.")

            # Exit if no rows were processed in the chunk
            if rows_processed == 0:
                print("No more rows to process. Exiting...")
                break

            # Sleep for a random time between chunks
            time.sleep(random.randint(86400, 86400))
    except Exception as e:
        log_error(f"Script stopped: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
