

# AI Automations – Bug Triage Workflow

## Project Overview

The Bug Triage Workflow is a Python Flask-based web application that receives, validates, classifies, and manages software bug reports.

It includes a human approval process and mock integrations to demonstrate automated bug-handling workflows.

## Features

- Submit software bug reports through a web form.
- Validate required input fields.
- Classify bugs based on severity.
- Detect duplicate bug reports.
- Add valid reports to a mock review queue.
- Approve or reject reports through human review.
- Simulate notification and issue-tracking services.
- Retry failed mock service actions up to three times.
- Maintain workflow activity logs.
- Provide a health-check endpoint.
- Display bug statistics on a dashboard.

## Technology Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Unittest

## Project Structure

```text
Bug-Triage-Workflow/
│
├── main.py
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── tests/
│   └── test_workflow.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

1. Clone or download this repository.
2. Open the project folder in a terminal.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start the Flask application:

```bash
python main.py
```

Open this URL in your browser:

```text
http://127.0.0.1:5000
```

## Run Tests

Execute the test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite checks:

- Dashboard loading
- Valid bug submission
- Invalid bug submission
- Duplicate bug detection
- Health endpoint
- Mock connector retry mechanism

## Workflow

1. A user submits a bug report.
2. The application validates the submitted information.
3. The bug is classified based on severity.
4. Duplicate reports are detected.
5. Valid reports are added to the mock review queue.
6. A human reviews and approves or rejects the report.
7. After approval, mock notification and issue-tracking actions are executed.
8. Failed mock actions are retried up to three times.
9. All workflow events are recorded in activity logs.

## Safety and Limitations

This project uses simulated connectors for demonstration purposes.

It does not send real notifications, create actual issue-tracking tickets, or perform external actions.

Human approval is required before the simulated external workflow begins.

## Project Purpose

This project demonstrates basic AI automation workflow concepts, input validation, bug classification, duplicate detection, human-in-the-loop approval, retry handling, and activity logging.
