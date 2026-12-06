import os


# DATABASES CREDENTIALS
CENTRAL_DB_HOST = os.environ["CENTRAL_DB_HOST"]
CENTRAL_DB_USER = os.environ["CENTRAL_DB_USER"]
CENTRAL_DB_PASSWORD = os.environ["CENTRAL_DB_PASSWORD"]
CENTRAL_DB_NAME = os.environ["CENTRAL_DB_NAME"]

#  Flask
FLASK_SECRET_KEY = os.environ["FLASK_SECRET_KEY"]
SESSION_COOKIE_DOMAIN = os.environ["SESSION_COOKIE_DOMAIN"]

#  Email Credentials
NIKIFOROS_EMAIL = os.environ["NIKIFOROS_EMAIL"]
NIKIFOROS_EMAIL_PASSWORD = os.environ["NIKIFOROS_EMAIL_PASSWORD"]
PERSONAL_EMAIL = os.environ["PERSONAL_EMAIL"]

GITHUB = os.environ["GITHUB"]

#  URLS
AUTH_APP_URL = os.environ["AUTH_APP_URL"]
SERVER_UPTIME_MONITOR_URL = os.environ["SERVER_UPTIME_MONITOR_URL"]
LOCAL_UPTIME_MONITOR_URL = os.environ["LOCAL_UPTIME_MONITOR_URL"]

#  Downloadable Applications
ALLOWED_EXTENSIONS = {
                     ".dmg", ".pkg",                     # macOS
                     ".exe", ".msi",                     # Windows
                     ".appimage", ".deb", ".rpm",        # Linux
                     ".apk",                             # Android
                     ".ipa",                             # iOS
                     ".zip",                             # any platform
                     }
EXTENSION_TO_OS = [
    (".app/", "macOS"), (".dmg", "macOS"), (".pkg", "macOS"),
    (".exe", "Windows"), (".msi", "Windows"),
    (".appimage", "Linux"), (".deb", "Linux"), (".rpm", "Linux"),
    (".apk", "Android"),
    (".ipa", "iOS"),
]

ALLOWED_OPERATING_SYSTEMS = {"macOS", "Windows", "Linux", "Android", "iOS"}
DOWNLOADABLE_APPS_DIRECTORY = os.environ["DOWNLOADABLE_APPS_DIRECTORY"]
CLEARANCE = {"user": 1, "trusted": 2, "admin": 3}

# Landing Page
DEFAULT_LANDING_PAGE_CONTENT = ("Name: Nikiforos Rodopoulos\n"
        "Age: 24\n"
        "Country: Greece\n"
        "About me: Hellenic Military Academy graduate, served 6 years in the army with the rank of Staff Sergeant. "
        "After changing multiple units, commanding a remote outpost on the borders of Greece and training more than 1000 "
        "recruits, I decided to transition into coding, starting with Python in March 2026. On my way to building something "
        "that I or someone else can use, I learnt SQL basics. I adopted some good habits by asking AI to teach me any new "
        "principle I found on my way to building real-life applications for real-life problems. That's how I started "
        "RodMed, an AI tool for medical students. I found out that I could not find a good way to protect it from copying, "
        "so I decided to make a website and went into a rabbit hole of endless learning, and I realised that I would "
        "never know everything. But I am ok with that, as long as I learn as much as possible. To make the website I "
        "needed a server, of course. And the server needs Linux, so I started learning some basics on the way. A few "
        "principles of networking stood in front of me, and as I searched more about them I realised how important "
        "security is and tried to apply maximum security to all my projects. RodMed went down because of financial "
        "difficulties. At that point I had some months of not working on my skills, but then I realised I had to "
        "start over and try even harder. This time I did not want to rely on a paid service, and I decided to create "
        "a server on my laptop. With the guidance of AI it was not hard to understand what each principle meant, and it was "
        "not long until it was live on the internet, available for anyone who wants to try my projects. Adding some "
        "personal touches helped me not lose motivation, and a laugh or tease from my friends was enough to realise that "
        "step by step the whole project was evolving, even if it was not commercial or life-changing. Every day I am "
        "working on it and trying to apply some real tools that can be used not only as learning projects but as portfolio "
        "material too, hoping that an interviewer will look them up some day. If you have read this far, or even visited my "
        "website, thank you for your time.")