# smsbox

Receive SMS verification codes via Twilio. No webhooks, no ngrok, no server - just poll the API.

## Quickstart

```bash
cp .env.example .env
# Add your Twilio credentials (get them at console.twilio.com)
./run watch
```

## How it works

```mermaid
flowchart LR
    A[Twilio receives SMS] --> B[smsbox polls API]
    B --> C[Display message]
```

smsbox queries the Twilio Messages API every few seconds for incoming SMS to your number. When a new message arrives, it prints to stdout immediately.

## Commands

| Command | Description |
|---------|-------------|
| `./run watch` | Watch for incoming SMS in real-time |
| `./run list` | List recent messages |
| `./run numbers` | List your Twilio phone numbers |

<details>
<summary>All options</summary>

```
watch [-p PHONE] [-m MINUTES] [-i INTERVAL]
  -p, --phone     Phone number to watch (overrides .env)
  -m, --minutes   Look back N minutes (default: 10)
  -i, --interval  Poll interval in seconds (default: 5)

list [-p PHONE] [-m MINUTES] [-l LIMIT]
  -p, --phone     Filter by destination number
  -m, --minutes   Look back N minutes (default: 60)
  -l, --limit     Max messages to show (default: 50)

numbers
  List all phone numbers in your Twilio account
```

</details>

## Configuration

Copy `.env.example` to `.env` and add your credentials:

```bash
# Required
TWILIO_ACCOUNT_SID=ACxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxx

# Optional: default phone number to watch
TWILIO_PHONE_NUMBER=+14155551234
```

> [!NOTE]
> You can use either Auth Token (simpler) or API Key (more secure, revocable).
> See `.env.example` for both options.

## Install system-wide

```bash
uv tool install .
smsbox watch
```

## Use cases

- Receive verification codes from services that block VoIP (Yandex, banks, etc.)
- Debug Twilio SMS workflows without setting up webhooks
- Quick SMS monitoring during development

## Requirements

- Python 3.11+
- Twilio account with at least one phone number
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

## License

MIT
