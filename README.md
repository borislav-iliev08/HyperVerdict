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
  <a href="https://cloudinary.com"><img src="https://img.shields.io/badge/Cloudinary-3448C5?style=for-the-badge&logo=cloudinary&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://railway.com"><img src="https://img.shields.io/badge/Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white"></a>&nbsp;&nbsp;
  <a href="https://www.brevo.com/"><img src="https://img.shields.io/badge/Brevo-0B996E?style=for-the-badge"></a>&nbsp;&nbsp;
  <a href="https://whitenoise.readthedocs.io/"><img src="https://img.shields.io/badge/WhiteNoise-Static_Files-444444?style=for-the-badge"></a>
</p>


<p align="center">
  <a href="https://hyperverdict-production.up.railway.app">Live application</a> ·

</p>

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
| Database | PostgreSQL, `dj-database-url`, `psycopg2-binary` |
| Background jobs | Celery 5.7, Redis, Kombu |
| Media storage | Cloudinary, `django-cloudinary-storage` |
| Email | Django email framework, Anymail, Brevo API; SMTP fallback for local environments |
| Static files | WhiteNoise, Django staticfiles, compressed manifest storage |
| Forms and validation | Django Forms, DRF serializers, custom validators, Pillow, `python-magic` |
| Testing | Django `TestCase`, DRF `APIRequestFactory`, `force_authenticate`, `model-bakery`, `unittest.mock` |
| Hosting | Railway |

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

---

## File storage and validation

Cloudinary is used for uploaded media:

- Profile pictures use `MediaCloudinaryStorage`.
- Professional education proofs use `RawMediaCloudinaryStorage`.
- Appointment documents use `RawMediaCloudinaryStorage`.

The education-proof and appointment-document fields accept PDF, JPG, JPEG, and PNG files. Custom validators check the uploaded file's detected MIME type and enforce a maximum file size of **20 MB**.

Static assets are collected by Django and served in production through WhiteNoise using `CompressedManifestStaticFilesStorage`.

---

## Security

The project includes the following security and access-control measures:

- Custom Django user model with email as the authentication identifier.
- Django password validation, including a project-specific minimum-length validator.
- CSRF middleware and Django's session-based authentication.
- Environment-driven `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` configuration.
- Environment-driven HTTPS redirect and secure session/CSRF cookie settings.
- `SECURE_PROXY_SSL_HEADER` for HTTPS detection behind a reverse proxy.
- `X_FRAME_OPTIONS = 'SAMEORIGIN'`.
- Permission checks for protected actions.
- Ownership-aware querysets for profile, listing, appointment, review, and conversation operations.
- Custom request-rate limiting middleware: 15 requests per session during a one-second window, excluding static and media paths.
- File extension, MIME type, and file-size validation for uploaded documents.
- Secrets and local environment files excluded from version control through `.gitignore`.

Production secrets and service credentials must be configured as environment variables and must not be committed to the repository.

---

## Local development

### Prerequisites

- Python 3.13 (the current Railway runtime used for this project).
- PostgreSQL.
- Redis.
- A Cloudinary account for profile pictures and uploaded files.
- A Brevo API key and verified sender address for API-based email delivery, or SMTP credentials for a local fallback.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/borislav-iliev08/HyperVerdict.git
cd HyperVerdict
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3.13 -m venv .venv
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

See the [Environment variables](#environment-variables) section below for the complete local testing configuration.

Do not commit your `.env` file. It is excluded through `.gitignore`.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Collect static files

```bash
python manage.py collectstatic --noinput
```

### 8. Start the Django development server

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

### 9. Start a Celery worker

Run this in a separate terminal with the virtual environment activated and Redis available.

**Windows**

```bash
celery -A hyperverdict.celery:app worker -Q welcome,others,api --loglevel=INFO --pool=solo
```

**Linux / macOS**

```bash
celery -A hyperverdict.celery:app worker -Q welcome,others,api --loglevel=INFO
```

For local development, a single worker can listen to all three queues. The production deployment can run queue-specific workers separately.

---

## Environment variables

The following variables are read by the application or its integrated services. Configure only the values relevant to the environment you are running.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django cryptographic signing key. Keep it secret. |
| `DEBUG` | Enables Django debug mode when set to `True`. Use `False` in production. |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins, including the scheme (for example, `https://example.com`). |
| `DATABASE_URL` | PostgreSQL connection URL. |
| `DATABASE_NAME` | Database name when `DATABASE_URL` is not used. |
| `DATABASE_USER` | Database user when `DATABASE_URL` is not used. |
| `DATABASE_PASSWORD` | Database password when `DATABASE_URL` is not used. |
| `DATABASE_HOST` | Database host when `DATABASE_URL` is not used. |
| `DATABASE_PORT` | Database port when `DATABASE_URL` is not used. |
| `REDIS_URL` | Redis connection URL used by Celery and Django's cache backend. |
| `CLOUDINARY_URL` | Cloudinary connection URL used by Cloudinary storage. |
| `BREVO_API_KEY` | Brevo API key used by Anymail. |
| `DEFAULT_FROM_EMAIL` | Sender address used for outbound application emails. |
| `CONTACT_EMAIL` | Destination address for contact-form messages. |
| `EMAIL_HOST` | SMTP host; also used by the current contact-form availability check. |
| `EMAIL_PORT` | SMTP port (defaults to `587`). |
| `EMAIL_HOST_USER` | SMTP username when SMTP delivery is used. |
| `EMAIL_HOST_PASSWORD` | SMTP password when SMTP delivery is used. |
| `EMAIL_USE_TLS` | SMTP TLS setting (defaults to `True`). |
| `SECURE_SSL_REDIRECT` | Enables HTTPS redirection when set to `true`. |
| `SESSION_COOKIE_SECURE` | Sends session cookies over HTTPS when enabled. |
| `CSRF_COOKIE_SECURE` | Sends CSRF cookies over HTTPS when enabled. |
| `MEDIA_ROOT` | Optional local media root; defaults to the project `media/` directory. |

`DATABASE_URL` takes precedence over the individual `DATABASE_*` settings. When `BREVO_API_KEY` is present, the configured email backend uses Anymail's Brevo backend; otherwise Django falls back to its SMTP backend.

### Local testing configuration

Use the following configuration as a starting point for your local `.env` file.

Replace every placeholder with a valid value for your own machine and service accounts.

```dotenv
# Django
SECRET_KEY=GENERATE_A_LOCAL_SECRET_KEY
DEBUG=True

# PostgreSQL - LOCAL DATABASE
DATABASE_NAME=hyperverdict_local
DATABASE_USER=postgres
DATABASE_PASSWORD=YOUR_LOCAL_POSTGRES_PASSWORD
DATABASE_HOST=127.0.0.1
DATABASE_PORT=5432

# Hosts
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=

# Brevo SMTP configuration
EMAIL_HOST=smtp-relay.brevo.com
EMAIL_PORT=587
EMAIL_HOST_USER=YOUR_BREVO_SMTP_LOGIN
EMAIL_HOST_PASSWORD=YOUR_BREVO_SMTP_KEY
EMAIL_USE_TLS=True

# Verified sender and contact recipient
DEFAULT_FROM_EMAIL="HyperVerdict <YOUR_VERIFIED_EMAIL>"
CONTACT_EMAIL=YOUR_RECEIVING_EMAIL

# Brevo API
BREVO_API_KEY=YOUR_BREVO_API_V3_KEY

# Cloudinary
CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME

# Redis
REDIS_URL=redis://127.0.0.1:6379/0

# Local security settings
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
```

**Important local configuration notes:**

- Create a PostgreSQL database named `hyperverdict_local` and use the matching local username and password.
- Make sure PostgreSQL is running on `127.0.0.1:5432`.
- Make sure Redis is running on `127.0.0.1:6379`. Redis is used by Celery and Django's cache backend, including the rate-limit middleware.
- Provide valid Cloudinary credentials to test profile-picture and document uploads.
- For real email delivery, provide a valid Brevo API v3 key and a sender address verified in Brevo.
- The SMTP credentials are used when the Brevo API key is not configured. When `BREVO_API_KEY` is present, Anymail uses the Brevo API backend instead.
- `EMAIL_HOST` must still be configured because the contact form checks its presence before allowing message submission.
- Generate a unique local Django secret key. Do not reuse the example value.
- Keep `DEBUG=True` and the secure redirect/cookie flags set to `False` only for local HTTP development.

**The application will not be fully functional if the example placeholders are left unchanged.** All required environment variables must contain valid values, and PostgreSQL and Redis must be running. Cloudinary and Brevo credentials are required for testing their respective integrations.

Keep your real `.env` file private. Only `.env.example` should be committed to GitHub.

---

## Running tests

Run the complete Django test suite from the repository root:

```bash
python manage.py test
```

The project test suite uses Django's testing tools, Django REST Framework's `APIRequestFactory` and `force_authenticate`, `model-bakery` for model fixtures, and `unittest.mock` for isolating external side effects such as queued tasks.

The repository includes test modules covering appointment views and serializers, professional-listing models, and file validation. Run the Django test command from the project root after installing the development dependencies.

---

## Production deployment

The current production deployment uses Railway and separates the web application from background processing.

| Component | Responsibility |
|---|---|
| Railway web service | Runs Django through Gunicorn. |
| Railway worker service | Runs Celery workers for the `welcome`, `others`, and `api` queues. |
| Railway PostgreSQL | Persistent relational database. |
| Railway Redis | Celery broker/result backend and Django cache. |
| Cloudinary | Profile-picture and uploaded-document storage. |
| Brevo | Transactional email delivery through the Anymail integration. |

Production configuration is supplied through Railway environment variables. Static files are collected during deployment and served with WhiteNoise. Database schema changes are applied using Django migrations.

**Live application:** <https://hyperverdict-production.up.railway.app/>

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
