# AI Market Desktop App

A desktop application for managing and running AI models purchased from AI Market.

## Requirements

- **Windows 10+**
- **Docker Desktop** — must be installed and running
- **Python 3.10+** (for development)

## Setup (Development)

```bash
cd desktop-app
pip install -r requirements.txt
python main.py
```

## Build Executable

```bash
python build.py
```

This creates `dist/AIMarket-Setup.exe` — a single-file Windows executable.

## How it works

1. **Launch** — The app checks if Docker is installed. If not, it prompts you to download Docker Desktop.
2. **Login** — Enter your AI Market email and password to authenticate.
3. **Dashboard** — See all your purchased AI models.
4. **Download** — Click download to pull the model's Docker image from the server.
5. **Run** — Click run to start the model. Input/output is handled based on the model type (text, image, audio).

The app runs models inside Docker containers transparently — you never need to interact with Docker directly.
