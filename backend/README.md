# Healthy UI Backend (Go to Python Migration)

This is the backend service for the **Healthy UI Chrome** project, implemented in **Flask (Python)**.  
It provides REST APIs that return various functionality that will then be consumed by the Chrome Extension frontend and
user portal fronted
This backend can be used standalone for testing or integrated with the Chrome Extension frontend.

---

## Features Implemented

..NOTE These are work in progress endpoints, and may not be needed for further work in V2

- **Health Check Endpoint** (`/healthz`)  
  Returns a simple `"ok"` message to confirm the backend is running.

- **YouTube Data API (Mocked)** (`/api/youtube?ids=<video_ids>`)  
  Accepts a comma-separated list of YouTube video IDs and returns mocked statistics and titles.  
  *(This version uses placeholder data — no API keys required.)*

- **News Headlines API (Mocked)** (`/api/news?queries=<topics>`)  
  Accepts a comma-separated list of topics and returns mocked news headlines for each topic.

- **Fact-Check API (Mocked)** (`/api/factcheck?queries=<topics>`)  
  Accepts a comma-separated list of topics and returns mocked fact-check results.

---

## Getting started

we are using UV
https://github.com/astral-sh/uv
https://docs.astral.sh/uv/

(from the project root, i.e. not in the backend directory)

## start the DB service

docker compose up

## create virtual environment

uv venv .venv

## activate it

source .venv/bin/activate

## sync/install all python modules via uv

uv sync

## run the flask app via its development server

cd backend && python app.py
you should see a message like

* Serving Flask app 'app'
* Debug mode: on
  WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
* Running on http://127.0.0.1:5000
  Press CTRL+C to quit
* Restarting with stat
* Debugger is active!
* Debugger PIN: 752-457-810

visit
http://127.0.0.1:5000/
in a browser and you should see
a test response like (these endpoints will change but just to see that the server is working)

{
"endpoints": [
"/healthz",
"/api/youtube?ids=<ids>",
"/api/news?queries=climate,health",
"/api/factcheck?queries=global%20warming"
],
"ok": true,
"service": "Healthy UI Backend"
}

Next, try to run init_db.py to sset up the DB schema (make sure you have already run docker compose up so that the db
service is established)

perhaps in a new tab go the project root, make sure you are still in the python v env!


$ source .venv/bin/activate 
$ cd backend 
$ PYTHONPATH=./ python adaptors/repository/init_db.py

if all goes well, you should see  Created all tables successfully

how to review tables? 
use the PG CLI (post grese cli) 
OR jetbrains Data Grip (free license as a mcgill student) is a great UI for managing and reviewing all kinds of DBs 


## @anastasia's team, what are the next steps here?

A - create a video route and store test data (POST video log data) 
create a test 'video log route'
creat a video log manager in app_domain
try to connect to the DAO (database)
try to call this new video endpoint and see if you can store test data in the DB


B - create a video route and to GET  test data (GET video log data) 
creat a GET video data route in the flask app 
have that route call 'a fetcher function' in the app domain, which in turn calls a get_data from the DAO (repository/entities/video_log/dao)
return the information to flask 

in react, set up a new react qeury 
client/src/queries 
wrap the query in a useQuer Hook 

have that query execute from a test component somehwere on the dashboard 


# @todo

the python modules have evolved over multiple earlier iterations and these have gotten extremely bloated
they need to be rebuilt
we don't need most of the modules specified here, like jinja, blinker, catalog etc etc 