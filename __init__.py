# -*- coding: utf-8 -*-
# ==============================================================================
# IrriPDN — QGIS Plugin Entry Point (v3.8.26)
# Organization : IrriPDN
# Author Email : irripdn@gmail.com
#
# Copyright (C) 2026 IrriPDN
#
# This QGIS plugin client is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or (at your
# option) any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
#
# Regarding Copyright and Strict Warning - The cloud computation API, backend
# algorithms, and user credentials are proprietary services. Sharing API
# credentials, automated abuse, or unauthorized access to the cloud backend is
# prohibited and may result in account suspension and legal action.
# ==============================================================================


def classFactory(iface):
    """Load PDNHydraulicCloudPlugin from main_plugin.py."""
    from .main_plugin import classFactory as _class_factory
    return _class_factory(iface)
