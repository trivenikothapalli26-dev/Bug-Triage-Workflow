# BugFlow -- AI Automation Bug Triage Workflow

**Internship Assignment:** AUTO-022 -- AI Automations: Bug Triage
Workflow\
**Project Type:** Individual prototype\
**Implementation:** Python (Flask), SQLite, HTML, CSS, JavaScript\
**Deployment:** Render\
**Repository:**
https://github.com/trivenikothapalli26-dev/Bug-Triage-Workflow\
**Live Demo:** https://bugflow-ai-8q1d.onrender.com

------------------------------------------------------------------------

## 1. Project Overview

BugFlow is a standalone prototype that demonstrates how incoming
software bug reports can be validated, classified, placed in a review
queue, and processed only after a human decision.

The prototype uses synthetic bug reports and mock services. It does not
connect to a real issue tracker, email account, messaging platform, or
company system. This keeps the demonstration self-contained and prevents
unintended external actions.

## 2. Objective

The objective is to demonstrate a clear bug-triage automation workflow
with:

-   A defined trigger for receiving bug reports.
-   Input validation before processing.
-   Priority classification.
-   Duplicate-report detection.
-   A human approval or rejection step.
-   Mock downstream actions after approval.
-   Activity logging and bounded retry handling.
-   Tests for normal, invalid, duplicate, and failure scenarios.

## 3. Tools and Technologies

  Tool / Technology   Purpose
  ------------------- -----------------------------------------------------
  Python              Workflow and backend logic
  Flask               Web application and request handling
  SQLite              Local storage for bug reports and activity logs
  HTML                Dashboard and bug-report form
  CSS                 Dashboard styling and responsive layout
  JavaScript          Client-side form validation and interface behaviour
  unittest            Automated workflow tests
  GitHub              Source-code repository
  Render              Hosted demonstration

## 4. Workflow Design

The workflow follows this sequence:

1.  **Trigger -- Bug report submitted:** A user submits a report through
    the dashboard form.
2.  **Input validation:** The application checks required fields and
    validates the report before processing.
3.  **Duplicate check:** A fingerprint is generated from the report
    details. A repeated report is identified and prevented from being
    added again.
4.  **Priority classification:** The report is assigned a priority based
    on the submitted severity and classification logic.
5.  **Review queue:** A valid report is stored with a pending status and
    waits for a human decision.
6.  **Human decision:** A reviewer can approve or reject the report.
7.  **Approved path:** Only after approval, the application runs the
    mock notification and mock issue-tracking actions.
8.  **Rejected path:** A rejected report is marked as rejected;
    downstream mock actions are not run.
9.  **Activity logging:** Workflow decisions, validation outcomes, and
    mock-action attempts are recorded in the activity log.

## 5. Input and Processing

The bug-report form accepts:

-   **Title** -- short description of the issue.
-   **Description** -- details about the issue.
-   **Reporter** -- name or identifier supplied for the report.
-   **Severity** -- selected severity level.

The application validates the required report information before
creating a bug record. If the title or description is empty, the report
is not created.

Duplicate detection uses a SHA-256 fingerprint derived from report
details. This helps prevent the same report from being submitted
repeatedly.

The application classifies report priority and records the resulting
status so that the dashboard can display the workflow state.

## 6. Human Approval and Mock Actions

Human review is a required control in the workflow. A report remains
pending until a reviewer explicitly approves or rejects it.

-   **If approved:** the prototype runs a mock notification action and a
    mock issue-tracking action.
-   **If rejected:** the report is marked rejected and the mock
    downstream actions are not executed.

These are simulated actions only. No real notification is sent and no
ticket is created in an external issue-tracking service.

## 7. Error Handling and Retry Behaviour

The mock connector logic supports bounded retries, with a maximum of
three attempts for a simulated connector failure. Each attempt is
recorded in the activity log.

The implementation also includes a recovery scenario in which an initial
attempt fails and a later retry succeeds. This behaviour is covered by
automated tests.

The prototype is designed to record failed attempts rather than retry
indefinitely.

## 8. Activity Logs and Dashboard

The dashboard provides an overview of:

-   Total bug reports.
-   Pending approval.
-   Approved reports.
-   Rejected reports.
-   Bug priority distribution.
-   Recent workflow activity.

The activity log records key events such as report receipt, validation,
classification, review-queue entry, human decisions, mock connector
attempts, and workflow completion.

## 9. Testing and Verification

### Automated tests

The local automated test suite was run using:

``` bash
python -m unittest discover -s tests -v
```

**Latest recorded result: 8 tests passed.**

The tests cover:

1.  Dashboard home page loads.
2.  Valid bug submission.
3.  Invalid bug submission.
4.  Duplicate bug submission.
5.  Health endpoint.
6.  Mock connector retries after repeated failure.
7.  Successful mock connector execution.
8.  Recovery after a failed first attempt.

### Live deployment checks

The deployed application was manually checked using synthetic test data.

  -----------------------------------------------------------------------
  Check                               Observed result
  ----------------------------------- -----------------------------------
  Dashboard initial state             All counts displayed as zero

  Submit a valid High-priority report Total = 1; Pending = 1

  Approve the report                  Pending = 0; Approved = 1

  Mock notification action            Successful in the activity log

  Mock issue-tracking action          Successful in the activity log

  Submit and reject a second report   Total = 2; Approved = 1; Rejected =
                                      1

  Submit the first report again       Duplicate message shown; total
                                      remained 2

  Submit with empty title and         Validation message shown; total
  description                         remained 2
  -----------------------------------------------------------------------

The live checks confirm the normal submission, approval, rejection,
duplicate-prevention, and invalid-input paths. Retry and recovery
behaviour was verified by the local automated test suite.

## 10. How to Run Locally

### Requirements

-   Python 3
-   pip

### Setup

Clone the repository:

``` bash
git clone https://github.com/trivenikothapalli26-dev/Bug-Triage-Workflow.git
cd Bug-Triage-Workflow
```

Install dependencies:

``` bash
pip install -r requirements.txt
```

Start the application:

``` bash
python main.py
```

Open the local dashboard:

``` text
http://127.0.0.1:5000
```

Check application health:

``` text
http://127.0.0.1:5000/health
```

Run automated tests:

``` bash
python -m unittest discover -s tests -v
```

## 11. Deployment

The prototype is deployed on Render using the GitHub repository.

-   **Build command:** `pip install -r requirements.txt`
-   **Start command:** `gunicorn main:app`
-   **Live application:** https://bugflow-ai-8q1d.onrender.com

The hosted version is intended for demonstration. The free hosting
environment may sleep when inactive, and its local SQLite data is not
configured with a persistent disk. Therefore, demonstration data may
reset after a restart or redeployment.

## 12. Limitations and Future Improvements

Current limitations:

-   The notification and issue-tracking connectors are mocks, not real
    integrations.
-   The prototype uses SQLite and is intended for demonstration-scale
    data.
-   The free hosting environment may sleep and does not provide
    persistent SQLite storage in this setup.
-   Priority classification uses rule-based logic rather than a trained
    machine-learning model.

Possible future improvements:

-   Add configurable priority rules.
-   Add reviewer authentication and role-based access.
-   Use persistent managed database storage for deployment.
-   Integrate a real issue tracker or notification service only with
    explicit authorization and appropriate safeguards.
-   Add more test cases for edge conditions and connector failures.

## 13. Conclusion

BugFlow demonstrates an end-to-end bug-triage automation prototype:
receiving synthetic reports, validating and classifying them, detecting
duplicates, waiting for human review, executing mock actions only after
approval, and recording workflow activity.

The implementation focuses on traceability, safe human oversight,
bounded retries, and testable behaviour. All external actions remain
simulated in this assignment prototype.
