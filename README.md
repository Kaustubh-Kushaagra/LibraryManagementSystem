# 📚 MVTC Library Management System

A role-based Library Management System built with Django for the library at SCCL's Mines Vocational Training Center (MVTC), Naini Area. It covers the full book circulation cycle (request, approval, pickup, issue and return), member management, notifications, reports, audit logging and database backups.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Django](https://img.shields.io/badge/Django-6.0-darkgreen?logo=django)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple?logo=bootstrap)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue?logo=sqlite)

**Live site:** https://kk02.pythonanywhere.com

---

## Table of Contents

- [Features](#features)
- [User Roles and Permissions](#user-roles-and-permissions)
- [Book Circulation Workflow](#book-circulation-workflow)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Local Setup](#local-setup)
- [Environment Variables](#environment-variables)
- [Deploying to PythonAnywhere](#deploying-to-pythonanywhere)
- [Security Notes](#security-notes)
- [Known Limitations and Future Work](#known-limitations-and-future-work)
- [Author](#author)

---

## Features

**Circulation**
- Members request books; staff approve or reject; approved books wait for pickup
- Staff confirm collection, which creates the issue record and marks the book as Issued
- Members can request a return, **or staff can return a book directly** when the member brings it to the desk without using the app
- Returning a book clears any open return request, sets the book back to Available and notifies the member
- Approving a request checks that the book is still available, so the same book cannot be issued twice

**Dashboards (clickable)**
- Each role has its own dashboard, and the cards and book titles are links
- Head Librarian and Helper cards open the catalog or transaction list already filtered (for example Available, Issued or Overdue books)

**Catalog**
- Live AJAX search by title, author, publisher, category or accession number
- Filters for category and status, with sorting and pagination that keep the filters applied
- Rack and shelf location, donor and acquisition tracking
- Bulk import of books from an Excel file

**Members and staff**
- Staff can view members, activate or deactivate accounts and reset a member's password
- Both Head Librarian and Library Helper have these member-management tools
- Profile editing with employee information, department and designation

**Notifications**
- In-app notification center for requests, approvals, pickups, issues, returns and recommendations
- Email reminders for books that are due soon or overdue, sent by staff from the Administration page

**Reports and administration**
- Excel exports: books, members, issued books and overdue books
- Audit log of important actions
- Database backups: create, download and delete (available to both staff roles)
- Dark and light theme

---

## User Roles and Permissions

| Action | Member | Library Helper | Head Librarian |
|---|:---:|:---:|:---:|
| Browse and search catalog | ✅ | ✅ | ✅ |
| Request a book / request a return | ✅ | | |
| Recommend a book | ✅ | | |
| Approve or reject requests | | ✅ | ✅ |
| Confirm collection, issue and return books | | ✅ | ✅ |
| View members, reset passwords, activate or deactivate | | ✅ | ✅ |
| Import books from Excel | | ✅ | ✅ |
| Reports and exports | | ✅ | ✅ |
| Backups and reminders (Administration) | | ✅ | ✅ |
| Manage users | | | ✅ |

> The exact permissions are enforced in `accounts/decorators.py` (`library_helper_required` allows both staff roles; `head_librarian_required` allows only the Head Librarian). Check that file if you change a role's access.

---

## Book Circulation Workflow

```mermaid
flowchart TD
A[Member requests book] --> B[Staff review request]
B -->|Reject| C[Request rejected]
B -->|Approve| D[Ready for pickup]
D --> E[Staff confirm collection]
E --> F[Book Issued]
F --> G{How is it returned?}
G -->|Member requests return| H[Staff approve return]
G -->|Member brings it to the desk| I[Staff return directly]
H --> J[Book Available]
I --> J
```

| Book status | Meaning |
|---|---|
| Available | Can be requested |
| Pending Pickup | Approved, waiting for collection |
| Issued | With a member |
| Maintenance | Temporarily unavailable |
| Archived | Removed from circulation |

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 6.0 |
| Frontend | Django templates, Bootstrap 5, crispy-forms, vanilla JavaScript (AJAX), Flatpickr |
| Database | SQLite |
| Excel import and export | OpenPyXL |
| PDF support | ReportLab |
| Configuration | python-dotenv |
| Hosting | PythonAnywhere |

---

## Project Structure

```text
LibraryManagementSystem/
├── accounts/          Custom user model, roles, login, members, profiles
├── administration/    Backups, reminders, user management
├── audit/             Audit log
├── book_requests/     Request, approval and collection workflow
├── books/             Catalog, book detail, search and filters
├── config/            Settings and root URLs
├── dashboard/         Role-specific dashboards
├── donors/            Donor records
├── imports/           Excel book import
├── notifications/     In-app notifications
├── recommendations/   Member book recommendations
├── reports/           Excel exports
├── transactions/      Issue and return records
├── static/            CSS and images
├── templates/         HTML templates
├── manage.py
└── requirements.txt
```

---

## Local Setup

```bash
git clone https://github.com/Kaustubh-Kushaagra/LibraryManagementSystem.git
cd LibraryManagementSystem

python -m venv venv
# Windows:  venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the project root (see below), then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. The home URL redirects to the login page.

> `DEBUG` is set to `False` in `config/settings.py`. For local development, temporarily set it to `True` so that static files are served by `runserver`. Do not commit that change.

---

## Environment Variables

Settings are read from a `.env` file in the project root. This file is **not** committed to Git.

```env
SECRET_KEY=your-long-random-secret-key
EMAIL_HOST=smtp.example.com
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-email-password-or-app-password
```

- `SECRET_KEY` is **required**. The app will not start without it.
- The email settings are only needed for the due-date and overdue reminder emails. Mail is sent over SMTP on port 587 with TLS.

Generate a new secret key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## Deploying to PythonAnywhere

Updating the live site without losing data:

1. **Back up the database** before every update:
   ```bash
   cd ~/LibraryManagementSystem
   cp db.sqlite3 ~/db_backup_$(date +%F).sqlite3
   ```
2. Check that the server copy has no local edits: `git status` should say the working tree is clean. If it doesn't, stop and sort that out first.
3. Make sure `.env` contains `SECRET_KEY` **before** pulling or reloading.
4. Pull the new code: `git pull`
5. If the update changed models, run `python manage.py migrate`. If static files changed, run `python manage.py collectstatic`.
6. Click **Reload** on the PythonAnywhere **Web** tab.
7. Log in as each role and check that the data and dashboards look right.

To roll back the data, copy the backup file over `db.sqlite3` and reload.

`db.sqlite3`, `.env`, `media/` and `staticfiles/` are in `.gitignore`, so a `git pull` never overwrites live data.

---

## Security Notes

- Secrets live in `.env`, never in the repository.
- Member-management actions (including password reset) are restricted to staff accounts.
- The secret key used in the project's early commits has been replaced. If you fork this repository, generate your own key.
- Backups contain all user data. Only staff accounts can download them, so give staff roles only to trusted people.

---

## Known Limitations and Future Work

- Some actions (return, collect, activate or deactivate) use plain links rather than POST forms; moving them to POST with CSRF protection would be safer
- A dedicated "Issued Books" page for staff, with a Return button on every row
- Automated tests
- Fine calculation for late returns
- Barcode or QR code scanning
- Switching from SQLite to a server database for heavier use

---

## Author

**Kaustubh Kushaagra**, B.Tech CSE, ITER, SOA University, Bhubaneswar
Built during the internship at SCCL's Mines Vocational Training Center, Naini Area (13 July to 14 August 2026).

GitHub: https://github.com/Kaustubh-Kushaagra

This project was developed for educational and organizational use.
