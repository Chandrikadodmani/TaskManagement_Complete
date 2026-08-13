# TaskFlow — Python Task Management Application

A beautiful full-stack task management application built with Python Flask, MySQL, HTML, CSS and JavaScript.

## Features

- User registration and login
- Secure password hashing
- Session-based authentication
- User-specific tasks
- Create, read, update and delete tasks
- Mark tasks as completed/pending
- Priority levels
- Due dates
- Search and filters
- Dashboard statistics
- Responsive mobile design
- Modern UI

## Setup

### 1. Create the database

Open MySQL Workbench or MySQL command line and run:

`database/schema.sql`

### 2. Create and activate a virtual environment

Windows:

`python -m venv venv`

`venv\Scripts\activate`

### 3. Install packages

`pip install -r requirements.txt`

### 4. Configure MySQL

The default settings are:

- Host: localhost
- User: root
- Password: empty
- Database: taskflow_db

If your MySQL password is not empty, edit `app.py` or set environment variables:

`MYSQL_HOST`
`MYSQL_USER`
`MYSQL_PASSWORD`
`MYSQL_DB`

### 5. Run

`python app.py`

Open:

http://127.0.0.1:5000

## Important

Change the Flask `SECRET_KEY` before deploying publicly.

Real-time WebSocket updates are not included in this version because they are optional. They can be added later with Flask-SocketIO.
