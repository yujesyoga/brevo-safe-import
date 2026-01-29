# Brevo Safe Import

Import contacts to [Brevo](https://brevo.com) (formerly Sendinblue) while **respecting unsubscribes and blacklists**.

## Why?

When importing contacts from a CSV, you don't want to re-add people who previously unsubscribed. This script checks Brevo's blacklist before importing and skips those contacts.

## Installation

```bash
# Clone
git clone https://github.com/yujesyoga/brevo-safe-import.git
cd brevo-safe-import

# Install dependencies
pip install requests
```

## Setup

Set your Brevo API key:

```bash
# Option 1: Environment variable
export BREVO_API_KEY="your-api-key"

# Option 2: Config file
mkdir -p ~/.config/brevo
echo "your-api-key" > ~/.config/brevo/api_key
```

## Usage

```bash
# Basic usage
python brevo-safe-import.py contacts.csv 10

# With extra attributes
python brevo-safe-import.py contacts.csv 10 --attr SOURCE=website --attr CAMPAIGN=launch
```

### CSV Format

The script auto-detects common column names:

| Column | Alternatives |
|--------|-------------|
| Email | `email`, `Email`, `EMAIL` |
| First name | `first_name`, `nombre`, `Nombre`, `NOMBRE` |
| Last name | `last_name`, `apellidos`, `Apellidos`, `APELLIDOS` |

## Output

```
📂 Reading contacts.csv...
📋 150 contacts in file
🔍 Checking blacklist/unsubscribes...
🚫 12 emails in blacklist
✓ 138 valid, ⏭ 12 skipped (unsubscribed)

✅ Import completed:
   - Imported: 138
   - Skipped (unsubscribed): 12
   - Errors: 0
```

## License

MIT
