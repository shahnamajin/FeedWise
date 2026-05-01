# FeedWise

FeedWise is a full-stack feedback collection and analysis system built with Django, Django REST Framework, MySQL, and a responsive Bootstrap frontend. Users can submit feedback, the backend performs sentiment analysis with VADER, feedback is stored in a structured database, and admins can review analytics through charts and a management dashboard.

## Features

- Responsive frontend for guest and authenticated feedback submission
- JWT-based login and registration flow
- Backend sentiment analysis using VADER
- Structured database storage with Django models
- Admin analytics dashboard with sentiment distribution and monthly trend charts
- User dashboard to review personal feedback history

## Tech Stack

- Python
- Django
- Django REST Framework
- MySQL
- Bootstrap 5
- Vanilla JavaScript
- Chart.js
- VADER Sentiment

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create a `.env` file from `.env.example` and update the database values if needed.
4. Create the MySQL database:

```sql
CREATE DATABASE feedwise_db;
```

5. Run migrations:

```powershell
python manage.py makemigrations
python manage.py migrate
```

6. Optional: load sample data:

```powershell
python create_dummy_data.py
```

7. Start the development server:

```powershell
python manage.py runserver
```

## Main Routes

- `/` - Feedback submission page
- `/login/` - Login
- `/register/` - Registration
- `/dashboard/` - User dashboard
- `/admin-dashboard/` - Admin analytics dashboard

## API Routes

- `/api/users/register/`
- `/api/users/login/`
- `/api/users/me/`
- `/api/feedback/`
- `/api/feedback/user/`
- `/api/summary/`
