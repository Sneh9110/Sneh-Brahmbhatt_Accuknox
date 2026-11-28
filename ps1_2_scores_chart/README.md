# PS1.2 - Student Scores: Average + Bar Chart

Task was to fetch students' test scores from an API, calculate the average score and make
a bar chart of the data.

## Where the data comes from

I couldn't find a public API that gives student test scores, so I made a small dataset
myself (`data/students.json`, 10 students, one score each) and the script fetches it over
HTTP from GitHub's raw file URL:

```
https://raw.githubusercontent.com/Sneh9110/Sneh-Brahmbhatt_Accuknox/main/ps1_2_scores_chart/data/students.json
```

So it's a normal `GET` request that returns JSON, same as calling any REST API. If the
request fails (no internet, 404, bad JSON) the script prints why and uses the local copy of
the same file instead, so it still runs offline.

Data looks like this:

```json
[
  {"id": 1, "name": "Aarav", "score": 78},
  {"id": 2, "name": "Diya", "score": 92}
]
```

## How it works

`analyze_scores.py` does it in a few steps:

1. `get_data()` - fetches the JSON from the URL (falls back to the local file if needed)
2. `clean()` - keeps only students with a name and a numeric score between 0 and 100,
   anything else is skipped with a warning
3. `calc_stats()` - class average (rounded to 2 decimals), highest and lowest scorer
4. `print_summary()` - prints the scores and the stats in the terminal
5. `make_chart()` - bar chart with matplotlib, one bar per student, the score written on
   top of each bar, and a dashed red line for the class average. Saved to
   `output/scores_chart.png`

## Running it

From the repo root (after `pip install -r requirements.txt`):

```
python ps1_2_scores_chart/analyze_scores.py            # fetch + summary + save chart
python ps1_2_scores_chart/analyze_scores.py --show     # also opens the chart in a window
python ps1_2_scores_chart/analyze_scores.py --local    # skip the API, use the local file
```

Tests (API is mocked, so no internet needed):

```
cd ps1_2_scores_chart
python -m unittest test_scores -v
```

## Output

```
Fetching scores from https://raw.githubusercontent.com/Sneh9110/.../students.json

Name       Score
----------------
Aarav         78
Diya          92
Kabir         65
Ananya        88
Rohan         54
Isha          81
Vihaan        70
Meera         95
Arjun         61
Sara          84
----------------
Students : 10
Average  : 76.8
Highest  : Meera (95)
Lowest   : Rohan (54)

Chart saved to ...\ps1_2_scores_chart\output\scores_chart.png
```

![bar chart](output/scores_chart.png)

## Problems I ran into / edge cases

- First run the GitHub URL gave a 404 because I hadn't pushed the data file yet - that's
  actually how I tested the fallback to the local file.
- Bad records (no name, missing score, score as a string like `"80"`, score over 100 or
  below 0) are skipped with a message instead of crashing the script.
- `True` counts as an int in Python (`isinstance(True, int)` is True!) so I check for
  bools separately, otherwise `"score": true` would be treated as a score of 1.
- If there are no valid students left at all, it says so and exits instead of dividing
  by zero.
- On the chart the average line was going straight through the "78" label (76.8 is very
  close to 78), and the legend was covering a bar. Fixed it by giving the labels a white
  background and adding some room above 100 for the legend.
- Used the `Agg` backend for matplotlib when just saving the PNG, so it works even
  without a display and doesn't pop up a window unless you pass `--show`.
