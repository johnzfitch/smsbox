# smsbox

Receive SMS verification codes via Twilio. No webhooks needed.

## Setup

```bash
cp .env.example .env
# Edit .env with your Twilio credentials from console.twilio.com
```

## Usage

```bash
# Watch for incoming SMS (real-time)
./run watch

# Watch a specific number
./run watch --phone +14155551234

# List recent messages
./run list

# List your Twilio phone numbers
./run numbers
```

## Install system-wide (optional)

```bash
uv tool install .
smsbox watch
```
