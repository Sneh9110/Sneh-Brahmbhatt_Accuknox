# AccuKnox – AI Security Engineer Trainee Assignment

**Candidate:** Sneh Brahmbhatt

## Overview
This repo has my solutions for the AccuKnox AI Security Engineer Trainee assignment.
Problem Statement 1 has three small Python programs (books API to SQLite, student scores
average + bar chart, CSV import to SQLite) plus links to my most complex Python and
database code. Assignment 2 has my written answers on LLM chatbots and vector databases,
and Assignment 3 links a project I'm proud of.

## Setup
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Problem Statement 1
| Task | Folder | How to run |
|---|---|---|
| 1. API data retrieval & storage | [ps1_1_books_api](ps1_1_books_api/) | `python ps1_1_books_api/fetch_books.py` (CLI) / `python ps1_1_books_api/fetch_books.py serve` (web UI) |
| 2. Data processing & visualization | [ps1_2_scores_chart](ps1_2_scores_chart/) | `python ps1_2_scores_chart/analyze_scores.py` |
| 3. CSV import to database | [ps1_3_csv_to_sqlite](ps1_3_csv_to_sqlite/) | `python ps1_3_csv_to_sqlite/import_users.py` |
| 4. Most complex Python code | [F1-Race-Strategy-Intelligence-Engine](https://github.com/Sneh9110/F1-Race-Strategy-Intelligence-Engine) | see below |
| 5. Most complex database code | [Civictrack – schema.prisma](https://github.com/Sneh9110/Civictrack/blob/main/prisma/schema.prisma) | see below |

### 4. Most complex Python code
**Link:** https://github.com/Sneh9110/F1-Race-Strategy-Intelligence-Engine

An F1 race strategy engine. It simulates a race lap by lap
([simulation/core.py](https://github.com/Sneh9110/F1-Race-Strategy-Intelligence-Engine/blob/main/simulation/core.py))
using four ML models I trained (lap time, tire degradation, pit stop time loss, safety car
probability), and recommends pit stop strategies. It also has a data pipeline with quality
checks and versioned storage, a FastAPI backend and Redis caching.

### 5. Most complex database code
**Link:** https://github.com/Sneh9110/Civictrack/blob/main/prisma/schema.prisma

The PostgreSQL schema (Prisma) for CivicTrack, an app for reporting and tracking civic
issues. 16 models and 9 enums (users, issues, comments, votes, departments, staff,
notifications, analytics, activity logs) with 26 relations - e.g. an issue links to the user
who reported it and the staff member it's assigned to. The generated
[migration](https://github.com/Sneh9110/Civictrack/blob/main/prisma/migrations/20250802094604_init_postgresql/migration.sql)
has 14 tables, 20 foreign keys and 10 indexes, and the
[dashboard API](https://github.com/Sneh9110/Civictrack/blob/main/app/api/dashboard/route.ts)
runs grouped counts on it for the stats.

## Assignment 2
See [assignment2/answers.md](assignment2/answers.md)

## Assignment 3
See [assignment3/README.md](assignment3/README.md)

## Video walkthrough
https://drive.google.com/drive/folders/1VRT8YykDqlmen_F4yclPlnk5OzUniSsA?usp=sharing
