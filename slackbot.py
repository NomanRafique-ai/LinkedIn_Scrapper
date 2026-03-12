import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from slack_bolt import App
from slack_sdk.errors import SlackApiError
import os
from login_driver import login_to_google

# Gmail and YouTube URLs
google_login_url = "https://accounts.google.com/"
linkdin_url = "https://www.linkedin.com/"
sales_nav_url = "https://www.linkedin.com/sales/home"
saved_search_url = "https://www.linkedin.com/sales/search/people?savedSearchId=1872533282"

# Login credentials
email = "fatimasarwar.ai@gmail.com"
password = "#.Insert3434.#"


from selenium import webdriver
from slack_sdk.errors import SlackApiError
from slack_bolt import App
import time
import random

# Slack Bot Token and Channel IDs
slack_token = ""
channel_ids = ["C07UG0FRS6B", "C086AT81E56"]  # Add all desired channel IDs here

def connect_to_new_driver(port):
    """Connect to a WebDriver session on a specific port."""
    options = webdriver.ChromeOptions()
    options.debugger_address = f"127.0.0.1:{port}"  # Specify the port to connect to
    driver = webdriver.Chrome(options=options)
    return driver

def send_slack_message(app, channels, message):
    """Function to send a message to multiple Slack channels using Slack Bolt."""
    for channel_id in channels:
        try:
            response = app.client.chat_postMessage(channel=channel_id, text=message)
            print(f"Message sent to Slack channel {channel_id}")
        except SlackApiError as e:
            print(f"Error sending message to Slack channel {channel_id}: {e.response['error']}")

def check_unread_messages(driver, app):
    """Function to check for unread LinkedIn messages."""
    driver.get("https://www.linkedin.com/sales/inbox/compose?filter=UNREAD")
    time.sleep(random.randint(5, 10))  # Randomized wait to avoid detection

    # Find unread message elements (based on 'is-unread' class)
    unread_messages = driver.find_elements(By.CLASS_NAME, 'is-unread')

    for message in unread_messages:
        # Extract person's name
        person_name = message.find_element(By.CLASS_NAME, 't-16').text
        # Extract person's profile link
        person_profile = message.find_element(By.TAG_NAME, 'a').get_attribute('href')

        # Prepare Slack message
        slack_message = f"New unread message from: {person_name} ({person_profile})"
        send_slack_message(app, channel_ids, slack_message)

def main():
    # Connect to WebDriver on a different port (e.g., 9223)
    driver = connect_to_new_driver(port=9223)
    #login_to_google(driver,google_login_url,email,password)
    time.sleep(10)
    driver.get(linkdin_url)
    
    # Initialize Slack app with Slack Bolt
    app = App(token=slack_token)

    # Start checking for unread messages in LinkedIn
    while True:
        check_unread_messages(driver, app)
        time.sleep(10800)  # Check every 3 hours

if __name__ == "__main__":
    main()
