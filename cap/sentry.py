# -*- coding: utf-8 -*-
#
# This file is part of CERN Analysis Preservation Framework.
# Copyright (C) 2026 CERN.
#
# CERN Analysis Preservation Framework is free software; you can redistribute
# it and/or modify it under the terms of the GNU General Public License as
# published by the Free Software Foundation; either version 2 of the
# License, or (at your option) any later version.
#
# CERN Analysis Preservation Framework is distributed in the hope that it will
# be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with CERN Analysis Preservation Framework; if not, write to the
# Free Software Foundation, Inc., 59 Temple Place, Suite 330, Boston,
# MA 02111-1307, USA.
#
# In applying this license, CERN does not
# waive the privileges and immunities granted to it by virtue of its status
# as an Intergovernmental Organization or submit itself to any jurisdiction.

"""Sentry error monitoring."""

import logging
import os

import sentry_sdk
from sentry_sdk.integrations.celery import CeleryIntegration
from sentry_sdk.integrations.flask import FlaskIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.scrubber import DEFAULT_DENYLIST, EventScrubber


def _env_list(name):
    """Read a comma-separated environment variable as a list."""
    value = os.environ.get(name, '')
    return [item.strip() for item in value.split(',') if item.strip()]


def init_sentry():
    """Initialize Sentry, only if the SENTRY_DSN environment variable is set.

    Environment variables:

    - SENTRY_DSN: project DSN. Without it, Sentry stays off.
    - SENTRY_ENVIRONMENT: environment name (default "production").
    - SENTRY_DENYLIST: extra comma-separated keys to scrub from events,
      added to sentry_sdk's DEFAULT_DENYLIST.
    - SENTRY_TRACES_SAMPLE_RATE: share of transactions to trace
      (default 0.0, no tracing).
    """
    dsn = os.environ.get('SENTRY_DSN')
    if not dsn:
        return

    sentry_logging = LoggingIntegration(
        level=logging.INFO,  # Capture info and above as breadcrumbs
        event_level=logging.ERROR,  # Send errors as events
    )
    denylist = DEFAULT_DENYLIST + _env_list('SENTRY_DENYLIST')

    sentry_sdk.init(
        dsn=dsn,
        integrations=[sentry_logging, FlaskIntegration(), CeleryIntegration()],
        include_local_variables=False,
        environment=os.environ.get('SENTRY_ENVIRONMENT', 'production'),
        traces_sample_rate=float(
            os.environ.get('SENTRY_TRACES_SAMPLE_RATE', 0.0)
        ),
        event_scrubber=EventScrubber(denylist=denylist, recursive=True),
    )
