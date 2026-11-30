# PS1.3 - CSV Import to SQLite

Task was to write a Python script that reads user info (name, email) from a CSV file and
inserts it into a SQLite database.

I used Python's built-in `csv` and `sqlite3` modules, so nothing extra needs installing.

## The CSV

`data/users.csv` has 10 sample users I made up (the task didn't come with a file):

```
name,email
Aarav Patel,aarav.patel@example.com
Diya Shah,diya.shah@example.com
...
```

## How it works

`import_users.py`:

1. `read_users()` - reads the CSV with `csv.DictReader` and makes a list of
   `(name, email)` pairs
2. `insert_users()` - drops and recreates the `users` table (so every run starts fresh),
   inserts all the users with `executemany` (using `?` placeholders), commits, and reads
   the table back
3. `main()` - runs both and prints what's in the table

The table:

```sql
CREATE TABLE users (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT,
    email TEXT
);
```

## Running it

From the repo root:

```
python ps1_3_csv_to_sqlite/import_users.py
```

It creates `ps1_3_csv_to_sqlite/users.db` (not committed, it's in `.gitignore`).

## Output

```
Read 10 users from users.csv
Inserted 10 users into users.db

ID   Name            Email
---------------------------------------------
1    Aarav Patel     aarav.patel@example.com
2    Diya Shah       diya.shah@example.com
3    Kabir Mehta     kabir.mehta@example.com
4    Riya Sharma     riya.sharma@example.com
5    Rohan Verma     rohan.verma@example.com
6    Isha Gupta      isha.gupta@example.com
7    Vihaan Rao      vihaan.rao@example.com
8    Meera Nair      meera.nair@example.com
9    Arjun Singh     arjun.singh@example.com
10   Sara Khan       sara.khan@example.com
```

The table is recreated on every run, so running it again still gives the same 10 rows
instead of adding duplicates.
