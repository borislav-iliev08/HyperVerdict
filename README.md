# HyperVerdict

**A Django-powered platform connecting clients with independent professionals.**

HyperVerdict is a web application where clients can discover professionals, review their listings, request appointments, and communicate after an appointment is confirmed. Professionals can publish and manage their listings, respond to appointment requests, and communicate with clients. Administrators review submitted professional listings before they are marked as verified.

<td width="50%" align="center">
  <img src="https://github.com/user-attachments/assets/f0aad29a-5c39-4612-9aa9-cb49cb9d468d" alt="HyperVerdict Banner" width="100%" />
  <br/>
</td>

<p align="center">
  <a href="https://djangoproject.com"><img src="https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://postgresql.org"><img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://redis.io"><img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://docs.celeryq.dev/"><img src="https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://www.django-rest-framework.org/"><img src="https://img.shields.io/badge/Django_REST_Framework-A30000?style=for-the-badge&logo=django&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://www.brevo.com/"><img src="https://img.shields.io/badge/Brevo_SMTP-0B996E?style=for-the-badge"></a>
</p>

<h2 align="center">
  <a href="https://hyperverdict-production.up.railway.app">LIVE APPLICATION</a>
</h2>

---

## Branch strategy

The repository contains two branches with different purposes:

| Branch | Purpose |
|---|---|
| `main` | Production version used by the live application. |
| `master` | Local development and testing version. |

**The local installation instructions in this README use the `master` branch intentionally.**

The `master` branch represents the project version before the production deployment changes. It uses local PostgreSQL, Redis, local media storage, and SMTP configuration.

The live application continues to run independently from `main`. Cloning `master` is intended for developers who want to install, inspect, and test the project locally.

---

## Screenshots

The screenshots below are embedded from images uploaded to the project's GitHub issues.

<table>
  <tr>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/61786b95-950e-4b98-8b48-133f62ef85e4" alt="HyperVerdict home page" width="100%" />
      <br /><strong>Home page</strong>
    </td>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/8380bf41-4087-4d10-bf23-cfae27c5a6c5" alt="Professional listings" width="100%" />
      <br /><strong>Professional listings</strong>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/8dc933c2-9f2f-4f77-ba4b-e39fbb8bdff5" alt="Appointments page" width="100%" />
      <br /><strong>Appointments</strong>
    </td>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/03b9731a-2f73-4446-8ea3-749ff0f85dab" alt="Messages page" width="100%" />
      <br /><strong>Messages</strong>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/fbb533b8-7cb2-4581-bc40-4e0adac3b807" alt="About Us page" width="100%" />
      <br /><strong>About Us</strong>
    </td>
    <td width="50%" align="center">
      <img src="https://github.com/user-attachments/assets/542b68c4-7b31-42cf-b855-89237af4a9f0" alt="Contact page" width="100%" />
      <br /><strong>Contact</strong>
    </td>
  </tr>
</table>

---

## Core features

### Accounts and profiles

- Custom email-based user model (`ProfileBaseUser`) with Customer and Professional roles.
- Registration, login, logout, password change, and password reset flows.
- Separate profile records containing profile information such as biography, city, phone number, age, and profile picture.
- Profile editing and account deletion, with access restricted to the authenticated user's own record.
- Asynchronous welcome email after account registration.

### Professional directory and listings

- Public directory of professional listings.
- Search by listing title and professional first or last name.
- Filter listings by specialization category.
- Paginated listing results.
- Listing detail pages with professional information, specializations, review summaries, and recent reviews.
- Listing creation, editing, and deletion for authorized professionals.
- One professional profile can own one expert listing.
- New listings start unverified and enter the administrator review process.

### Listing verification

- Dedicated verification list for unverified listings.
- Verification detail page for staff or superusers.
- Education proof attachment for administrator review.
- Email notification when a listing is submitted and when it is verified.

### Appointments

- Appointment requests associated with a professional listing.
- Availability lookup for a selected date.
- Server-side validation of dates and available time slots.
- Appointment states: Pending, Confirmed, Rejected, Cancelled, and Completed.
- Professionals can confirm or reject pending appointment requests.
- Appointment calendar and detail views are restricted to the client or professional involved.
- Email notifications for new appointment requests and appointment decisions.
- A conversation is created asynchronously after an appointment is confirmed.

### Reviews

- Reviews associated with a professional listing and an author profile.
- Review title, written feedback, rating, and timestamps.
- Review listing, creation, editing, and deletion flows.
- Flagged reviews are excluded from public home-page review summaries and top-professional calculations.

### Direct messaging

- Conversations between a client and a professional.
- Conversation access restricted to its participants.
- Message creation and editing.
- Soft deletion of messages, preserving the conversation record.
- Read-state tracking when a conversation is opened.

### Contact and informational pages

- Home page with top-rated professionals and recent public reviews.
- About page.
- Contact form with configurable email delivery.

---

## User roles and access control

HyperVerdict uses Django's custom authentication model, Django groups, model permissions, and ownership-aware querysets.

| Role | Main capabilities |
|---|---|
| **Customer** | Manage their own profile, browse professional listings, create reviews, request appointments, and message professionals after an appointment is confirmed. |
| **Professional** | Manage their own professional listing, view and respond to appointment requests, and communicate with clients. |
| **Administrator** | Access the Django administration area and review or verify submitted professional listings. |

The `Clients` and `Experts` groups are populated with Django model permissions through a data migration. Views use permission checks to control actions, while filtered querysets restrict access to the relevant user's own records or conversations.

> **Authorization note:** Model permissions answer whether a user may perform an action on a model. Ownership restrictions are enforced separately in the relevant views and querysets. Administrative listing verification is restricted to staff or superuser accounts.

---

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python, Django 5.2, Django Class-Based Views |
| API | Django REST Framework, `APIView`, serializers, permission classes |
| Authentication and authorization | Django authentication, custom user model, groups, model permissions, session authentication |
| Database | PostgreSQL, `psycopg2` |
| Background jobs | Celery 5.7, Redis, Kombu |
| Email | Django email framework, SMTP, Brevo SMTP relay |
| Media storage | Django local file storage |
| Static files | Django staticfiles |
| Forms and validation | Django Forms, DRF serializers, custom validators, Pillow, `python-magic` |
| Testing | Django `TestCase`, DRF `APIRequestFactory`, `force_authenticate`, `model-bakery`, `unittest.mock` |

The application uses Django templates for its server-rendered interface and Django REST Framework for the appointment availability endpoint.

---

## Architecture

The project is divided into five Django feature applications and the main project package.

| Application | Responsibility |
|---|---|
| `accounts` | Custom user model, profiles, registration, authentication, password flows, account management, role permissions, and welcome email task. |
| `experts` | Professional listings, specializations, listing ownership, listing administration and verification, and listing notification tasks. |
| `appointments_api` | Appointment model, serializers, availability calculation, appointment views, permissions, document validation, and appointment email tasks. |
| `reviews` | Reviews, review forms, listing feedback, and public review presentation. |
| `communications` | Conversations, messages, participant-scoped access, read state, soft deletion, and conversation creation task. |
| `hyperverdict` | Project settings, URL configuration, Celery configuration, shared middleware, and common pages. |

### Main request and background-job flow

1. A user registers or performs an action through a Django view.
2. The view validates the request and applies authentication, permissions, and queryset restrictions.
3. Database changes are committed.
4. Work that should run outside the request cycle is queued with Celery, generally through `transaction.on_commit()`.
5. Celery workers consume the corresponding Redis queue and execute email or conversation tasks.

---

## Background processing

Celery uses Redis as both the broker and result backend. Tasks are routed to three direct-exchange queues:

| Queue | Work handled |
|---|---|
| `welcome` | Welcome email after registration. |
| `others` | Professional listing submission/verification emails and conversation creation after appointment confirmation. |
| `api` | Appointment request and appointment decision emails. |

Tasks use retry handling for recoverable failures. Queue dispatch is separated from the request flow so email delivery and conversation creation do not need to complete inside the user's page request.

For local development, Redis must be running before starting the Celery worker or using functionality that depends on the Redis cache.

---

## File storage and validation

The `master` branch uses Django's local filesystem storage.

Uploaded files are stored locally under the project's media directory:

- Profile pictures are stored locally.
- Professional education proofs are stored locally.
- Appointment documents are stored locally.

The education-proof and appointment-document fields accept PDF, JPG, JPEG, and PNG files. Custom validators check the uploaded file's detected MIME type and enforce a maximum file size of **20 MB**.

Static files are managed through Django's staticfiles application. During local development, Django's development server serves the collected or discovered static assets.

---

## Security

The project includes the following security and access-control measures:

- Custom Django user model with email as the authentication identifier.
- Django password validation, including a project-specific minimum-length validator.
- CSRF middleware and Django's session-based authentication.
- Environment-driven `ALLOWED_HOSTS` configuration.
- Permission checks for protected actions.
- Ownership-aware querysets for profile, listing, appointment, review, and conversation operations.
- Custom request-rate limiting middleware: 15 requests per session during a one-second window, excluding static and media paths.
- File extension, MIME type, and file-size validation for uploaded documents.
- Secrets and local environment files excluded from version control through `.gitignore`.

The local `.env` file contains machine-specific configuration and must not be committed to the repository.

---

## Local development

**This section installs the `master` branch.**

The `master` branch is intended for local development and testing. It uses a local PostgreSQL database, a local Redis instance, local media storage, and SMTP email configuration.

The instructions below do not install the production version from `main`.

### Prerequisites

- Python 3.10 or newer.
- PostgreSQL.
- Docker Desktop (for running Redis locally).
- Brevo SMTP credentials and a verified sender address for real email delivery.
- Git.

### 1. Clone the master branch

```bash
git clone --branch master --single-branch https://github.com/borislav-iliev08/HyperVerdict.git
cd HyperVerdict
```

The `--branch master` option is intentional: it selects the local-development version of the project.

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the committed `.env.example` file to `.env` in the project root.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

Open `.env` and replace the example values with valid credentials and settings for your local environment.

See the [Environment variables](#environment-variables) section below for the required configuration.

Do not commit your `.env` file. It is excluded through `.gitignore`.

### 5. Configure the local PostgreSQL database

Create a PostgreSQL database using the same name configured in `.env`.

For the example configuration, the database name is:

```text
hyperverdict_local
```

Make sure PostgreSQL is running and that the database username and password match your `.env` configuration.

### 6. Start Redis with Docker

Redis must be running before you start the Django application or the Celery worker.

**First, start Docker Desktop** and wait until the Docker Engine is fully running.

Then open PowerShell and create the Redis container:

```powershell
docker run -d --name hyperverdict-redis --restart unless-stopped -p 6379:6379 redis:7-alpine
```

This command downloads the Redis image if needed, creates a container named `hyperverdict-redis`, and exposes Redis on your local machine at port `6379`.

Verify that Redis is responding:

```powershell
docker exec hyperverdict-redis redis-cli ping
```

Expected response:

```text
PONG
```

**For subsequent starts**, after the container has already been created, use:

```powershell
docker start hyperverdict-redis
```

Do not run the initial `docker run` command again if the container already exists.

**Redis connection configuration**

The `master` branch already contains the Redis connection addresses in `hyperverdict/settings.py`:

| Component | Redis URL |
|---|---|
| Celery broker | `redis://127.0.0.1:6379/0` |
| Celery result backend | `redis://127.0.0.1:6379/0` |
| Django cache | `redis://127.0.0.1:6379/1` |

The `/0` and `/1` suffixes select separate logical databases inside the same Redis server. You do not need to connect Redis to PostgreSQL manually.

PostgreSQL remains the primary application database. Redis is a separate service used for Celery background tasks and Django caching.

**Important:** The Docker container must expose Redis on `127.0.0.1:6379` to match the default `master` settings. If you choose a different host port, update all three Redis URLs in `hyperverdict/settings.py` to use that port.

If port `6379` is already occupied by another Redis service or container, stop that service or use a different port and update the project settings accordingly.

### 7. Apply migrations

```bash
python manage.py migrate
```

### 8. Create an administrator account

```bash
python manage.py createsuperuser
```

### 9. Collect static files

```bash
python manage.py collectstatic --noinput
```

### 10. Start the Django development server

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

### 11. Start a Celery worker

Run this in a separate terminal with the virtual environment activated and Redis available.

**Windows**

```powershell
celery -A hyperverdict.celery:app worker -Q welcome,others,api --loglevel=INFO --pool=solo
```

**Linux / macOS**

```bash
celery -A hyperverdict.celery:app worker -Q welcome,others,api --loglevel=INFO
```

For local development, a single worker can listen to all three queues.

---

## Environment variables

The following variables are used by the `master` branch.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django cryptographic signing key. Keep it secret. |
| `DEBUG` | Enables Django debug mode when set to `True`. |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames. |
| `DATABASE_NAME` | Local PostgreSQL database name. |
| `DATABASE_USER` | Local PostgreSQL username. |
| `DATABASE_PASSWORD` | Local PostgreSQL password. |
| `DATABASE_HOST` | PostgreSQL host. |
| `DATABASE_PORT` | PostgreSQL port. |
| `EMAIL_HOST` | SMTP server hostname. |
| `EMAIL_PORT` | SMTP port. Defaults to `587`. |
| `EMAIL_HOST_USER` | SMTP username. |
| `EMAIL_HOST_PASSWORD` | SMTP password or SMTP key. |
| `EMAIL_USE_TLS` | Enables TLS for SMTP delivery. |
| `DEFAULT_FROM_EMAIL` | Sender address used for outbound application emails. |
| `CONTACT_EMAIL` | Destination address for contact-form messages. |

### Local testing configuration

Use the following configuration in `.env.example` as a starting point for your local `.env` file.

Replace every placeholder with a valid value for your own machine and service accounts.

**Important local configuration notes:**

- Create a PostgreSQL database named `hyperverdict_local` and use the matching local username and password.
- Make sure PostgreSQL is running on `127.0.0.1:5432`.
- Make sure the Redis Docker container is running and accessible at `127.0.0.1:6379`.
- Provide valid Brevo SMTP credentials and a verified sender address for real email delivery.
- Generate a unique local Django secret key. Do not reuse the example value.
- Keep `DEBUG=True` for local HTTP development.
- The `master` branch does not use `DATABASE_URL`, `REDIS_URL`, `CLOUDINARY_URL`, or `BREVO_API_KEY`.
- Redis connection settings are configured directly in the project settings rather than through `.env`.

**The application will not be fully functional if the example placeholders are left unchanged.** PostgreSQL and Redis must be running, and the environment variables must contain valid local settings.

Keep your real `.env` file private. Only `.env.example` should be committed to GitHub.

---

## Running tests

Run the complete Django test suite from the repository root:

```bash
python manage.py test
```

The project test suite uses Django's testing tools, Django REST Framework's `APIRequestFactory` and `force_authenticate`, `model-bakery` for model fixtures, and `unittest.mock` for isolating external side effects such as queued tasks.

The repository includes test modules covering appointment views and serializers, professional-listing models, and file validation. Run the Django test command from the project root after installing the dependencies.

---

## Project structure

```text
HyperVerdict/
├── accounts/             # Custom user, profiles, authentication and permissions
├── appointments_api/     # Appointment workflow, DRF views, serializers and tasks
├── communications/       # Conversations, messages and messaging tasks
├── experts/              # Professional listings, specializations and verification
├── reviews/              # Reviews and feedback
├── hyperverdict/         # Project settings, URLs, Celery app and middleware
├── templates/            # Django HTML templates
├── statics/              # CSS, JavaScript and static images
├── tests/                # Application tests
├── media/                # Local development media directory (ignored by Git)
├── requirements.txt      # Python dependencies
├── manage.py             # Django management entry point
└── README.md
```

---

## Future improvements

Potential next steps for the project include expanding automated test coverage, adding CI checks, improving observability for background jobs, and adding more API endpoints as the application evolves.

---

<p align="center">
  <strong>HyperVerdict</strong><br>
  Bringing clients and professionals together through a single platform.
</p>
