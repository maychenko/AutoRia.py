# AutoRia Clone — Automotive Marketplace (Python / Django)

A full-stack automotive marketplace web application inspired by AutoRia. Developed as a comprehensive course project, this system features a robust RESTful API built with Django REST Framework (DRF), complete with vehicle metadata management, dynamic filtering, and user listings.

---

## Target Audience & Key Benefits

- **Audience:** Python / Django Developers, Full-Stack Engineers, Technical Recruiters.
- **Purpose:** Demonstrates Django ORM database modeling, DRF serializers, custom API viewsets, and complex relational data structures for automotive domains.
- **Key Advantages:**
  - **Django REST Framework:** Clean, scalable REST API architecture using ViewSets and Serializers.
  - **Comprehensive Domain Model:** Relational structure mapping car makes, models, body types, fuel types, regions, and specifications.
  - **Media Processing:** Built-in handling for vehicle image galleries and attachments.

---

## Tech Stack & Tools

- **Backend Framework:** Python / Django
- **API Architecture:** Django REST Framework (DRF)
- **Database & ORM:** PostgreSQL / Django ORM
- **Authentication & Security:** Session / JWT Authentication
- **Environment & Dependencies:** `Pipfile` / `requirements.txt`

---

## Architecture & System Design

```
AutoRiaClone/
├── manage.py                # Django management script
├── requirements.txt         # Project dependencies
├── apps/ (or project modules)
│   ├── vehicles/            # Vehicle listings, makes, models, categories
│   ├── users/               # Custom user profile & authentication
│   ├── media/               # Uploaded car photos and assets
│   └── api/                 # DRF serializers, viewsets, and URL routing
└── core/                    # Django project configuration (settings.py, urls.py)
```

---

## Key Features & Functional Modules

- **Vehicle Listings Management:** Complete CRUD functionality for creating, updating, and removing car advertisements.
- **Advanced Search & Filtering:** Filter listings by make, model, price range, manufacturing year, fuel type, and region.
- **Dynamic Lookup Data:** REST endpoints delivering brand lists, model hierarchies, and specification choices.
- **User Profiles & Favorites:** Capabilities for managing user listings and saved vehicles.

---

## Getting Started & Local Setup

### Prerequisites

- Python 3.10+
- PostgreSQL (or SQLite for local development)

### Installation & Execution

1. Clone the repository:
   ```
   git clone [https://github.com/maychenko/YourRepoName.git](https://github.com/maychenko/YourRepoName.git)
   cd YourRepoName
   ```

2. Create and activate a virtual environment:
   ```
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Apply database migrations:
   ```
   python manage.py migrate
   ```

5. Create a superuser (admin access):
   ```
   python manage.py createsuperuser
   ```

6. Run the local development server:
   ```
   python manage.py runserver
   ```
   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.
