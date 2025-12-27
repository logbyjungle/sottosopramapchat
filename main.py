
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import difflib
from bs4 import BeautifulSoup
from discord_webhook import DiscordWebhook
from dotenv import load_dotenv
import os

load_dotenv()

URL = os.getenv("WEBHOOK")

options = Options()

options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--shm-size=2g")

driver = webdriver.Chrome(options=options)

while True:
    try:
        driver.get("https://map.ssmc.it/")
        break
    except Exception:
        time.sleep(5)



def get_chat_section(html):
    soup = BeautifulSoup(html, "html.parser")

    section = soup.find("section", class_="chat", attrs={"style": ""})

    if section is None:
        return ""

    return section.prettify()


previous = get_chat_section(driver.page_source)
tosend = False
ctype = "none"

discord_message = []

time.sleep(5)
while True:
    try:
        button = driver.find_element(
            By.CSS_SELECTOR, "button.leaflet-control-chat.leaflet-control-button"
        )
        break
    except Exception:
        time.sleep(5)

button.click()


def escapetext(text):
    chars = []
    for char in text:
        if char in "_*~#-*`>|":
            chars.append("\\")
        chars.append(char)
    return "".join(chars)


while True:
    try:
        current = get_chat_section(driver.page_source)

        if current != previous:
            diff = difflib.unified_diff(
                previous.splitlines(),
                current.splitlines(),
                fromfile="before",
                tofile="after",
                lineterm="",
            )

            for line in diff:

                if "message__sender" in line:
                    tosend = True
                    ctype = "sender"
                elif "message__content" in line:
                    tosend = True
                    ctype = "content"
                elif tosend:
                    discord_message.append(line[5:])
                    tosend = False
                    if ctype == "content":
                        text = escapetext(
                            discord_message[0] + " >> " + discord_message[1]
                        )
                        if URL:
                            webhook = DiscordWebhook(url=URL, content=text)
                            response = webhook.execute()
                        print(text)
                        discord_message = []
                else:
                    tosend = False

            previous = current

        time.sleep(5)
    except Exception:
        time.sleep(5)
        try:
            driver.refresh()
        except Exception:
            pass
