# Django Infra Utils for Cloud Run

Small drop-in Django app for deployment helpers that are useful in
containerized environments such as Google Cloud Run.

This is intentionally shaped as a copy-in Django app, not a Python package.
Copy the `infra_utils/` directory into a Django project and enable it in
`INSTALLED_APPS`.

```python
INSTALLED_APPS = [
    # ...
    "infra_utils",
]
```

## Commands

### `setup_admin`

Creates a Django superuser from environment variables. It is safe to run more
than once: if the configured username already exists, the command exits without
changing it.

```shell
python manage.py setup_admin
```

Environment variables:

- `DJANGO_SUPERUSER_USERNAME`: admin username. Defaults to `admin`.
- `DJANGO_SUPERUSER_EMAIL`: admin email address. Defaults to
  `admin@example.com`.
- `DJANGO_SUPERUSER_PASSWORD`: admin password. Required. If omitted, the
  command skips creation without prompting.

Tip: in Google Cloud deployments, feed `DJANGO_SUPERUSER_PASSWORD` from Secret
Manager rather than storing it in source code, image layers, or plain deployment
configuration.

Example Cloud Run Job flow:

```shell
python manage.py migrate
python manage.py setup_admin
```

For Cloud Run deployments, run this command from a Cloud Run Job or another
one-off management task using the same image and environment as the web
service. Avoid running it in the normal web service startup path.
