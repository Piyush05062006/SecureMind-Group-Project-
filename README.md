# Secure Mind (Group Project)

A smart security camera system that watches your belongings. A phone acts as the camera, a computer detects when an object goes missing, and AI checks the clip before sending an email alert.

## Features

- Automatic object detection and labelling
- Manual object selection
- 30-second wait for a hidden or out-of-frame object to return
- AI verification of each incident, with reasoning
- Email alert with the video clip
- Web dashboard to start and stop the camera and see past incidents

## How long can an object be covered or out of frame?

| Situation | What happens |
|---|---|
| Missing for less than 5 seconds | Nothing |
| Missing for 5 seconds | The clip is held in memory and the system waits |
| Back within 30 seconds of last being seen | No incident, tracking continues |
| Still missing after 30 seconds | The clip is saved and checked by AI |
| Moved but still visible | Should not raise an alert |

- An object must be visible for 3 seconds before it is watched.
- After one incident, others in the next 30 seconds are skipped.
- A returning object is recognised by its tracking ID or by a new object of the same type. A manually selected object is searched for by its appearance.
- Stopping the camera during the wait drops that incident.

## How the clip is saved

1. The system keeps the last 15 seconds of video in memory (up to 15 frames per second, at most 960 pixels wide).
2. When an object has been missing for 5 seconds, that footage is set aside, showing the moments before and after it disappeared.
3. After the 30-second wait, the newest frames (up to 75) are added to show how the scene looks now.
4. The result is saved as an MP4 in `data/incidents/`, named `incident_item_<id>_<date>_<time>.mp4`.
5. MySQL stores the file path, time and AI reasoning. The video itself stays in the folder.

If the object returns in time, no clip is saved.

## How AI verification works

Up to 6 still frames from the clip are sent to Google Gemini, which answers:

| Answer | Meaning | Email |
|---|---|---|
| `ALARM` | The object is gone | Yes |
| `FALSE_ALARM` | The object is still there | No |
| `REVIEW` | Unclear, or AI unavailable | Yes (can be turned off with `ALERT_ON_REVIEW=false`) |

Clips up to 20 MB are attached to the email.

## Tech stack

FastAPI, YOLOv8, ByteTrack, OpenCV, LangGraph, Google Gemini, MySQL, HTML/CSS/JavaScript.

## Setup (Windows)

You need Python 3, Git, MySQL Server, a phone with the camera app, a Gemini API key and a Gmail App Password.

**Phone camera app:** [IP Webcam](https://play.google.com/store/apps/details?id=com.pas.webcam) (Android). Open it, tap **Start server** and use the IP address it shows.

1. Clone and install:

   ```
   git clone https://github.com/Piyush05062006/SecureMind-Group-Project-.git
   cd SecureMind-Group-Project-
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Create the database:

   ```sql
   CREATE DATABASE securemind_db;
   ```

3. Run `copy .env.example .env` and fill in your Gemini key, email details and MySQL username and password.
4. Start the app: `python -m uvicorn app.main:app`
5. Open http://127.0.0.1:8000/dashboard, enter your phone's IP address and click **Start camera**. Both devices must be on the same Wi-Fi.

In the video window, press `S` to select an object and `Q` to stop.

## Limitations

- The dashboard has no login, so do not expose it to the internet.
- Accuracy has not been measured yet.
- Similar-looking objects can be mistaken for each other.
- Frames are sent to Google Gemini and clips are sent by email.
