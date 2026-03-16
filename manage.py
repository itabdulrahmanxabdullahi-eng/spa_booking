#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import sys
import os

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spa_booking.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
