import os.path
import tkinter as tk 
from tkinter import filedialog
import sys, os
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager 
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from datetime import datetime
import time, random

def window_setup():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    try:
        login_file = filedialog.askopenfilename(
            title="Select File", 
            filetypes=[("Text Files", "*.txt")]
        )
        root.destroy()
        
        if login_file:
            print(f"\n📂 Selected file: {login_file}")
            return open(login_file, 'r', encoding='utf-8')
        else:
            print("❌ No file selected.")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user...")
        sys.exit(0)

def write_to_file(directory, filename, content):
    file_path = os.path.join(directory, filename)
    try:
        with open(file_path, 'a', encoding="utf-8") as f:
            f.write(content + '\n')
        print(f"✅ Successfully wrote to {file_path}")
    except Exception as e:
        print(f"❌ An error occurred while writing to the file: {e}")

def comcst():
    file = window_setup()
    desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop')
    GoodMail = 0
    BadMail = 0
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Initialize Chrome options
    options = Options()
    options.add_experimental_option('detach', True)
    
    # Initialize WebDriver
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager(driver_version="138.0.7204.92").install()),
        options=options
    )
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )
    
    try:
        
        if file:
            for email in file:
                clean = email.strip()
                if not clean:
                    continue
                try:
                    print(f"\n🔍 checking {clean}")
                    # driver.implicitly_wait(2)
                    url = "https://login.xfinity.com/login"
                    driver.get(url)
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.ID, "user"))
                    )
                    try:
                        WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.ID, "onetrust-close-btn-container")))
                        driver.find_element(By.ID, "onetrust-close-btn-container").click()
                    except:
                        print("I")
                        # continue

                    # driver.find_element(By.ID, "user").clear()
                    driver.find_element(By.ID, "user").send_keys(clean)
                    time.sleep(random.uniform(1, 1.2))
                    driver.find_element(By.ID, "sign_in").click()
                    time.sleep(3)
                    
                    # Wait for either success or failure indication
                    try:
                        # Wait for potential error message
                        WebDriverWait(driver, 5).until(
                            EC.presence_of_element_located((By.ID, "user-hint"))
                        )
                        error_element = driver.find_element(By.ID, "user-hint")
                        if "The Xfinity ID you entered was incorrect. Please try again." in error_element.text.lower():
                            write_to_file(desktop_path, "BadMail.txt", f"{clean}:[{now}]")
                            BadMail += 1
                            print(f"❌ {clean} is not a valid email")
                        else:
                            write_to_file(desktop_path, "GoodMail.txt", f"{clean}:[{now}]")
                            GoodMail += 1
                            print(f"✅ {clean} is a valid email")
                    except:
                        # If no error message appears, assume success
                        write_to_file(desktop_path, "GoodMail.txt", f"{clean}:[{now}]")
                        GoodMail += 1
                        print(f"✅ {clean} is a valid email")
                        
                except KeyboardInterrupt:
                    print(f"❌ Error checking {clean}: Operation cancelled by user.")
                    break
                    # return None
                    # continue
                except Exception as e:
                    print(f"❌ Error checking {clean}: {e}")
                    write_to_file(desktop_path, "BadMail.txt", f"{clean}:[{now}] Error: {str(e)}")
                    BadMail += 1
                    continue
        else:
            print("❌ No file to process.")
            return None
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        
    finally:
        driver.quit()
        file.close() if file else None
        print("\n✅ Finished checking accounts.")
        print(f"✔️ Successful logins: {GoodMail}")
        print(f"❌ Failed logins: {BadMail}")

if __name__ == "__main__":
    comcst()