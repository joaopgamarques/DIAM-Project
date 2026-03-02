# Flavor Network

A full-stack social cooking platform built with **Django** and **React**, where users can share recipes, participate in culinary challenges, and message each other.

## Features

- **Recipes** — Create, edit, and browse recipes with ingredients, steps, and nutritional info (calories, fat, carbs, proteins)
- **Feed** — Discover recipes shared by the community
- **Cookbook** — Each user has a personal cookbook to organize their recipes
- **Favorites** — Save recipes you love for quick access
- **Ratings & Comments** — Rate recipes (1-5 stars) and leave comments
- **Challenges** — Time-based cooking challenges where users submit recipes
- **User Profiles** — Customizable profiles with culinary preferences and dietary restrictions
- **Messages** — Direct messaging between users (React single-page app)
- **Admin Panel** — Manage users and challenges

## Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | Django 5.2, Django REST Framework   |
| Frontend    | Django Templates, Bootstrap 5       |
| Message App | React 18, React Router, Axios       |
| Database    | SQLite                              |
| Styling     | CSS3, Font Awesome, Google Fonts    |

## Prerequisites

- Python 3.10+
- Node.js 18+
- npm 9+

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/joaopgamarques/DIAM-Project.git
cd DIAM-Project
```

### 2. Set up the Django backend

```bash
pip install django djangorestframework django-cors-headers django-bootstrap5 pillow
```

Apply migrations and start the server:

```bash
cd flavornetwork
python manage.py migrate
python manage.py runserver
```

The Django app will be running at **http://127.0.0.1:8000**.

### 3. Set up the React message app

Open a **second terminal** and run:

```bash
cd flavornetwork/message-app
npm install
npm start
```

The React app will be running at **http://localhost:3000**.

### Both servers need to be running simultaneously

| Terminal 1 (Django)              | Terminal 2 (React)                  |
|----------------------------------|-------------------------------------|
| `cd flavornetwork`               | `cd flavornetwork/message-app`      |
| `python manage.py runserver`     | `npm start`                         |
| http://127.0.0.1:8000           | http://localhost:3000               |

The React message app communicates with the Django backend via REST API endpoints at `/network/api/`. CORS is configured to allow requests from `localhost:3000`.

## Project Structure

```
DIAM-Project/
├── flavornetwork/
│   ├── flavornetwork/          # Django project settings
│   │   ├── settings.py
│   │   └── urls.py
│   ├── network/                # Main Django app
│   │   ├── models.py           # Recipe, Profile, Challenge, Message, etc.
│   │   ├── views.py            # Views and API endpoints
│   │   ├── urls.py             # URL routing
│   │   ├── templates/          # Django HTML templates
│   │   └── static/             # CSS, JS, images
│   ├── message-app/            # React messaging app
│   │   ├── src/
│   │   │   ├── App.js          # Main app with routing
│   │   │   ├── MessagesPage.js # View messages
│   │   │   └── UsersDropdown.js# User selection component
│   │   └── package.json
│   ├── media/                  # User-uploaded images
│   ├── db.sqlite3              # SQLite database
│   └── manage.py
└── README.md
```

## API Endpoints

| Method | Endpoint                       | Description              |
|--------|--------------------------------|--------------------------|
| GET    | `/network/api/users/`          | List all users           |
| GET    | `/network/api/users/<id>/`     | Get user details         |
| POST   | `/network/api/messages/`       | Send a message           |
| GET    | `/network/api/messages/by_user/` | Get messages for a user |

## Creating an Admin User

```bash
cd flavornetwork
python manage.py createsuperuser
```

Admin users can access the Django admin panel at http://127.0.0.1:8000/admin/ and manage users/challenges from the app's navigation bar.

## Authors

- Joao Marques
- Ricardo Carvalho
- Ruben Gaspar
