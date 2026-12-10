# -*- coding: utf-8 -*-
#
# This file is part of Invenio.
# Copyright (C) 2017-2018 CERN.
#
# Invenio is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Flask application factories for Invenio flavours."""

from __future__ import absolute_import, print_function

import os

from invenio_app.factory import app_class, instance_path, invenio_config_loader
from invenio_base.app import create_app_factory
from invenio_base.wsgi import wsgi_proxyfix
from invenio_cache import BytecodeCache
from jinja2 import ChoiceLoader, FileSystemLoader

from .converter import SchemaVersionConverter
from .sentry import init_sentry

CAP_URL_MAP_CONVERTER = {
    # Key should match the variable name in URL
    'schema_version': SchemaVersionConverter,
}


def config_loader(app, **kwargs_config):
    """Add loading templates."""
    local_templates_path = os.path.join(app.instance_path, 'templates')
    if os.path.exists(local_templates_path):
        app.jinja_loader = ChoiceLoader(
            [
                FileSystemLoader(local_templates_path),
                app.jinja_loader,
            ]
        )

    app.jinja_loader = ChoiceLoader(
        [
            # mail templates
            FileSystemLoader('cap/modules/mail/templates'),
            FileSystemLoader('cap/modules/auth/templates'),
            # repo templates
            FileSystemLoader('cap/modules/repos/templates'),
            app.jinja_loader,
        ]
    )

    app.jinja_options = dict(
        app.jinja_options, cache_size=1000, bytecode_cache=BytecodeCache(app)
    )

    app.url_map.strict_slashes = False
    invenio_config_loader(app, **kwargs_config)

    app.config['SENTRY_DSN'] = None
    init_sentry()


create_api = create_app_factory(
    'invenio',
    config_loader=config_loader,
    blueprint_entry_points=['invenio_base.api_blueprints'],
    extension_entry_points=['invenio_base.api_apps'],
    converter_entry_points=['invenio_base.api_converters'],
    converters=CAP_URL_MAP_CONVERTER,
    wsgi_factory=wsgi_proxyfix(),
    instance_path=instance_path,
    app_class=app_class(),
)
