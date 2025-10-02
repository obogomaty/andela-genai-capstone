## 🛠️ Troubleshooting

### Database Issues

For missing table column(s), or other related issues, you can drop the related table(s). NOTE: No migration files yet.

#### Drop the table(s)

> Assumption: **SQLite** client installed.

```sh
sqlite3 ./data/db.sqlite3
```

```sql
DROP TABLE <table_name>;
```

#### Drop the database

You can alternatively delete the entire database in `data/db.sqlite3` and restart the backend.

### Missing Dependencies

Run `uv sync --all-packages`

### Missing environment variables

Check the `.env.example` file for the respective app
