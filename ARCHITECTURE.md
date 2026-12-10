# System Architecture

## 1. Overview

The Daily Expense Tracker is a web application built using Flask. It allows users to manage daily expenses, set budgets, and view spending summaries.

The application follows a simple client-server architecture.

## 2. Architecture Flow

```text
User
  |
  v
Web Browser
(HTML, CSS, JavaScript)
  |
  v
Flask Application
(app.py)
  |
  v
Database Helper
(database.py)
  |
  +----------------------+
  |                      |
  v                      v
SQLite                 PostgreSQL
(Local Development)    (Hosted Deployment)
                         |
                         v
                    Neon Database