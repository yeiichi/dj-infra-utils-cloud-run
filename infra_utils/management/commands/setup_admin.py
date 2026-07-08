"""Create the first Django admin user from environment variables.

This command is meant for containerized deployments where running Django's
interactive ``createsuperuser`` command is awkward, such as a one-off Cloud Run
Job. It is safe to run more than once: if the configured username already
exists, the command leaves it untouched and exits successfully.

Environment variables:
    DJANGO_SUPERUSER_USERNAME: Admin username to create. Defaults to ``admin``.
    DJANGO_SUPERUSER_EMAIL: Admin email address. Defaults to
        ``admin@example.com``.
    DJANGO_SUPERUSER_PASSWORD: Admin password. Required. If this is missing,
        the command skips creation instead of prompting.

Example:
    Run after migrations, with the password injected from Secret Manager::

        .venv/bin/python src/manage.py setup_admin
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    """Django management command for one-off admin user bootstrap.

    The command intentionally reads all input from environment variables so it
    can run non-interactively in Docker, Cloud Run Jobs, CI, or local scripts.
    It creates exactly one user: the username configured by
    ``DJANGO_SUPERUSER_USERNAME``.
    """

    help = 'Idempotent superuser creation for containerized environments.'

    def handle(self, *args, **options):
        """Create the configured superuser if it does not already exist.

        Args:
            *args: Positional arguments supplied by Django's command runner.
            **options: Parsed command options supplied by Django.

        Raises:
            CommandError: If Django fails while creating the superuser.
        """

        User = get_user_model()

        username = os.getenv('DJANGO_SUPERUSER_USERNAME', 'admin')
        email = os.getenv('DJANGO_SUPERUSER_EMAIL', 'admin@example.com')
        password = os.getenv('DJANGO_SUPERUSER_PASSWORD')

        if not password:
            self.stderr.write('Skipping setup_admin: DJANGO_SUPERUSER_PASSWORD env var not set.')
            return

        if User.objects.filter(username=username).exists():
            self.stdout.write(f"Superuser '{username}' already exists. Skipping.")
            return

        try:
            User.objects.create_superuser(username=username, email=email, password=password)
        except Exception as exc:
            raise CommandError(f'Failed to create superuser: {exc}') from exc

        self.stdout.write(self.style.SUCCESS(f'Successfully created superuser: {username}'))
