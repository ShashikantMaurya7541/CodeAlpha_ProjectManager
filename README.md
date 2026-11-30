# CodeAlpha_ProjectManager

Task 3 - Project Management Tool (Trello/Asana style) built with Django.

## Features
- User registration, login, logout
- Create projects and add team members (by username)
- Project board with To Do / In Progress / Done columns
- Create tasks, assign them to members, move them between columns
- Comment on tasks

## Run locally
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations projects
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000
