import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def login_to_google(driver, google_login_url, email, password):
    """Logs into Google account."""
    driver.get(google_login_url)
    wait = WebDriverWait(driver, 10)
    
    # Enter email
    time.sleep(10)
    email_input = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="identifierId"]')))
    email_input.send_keys(email)
    time.sleep(2)
    driver.find_element(By.XPATH, '//*[@id="identifierNext"]').click()
    
    # Wait for password field and enter password
    time.sleep(10)
    password_input = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@name="Passwd"]')))
    password_input.send_keys(password)
    driver.find_element(By.XPATH, '//*[@id="passwordNext"]').click()
    time.sleep(5)
