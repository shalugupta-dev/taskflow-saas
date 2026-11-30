# TaskFlow – Project Management SaaS Platform

A modern and responsive project management platform built with Django. TaskFlow helps teams organize workspaces, manage projects, assign tasks, track progress, and collaborate efficiently through a centralized dashboard.

## 🚀 Features

### User Management
- User registration and login
- Secure authentication
- User profile management
- Role-based access control

### Workspace Management
- Create and manage workspaces
- Add team members
- Workspace roles: Owner, Admin, and Member
- Manage team collaboration

### Project Management
- Create, update, view, and delete projects
- Project status and priority management
- Organize projects within workspaces

### Task Management
- Create and manage tasks
- Assign tasks to team members
- Set task priorities and due dates
- Filter and search tasks
- Update task statuses
- Add comments to tasks

### Kanban Board
- Organize tasks by status
- View task progress in a board layout
- Update task statuses

### Dashboard & Notifications
- Dashboard with project and task statistics
- Track task completion progress
- Activity logs
- Task notifications
- Notification management

### User Interface
- Premium purple SaaS design
- Responsive layout
- Bootstrap-based styling
- Clean and user-friendly interface

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| Django REST Framework | API framework |
| SQLite | Local database |
| PostgreSQL | Production database support |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| JavaScript | Frontend interactions |
| Git & GitHub | Version control |
| WhiteNoise | Static file serving |
| Gunicorn | Production application server |

## 📁 Project Structure

```text
taskflow-saas/
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
│
├── workspaces/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
│
├── projects/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
│
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
│
├── dashboard/
│   ├── migrations/
│   ├── views.py
│   └── urls.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── templates/
├── static/
├── media/
├── requirements.txt
├── .env.example
├── .gitignore
└── manage.py
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/shalugupta-dev/taskflow-saas.git
```

### 2. Open Project Directory

```bash
cd taskflow-saas
```

### 3. Create Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Generate a secure Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Add the generated key to `.env`:

```env
SECRET_KEY=your-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=
DATABASE_URL=
```

Keep your actual `.env` file private. Never commit secrets to GitHub.

### 7. Apply Database Migrations

```bash
python manage.py migrate
```

### 8. Create Superuser

```bash
python manage.py createsuperuser
```

### 9. Run Development Server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## 🧪 Run Project Checks

Check Django configuration:

```bash
python manage.py check
```

Check migration changes:

```bash
python manage.py makemigrations --check --dry-run
```

## 🔐 Security

- Environment-based secret key configuration
- Environment-based debug settings
- CSRF protection
- Django authentication
- Role-based access control
- Sensitive files excluded through `.gitignore`

## 🌐 Deployment

The project is prepared for production deployment using:

- Render – Web application hosting
- PostgreSQL – Production database
- Gunicorn – WSGI application server
- WhiteNoise – Static file management

Live application URL: Coming soon.

## 👩‍💻 Developer

**Shalu Gupta**

MCA Student | Python Developer | Django Developer

- GitHub: https://github.com/shalugupta-dev
- LinkedIn: https://www.linkedin.com/in/shalu-gupta76

## 📄 License

This project is developed for educational and portfolio purposes.

---

⭐ If you find this project interesting, feel free to explore the repository!
