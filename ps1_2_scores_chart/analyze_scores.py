# PS1.2 - fetch student test scores from an API, work out the average,
# and draw a bar chart of it.
#
# The "API" is the students.json file in this repo, served by GitHub's raw
# file URL. There's no public API for student scores so I made my own data.
# If the request fails (no internet etc.) it falls back to the local copy.
#
# how to use:
#   python analyze_scores.py             (fetch, print summary, save chart)
#   python analyze_scores.py --show      (same, but also open the chart window)
#   python analyze_scores.py --local     (skip the API, just use the local file)

import argparse
import json
import sys
from pathlib import Path

import requests

API_URL = ("https://raw.githubusercontent.com/Sneh9110/Sneh-Brahmbhatt_Accuknox/"
           "main/ps1_2_scores_chart/data/students.json")

HERE = Path(__file__).parent
LOCAL_FILE = HERE / "data" / "students.json"
CHART_FILE = HERE / "output" / "scores_chart.png"


def fetch_scores(url=API_URL):
    print(f"Fetching scores from {url}")
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()  # 404 / 500 etc -> exception
    return resp.json()


def load_local(path=LOCAL_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_data(use_local=False):
    if use_local:
        print(f"Using local file {LOCAL_FILE}")
        return load_local()

    try:
        return fetch_scores()
    except (requests.RequestException, ValueError) as e:
        print(f"Couldn't get data from the API ({short_reason(e)})")
        print(f"Falling back to local file {LOCAL_FILE}")
        return load_local()


def short_reason(e):
    # requests errors are really long (whole urllib3 chain), so just say
    # what kind of problem it was. Timeout has to be checked before
    # ConnectionError because a connect timeout counts as both
    if isinstance(e, requests.Timeout):
        return "request timed out"
    if isinstance(e, requests.ConnectionError):
        return "could not connect, check your internet"
    if isinstance(e, requests.HTTPError) and e.response is not None:
        return f"HTTP {e.response.status_code}"
    if isinstance(e, ValueError):
        # covers the case where the response isn't valid json
        return "response was not valid JSON"
    return type(e).__name__


def clean(records):
    # only keep students that have a name and a score between 0 and 100.
    # anything else gets skipped with a warning instead of crashing
    students = []
    for r in records:
        if not isinstance(r, dict):
            print(f"  skipping {r!r}: not a student object")
            continue

        name = str(r.get("name") or "").strip()
        score = r.get("score")

        if not name:
            print(f"  skipping record {r}: no name")
            continue

        # bool is a subclass of int in python so check for it separately
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            print(f"  skipping {name}: score '{score}' is not a number")
            continue

        if score < 0 or score > 100:
            print(f"  skipping {name}: score {score} is out of range (0-100)")
            continue

        students.append({"name": name, "score": score})

    return students


def calc_stats(students):
    scores = [s["score"] for s in students]
    average = sum(scores) / len(scores)

    top = max(students, key=lambda s: s["score"])
    bottom = min(students, key=lambda s: s["score"])

    return {
        "count": len(scores),
        "average": round(average, 2),
        "highest": top,
        "lowest": bottom,
    }


def print_summary(students, stats):
    print()
    print(f"{'Name':<10} {'Score':>5}")
    print("-" * 16)
    for s in students:
        print(f"{s['name']:<10} {s['score']:>5}")
    print("-" * 16)
    print(f"Students : {stats['count']}")
    print(f"Average  : {stats['average']}")
    print(f"Highest  : {stats['highest']['name']} ({stats['highest']['score']})")
    print(f"Lowest   : {stats['lowest']['name']} ({stats['lowest']['score']})")
    print()


def make_chart(students, stats, save_to=CHART_FILE, show=False):
    import matplotlib
    if not show:
        matplotlib.use("Agg")  # no window needed, just save the png
    import matplotlib.pyplot as plt

    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(names, scores, color="#4a7bd0")

    # dashed line across the chart at the class average
    ax.axhline(stats["average"], color="#e0533d", linestyle="--",
               label=f"Class average ({stats['average']})")

    # write the score on top of each bar. the white box stops the average
    # line from running through the number when a score is close to it
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                str(score), ha="center", va="bottom", fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))

    ax.set_title("Student Test Scores")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    # extra room above 100 so the legend doesn't sit on top of any bars
    ax.set_ylim(0, 115)
    ax.set_yticks(range(0, 101, 20))
    ax.legend(loc="upper left")
    plt.tight_layout()

    save_to.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(save_to, dpi=120)
    print(f"Chart saved to {save_to}")

    if show:
        plt.show()
    plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Student scores -> average + bar chart")
    parser.add_argument("--local", action="store_true", help="use the local json instead of the API")
    parser.add_argument("--show", action="store_true", help="open the chart in a window too")
    args = parser.parse_args(argv)

    records = get_data(use_local=args.local)

    if not isinstance(records, list):
        print("Error: expected a list of students in the data")
        return 1

    students = clean(records)
    if not students:
        print("Error: no valid student scores found, nothing to do")
        return 1

    stats = calc_stats(students)
    print_summary(students, stats)
    make_chart(students, stats, show=args.show)
    return 0


if __name__ == "__main__":
    sys.exit(main())
