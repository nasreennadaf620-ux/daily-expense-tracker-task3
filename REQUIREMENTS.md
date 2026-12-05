# Software Requirements

## User and operating environment

The application is designed for one person using a modern web browser on a computer or mobile-sized screen. The backend runs locally with Python and Flask; records are stored in a local SQLite file.

## Functional requirements

| ID | Requirement |
|---|---|
| FR01 | The user can set or update a daily budget for the current date. |
| FR02 | The user can add an expense with a category, positive amount and optional note. |
| FR03 | The application calculates today's total spending. |
| FR04 | The application shows today's budget and the remaining amount. |
| FR05 | The user can view recent expenses and all saved expenses. |
| FR06 | The user can search expenses by category. |
| FR07 | The user can filter expenses by date. |
| FR08 | The user can edit an existing expense. |
| FR09 | The user can delete an existing expense after confirmation. |
| FR10 | The application retains data in SQLite when the browser is closed or the server is restarted. |

## Non-functional requirements

- **Usability:** labels, prompts and validation messages should make the main tasks understandable.
- **Responsiveness:** the interface should remain usable on narrower screens.
- **Data integrity:** amounts must be positive and finite; required category text must not be blank.
- **Reliability:** database connections must be closed after each operation; failed writes must roll back.
- **Security basics:** use parameterized SQL statements, server-side input validation and text-safe DOM rendering.
- **Maintainability:** keep the frontend, backend, database helper and documentation in separate files.
- **Portability:** use a local SQLite database and declare the Flask dependency in `requirements.txt`.

## Constraints

This is a local single-user learning project. It does not implement authentication, hosted multi-user access, encrypted cloud storage or integration with financial institutions.
