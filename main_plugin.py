# -*- coding: utf-8 -*-
# ==============================================================================
# PDN Hydraulic Cloud — QGIS Plugin Client (v3.8.30)
# Organization : IrriPDN
# Author Email : irripdn@gmail.com
#
# Copyright (C) 2026 IrriPDN
#
# This QGIS plugin client (main_plugin.py) is free software; you can redistribute
# it and/or modify it under the terms of the GNU General Public License as
# published by the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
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

import os
import gc
import tempfile
import json
import gzip
import math
import time
import uuid
import platform
import hashlib
import re
import csv
import io
import ssl
import socket
import threading
import urllib.request
import urllib.error
from collections import deque
from qgis.PyQt.QtCore import Qt, QSettings, QTimer, QEvent, QObject
try:
    from qgis.PyQt.QtCore import QMetaType
except ImportError:
    QMetaType = None
try:
    from qgis.PyQt.QtCore import QVariant
except ImportError:
    QVariant = None
from qgis.PyQt.QtGui import QColor, QFont, QDoubleValidator, QCursor, QKeySequence
from qgis.PyQt.QtWidgets import (
    QApplication, QDialog, QDockWidget, QStackedWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFormLayout, QGroupBox, QPushButton, QDoubleSpinBox, QLineEdit,
    QLabel, QMessageBox, QTextEdit, QTabWidget, QWidget, QScrollArea, QFrame,
    QRadioButton, QCheckBox, QComboBox, QMenu, QSplitter, QListWidget, QListWidgetItem,
    QSizePolicy, QShortcut, QToolBar
)
from qgis.core import (
    NULL, Qgis, QgsApplication, QgsTask, QgsMessageLog,
    QgsProject, QgsVectorLayer, QgsFeature, QgsFeatureRequest, QgsGeometry, QgsRectangle,
    QgsPoint, QgsPointXY, QgsLineString, QgsField, QgsWkbTypes, QgsMapLayerProxyModel,
    QgsVectorDataProvider, QgsSpatialIndex,
    QgsCoordinateTransform, QgsCoordinateReferenceSystem,
    QgsSymbol, QgsSingleSymbolRenderer, QgsRuleBasedRenderer, QgsSimpleMarkerSymbolLayer, QgsSimpleLineSymbolLayer,
    QgsMarkerLineSymbolLayer, QgsTemplatedLineSymbolLayerBase,
    QgsUnitTypes, QgsPalLayerSettings, QgsTextFormat, QgsTextBufferSettings,
    QgsVectorLayerSimpleLabeling, QgsRuleBasedLabeling, QgsEditorWidgetSetup,
    QgsVectorFileWriter, QgsAttributeTableConfig
)
from qgis.gui import QgsMapLayerComboBox, QgsFieldComboBox, QgsMapTool, QgsRubberBand, QgsVertexMarker
try:
    from qgis.core import QgsSnappingConfig, QgsTolerance
except Exception:
    QgsSnappingConfig = None
    QgsTolerance = None
import contextlib
from qgis.PyQt.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
try:
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction
from qgis.core import QgsGeometryGeneratorSymbolLayer

# ==============================================================================
# QT5 / QT6 & QGIS 3 / QGIS 4 SCOPED ENUM COMPATIBILITY CONSTANTS (v3.7.0)
# ==============================================================================
def _enum(parent, scoped_name, member_name, legacy_parent=None, legacy_attr=None):
    """Zero-safe scoped enum resolver for Qt5/Qt6 and QGIS 3/QGIS 4."""
    if parent is not None and scoped_name:
        scoped = getattr(parent, scoped_name, None)
        if scoped is not None:
            val = getattr(scoped, member_name, None)
            if val is not None:
                return val
    lp = legacy_parent if legacy_parent is not None else parent
    la = legacy_attr if legacy_attr is not None else member_name
    if lp is not None:
        val = getattr(lp, la, None)
        if val is not None:
            return val
    return None

_QT_DASH_LINE = _enum(Qt, "PenStyle", "DashLine")
_QT_CROSS_CURSOR = _enum(Qt, "CursorShape", "CrossCursor")
_QT_LEFT_BTN = _enum(Qt, "MouseButton", "LeftButton")
_QT_RIGHT_BTN = _enum(Qt, "MouseButton", "RightButton")
_QT_CTRL_MOD = _enum(Qt, "KeyboardModifier", "ControlModifier")
_QT_KEY_ESC = _enum(Qt, "Key", "Key_Escape")
_QT_KEY_RET = _enum(Qt, "Key", "Key_Return")
_QT_KEY_ENT = _enum(Qt, "Key", "Key_Enter")
_QT_KEY_Z = _enum(Qt, "Key", "Key_Z")
_QT_KEY_Y = _enum(Qt, "Key", "Key_Y")
_QT_LEFT_DOCK = _enum(Qt, "DockWidgetArea", "LeftDockWidgetArea")
_QT_RIGHT_DOCK = _enum(Qt, "DockWidgetArea", "RightDockWidgetArea")
_QT_TOP_TOOLBAR = _enum(Qt, "ToolBarArea", "TopToolBarArea")
_QT_APP_SHORTCUT = _enum(Qt, "ShortcutContext", "ApplicationShortcut")
_QT_WIDGET_SHORTCUT = _enum(Qt, "ShortcutContext", "WidgetWithChildrenShortcut")
_QT_USER_ROLE = _enum(Qt, "ItemDataRole", "UserRole")
_DOCK_CLOSABLE = _enum(QDockWidget, "DockWidgetFeature", "DockWidgetClosable")
_DOCK_MOVABLE = _enum(QDockWidget, "DockWidgetFeature", "DockWidgetMovable")
_DOCK_FLOATABLE = _enum(QDockWidget, "DockWidgetFeature", "DockWidgetFloatable")
_QLE_PASSWORD = _enum(QLineEdit, "EchoMode", "Password")
_QF_NO_FRAME = _enum(QFrame, "Shape", "NoFrame")
_QSP_EXPANDING = _enum(QSizePolicy, "Policy", "Expanding")
_QSP_FIXED = _enum(QSizePolicy, "Policy", "Fixed")
_QEV_WIN_STATE = _enum(QEvent, "Type", "WindowStateChange")
_WKB_LINE_GEOM = _enum(Qgis, "GeometryType", "Line", QgsWkbTypes, "LineGeometry")
_WKB_POINT_GEOM = _enum(Qgis, "GeometryType", "Point", QgsWkbTypes, "PointGeometry")
_MLP_LINE = _enum(QgsMapLayerProxyModel, "Filter", "LineLayer")
_MLP_POINT = _enum(QgsMapLayerProxyModel, "Filter", "PointLayer")
_MLP_POLY = _enum(QgsMapLayerProxyModel, "Filter", "PolygonLayer")
_MLP_RASTER = _enum(QgsMapLayerProxyModel, "Filter", "RasterLayer")
_VM_BOX = _enum(QgsVertexMarker, "IconType", "ICON_BOX")
_VM_CROSS = _enum(QgsVertexMarker, "IconType", "ICON_CROSS")
_VM_X = _enum(QgsVertexMarker, "IconType", "ICON_X")
_VM_CIRCLE = _enum(QgsVertexMarker, "IconType", "ICON_CIRCLE")
_RENDER_MM = _enum(Qgis, "RenderUnit", "Millimeters", QgsUnitTypes, "RenderMillimeters")
_DIST_METERS = _enum(Qgis, "DistanceUnit", "Meters", QgsUnitTypes, "DistanceMeters")
_MSG_INFO = _enum(Qgis, "MessageLevel", "Info")
_MSG_WARN = _enum(Qgis, "MessageLevel", "Warning")
_MSG_CRIT = _enum(Qgis, "MessageLevel", "Critical")
_MSG_SUCCESS = _enum(Qgis, "MessageLevel", "Success")
_TASK_CAN_CANCEL = _enum(QgsTask, "Flag", "CanCancel")
_SB_AS_NEEDED = _enum(Qt, "ScrollBarPolicy", "ScrollBarAsNeeded")
_SB_ALWAYS_ON = _enum(Qt, "ScrollBarPolicy", "ScrollBarAlwaysOn")
_QT_SHIFT_MOD = _enum(Qt, "KeyboardModifier", "ShiftModifier")
_QT_WINDOW = _enum(Qt, "WindowType", "Window")
_QT_WIN_MIN = _enum(Qt, "WindowType", "WindowMinimizeButtonHint")
_QT_WIN_MAX = _enum(Qt, "WindowType", "WindowMaximizeButtonHint")
_QT_WIN_CLOSE = _enum(Qt, "WindowType", "WindowCloseButtonHint")
_QT_VERTICAL = _enum(Qt, "Orientation", "Vertical")
_QSP_MIN_EXP = _enum(QSizePolicy, "Policy", "MinimumExpanding")
_WKB_POLY_GEOM = _enum(Qgis, "GeometryType", "Polygon", QgsWkbTypes, "PolygonGeometry")
_QVAR_STR = _enum(QMetaType, "Type", "QString", QVariant, "String")
_QVAR_DBL = _enum(QMetaType, "Type", "Double", QVariant, "Double")
_QVAR_INT = _enum(QMetaType, "Type", "Int", QVariant, "Int")
_QVAR_LONG = _enum(QMetaType, "Type", "LongLong", QVariant, "LongLong")


def _compute_stable_device_identity():
    """Returns a stable (device_id, device_info) tuple bound to this workstation."""
    qs = QSettings("PDNCloud", "HydraulicClient")
    saved_id = str(qs.value("stable_device_id", "") or "").strip()
    sys_name = platform.system() or "OS"
    rel_name = platform.release() or ""
    mach_name = platform.machine() or ""
    host_name = platform.node() or ""
    dev_info = f"{sys_name} {rel_name} | {mach_name} | {host_name}".strip(" |")
    if not saved_id:
        raw_fp = f"{host_name}|{mach_name}|{sys_name}|{uuid.getnode()}"
        saved_id = "DEV-" + hashlib.sha256(raw_fp.encode("utf-8")).hexdigest()[:16].upper()
        qs.setValue("stable_device_id", saved_id)
    return saved_id, dev_info

# Active QGIS interface reference injected by PDNHydraulicCloudPlugin or console launcher
_ACTIVE_IFACE = None


def _get_iface(obj=None):
    if obj is not None and getattr(obj, "iface", None) is not None:
        return obj.iface
    return _ACTIVE_IFACE


def _validate_https_url(url: str) -> str:
    """Hardens urllib requests (Bandit B310) by ensuring only HTTPS endpoints are opened."""
    u = str(url or "").strip()
    if not u.startswith("https://"):
        raise ValueError(f"Only HTTPS URLs are permitted for cloud requests: {u}")
    return u


_NO_INTERNET_MSG = "No internet connection. Please check your internet connection and try again."
_TIMEOUT_MSG = (
    "Request timed out — taking too long to respond. "
    "Please check your input layers (e.g., avoid contour or oversized layers) or check your internet connection and try again."
)


def _classify_network_exception(exc: Exception) -> str:
    """Distinguishes slow/timed-out requests from genuine offline / no-internet errors (never exposes URLs)."""
    with contextlib.suppress(Exception):
        reason = getattr(exc, "reason", None)
        if isinstance(exc, (TimeoutError, socket.timeout)) or isinstance(reason, (TimeoutError, socket.timeout)):
            return _TIMEOUT_MSG
        txt = f"{exc} {reason or ''}".lower()
        if "timed out" in txt or "timeout" in txt:
            return _TIMEOUT_MSG
    return _NO_INTERNET_MSG


def _sanitize_user_message(msg: str) -> str:
    """Ensures no server/endpoint URLs ever appear in user-facing popups, banners, or status labels."""
    s = str(msg or "")
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"\s+([.,:;!?])", r"\1", s)
    return s


def _safe_open_https(opener, req_or_url, timeout: float = 15.0):
    target_url = req_or_url.full_url if hasattr(req_or_url, "full_url") else str(req_or_url)
    _validate_https_url(target_url)
    return opener.open(req_or_url, timeout=timeout)  # nosec B310


# ==============================================================================
# QGIS 3.38+ / 3.44+ COMPATIBILITY HELPERS (ZERO DEPRECATION OR SIP C++ ERRORS)
# ==============================================================================
try:
    from qgis.PyQt import sip as _qgis_sip
except Exception:
    try:
        import sip as _qgis_sip
    except Exception:
        _qgis_sip = None


def _is_qgis_obj_alive(obj) -> bool:
    """Safely checks if a wrapped PyQGIS/PyQt C++ object is alive and not deleted."""
    if obj is None:
        return False
    try:
        if _qgis_sip is not None and hasattr(_qgis_sip, "isdeleted") and _qgis_sip.isdeleted(obj):
            return False
        if hasattr(obj, "isValid"):
            return bool(obj.isValid())
        return True
    except RuntimeError:
        return False
    except Exception:
        return False


_QMETATYPE_STRING = getattr(getattr(QMetaType, "Type", QMetaType), "QString", _QVAR_STR)
_QMETATYPE_DOUBLE = getattr(getattr(QMetaType, "Type", QMetaType), "Double", _QVAR_DBL)
_QMETATYPE_INT = getattr(getattr(QMetaType, "Type", QMetaType), "Int", _QVAR_INT)


def _make_qgs_field(name: str, kind: str = "double", length: int = 0) -> QgsField:
    """Creates a QgsField using QMetaType.Type on QGIS 3.38+/3.44+ so zero DeprecationWarnings are emitted."""
    k = (kind or "double").strip().lower()
    if k in ("str", "string", "text"):
        mt = _QMETATYPE_STRING
        t_name = "String"
    elif k in ("int", "integer"):
        mt = _QMETATYPE_INT
        t_name = "Integer"
    else:
        mt = _QMETATYPE_DOUBLE
        t_name = "Real"
    try:
        return QgsField(name, mt, t_name, length) if length > 0 else QgsField(name, mt)
    except Exception:
        qv = _QVAR_STR if k in ("str", "string", "text") else (_QVAR_INT if k in ("int", "integer") else _QVAR_DBL)
        return QgsField(name, qv, t_name, length) if length > 0 else QgsField(name, qv)


def _set_marker_line_placement(marker_line_layer, placement_kind: str = "center"):
    """Sets marker line placement using Qgis.MarkerLinePlacement on QGIS 3.38+/3.44+ (zero DeprecationWarnings)."""
    pk = (placement_kind or "center").strip().lower()
    if hasattr(Qgis, "MarkerLinePlacement"):
        mlp = Qgis.MarkerLinePlacement
        if pk == "first" and hasattr(mlp, "FirstVertex"):
            marker_line_layer.setPlacement(mlp.FirstVertex)
            return
        if pk == "last" and hasattr(mlp, "LastVertex"):
            marker_line_layer.setPlacement(mlp.LastVertex)
            return
        if hasattr(mlp, "CentralPoint"):
            marker_line_layer.setPlacement(mlp.CentralPoint)
            return
    if pk == "first" and hasattr(QgsTemplatedLineSymbolLayerBase, "FirstVertex"):
        marker_line_layer.setPlacement(_enum(QgsTemplatedLineSymbolLayerBase, "Placement", "FirstVertex"))
    elif pk == "last" and hasattr(QgsTemplatedLineSymbolLayerBase, "LastVertex"):
        marker_line_layer.setPlacement(_enum(QgsTemplatedLineSymbolLayerBase, "Placement", "LastVertex"))
    else:
        marker_line_layer.setPlacement(_enum(QgsTemplatedLineSymbolLayerBase, "Placement", "CentralPoint"))


def _set_layer_single_symbol(layer, symbol):
    """Safely assigns a single symbol to `layer` even if its current renderer is QgsEmbeddedSymbolRenderer or QgsRuleBasedRenderer."""
    if not _is_qgis_obj_alive(layer) or symbol is None:
        return
    try:
        rend = layer.renderer() if hasattr(layer, "renderer") else None
        if rend is not None and type(rend) is QgsSingleSymbolRenderer and hasattr(rend, "setSymbol"):
            rend.setSymbol(symbol)
        else:
            layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    except Exception:
        try:
            layer.setRenderer(QgsSingleSymbolRenderer(symbol))
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)


# ==============================================================================
# LIVE PRODUCTION GOOGLE CLOUD RUN URL & GOOGLE SHEET PERMISSION REGISTRY
# ==============================================================================
CLOUD_RUN_BASE_URL = "https://advance-pdn-hydraulic-api-280161510895.asia-south1.run.app"

FALLBACK_CLOUD_RUN_URLS = [
    CLOUD_RUN_BASE_URL,
]

CALCULATE_API_URL = f"{CLOUD_RUN_BASE_URL}/api/v1/calculate-network"
ALIGNMENT_API_URL = f"{CLOUD_RUN_BASE_URL}/api/v1/validate-alignment"
PERMISSION_API_URL = f"{CLOUD_RUN_BASE_URL}/api/v1/verify-permission"
PARSE_INPUTS_API_URL = f"{CLOUD_RUN_BASE_URL}/api/v1/parse-inputs"

_SHEET_PERM_CACHE = {}
_ACTIVE_SESSION_TOKENS = {}
_SESSION_TOKEN_LOCK = threading.Lock()


def _get_session_token(uid: str) -> str:
    with _SESSION_TOKEN_LOCK:
        return str(_ACTIVE_SESSION_TOKENS.get((uid or "").strip().lower(), "") or "")


def _set_session_token(uid: str, token: str) -> None:
    tok = str(token or "").strip()
    if not tok:
        return
    with _SESSION_TOKEN_LOCK:
        _ACTIVE_SESSION_TOKENS[(uid or "").strip().lower()] = tok


def _clear_session_token(uid: str = "") -> None:
    with _SESSION_TOKEN_LOCK:
        if uid:
            _ACTIVE_SESSION_TOKENS.pop(uid.strip().lower(), None)
        else:
            _ACTIVE_SESSION_TOKENS.clear()

IRRIPDN_ORG_NAME = "IrriPDN"
IRRIPDN_PRIMARY_EMAIL = "irripdn@gmail.com"
IRRIPDN_SECONDARY_EMAIL = "vaishnavizende06@gmail.com"
IRRIPDN_MOBILE = "9172577696"
IRRIPDN_PREMIUM_CONTACT_TEXT = (
    "Organization: IrriPDN\n"
    "Contact below to get premium services.\n"
    "Mob No.: 9172577696\n"
    "Primary Email: irripdn@gmail.com\n"
    "Secondary Email: vaishnavizende06@gmail.com"
)
TOOL_DENIED_MESSAGE = (
    "You are not allowed to use this tool.\n\n" + IRRIPDN_PREMIUM_CONTACT_TEXT
)
LOG_TAG = "PDN_Hydraulic_Client"


def verify_user_tool_permission_sync(user_id: str, api_key: str, action_type: str, device_id: str = "", timeout_s: float = 5.0, force_refresh: bool = False) -> dict:
    """
    Verifies User ID, Password/Key, Active Status, Multi-IP Guard, Rate Limit, and Granular Tool
    Permissions strictly via the Cloud Run server (`/api/v1/verify-permission` on `server.py`).
    Zero Google Sheet IDs or CSV URLs are stored in `main_plugin.py`, and every failed attempt
    is logged by `server.py` into `Run_History`.
    """
    uid = (user_id or "").strip()
    key = (api_key or "").strip()
    act = (action_type or "hydraulic_calc").strip().lower()

    if not uid or not key:
        return {
            "allowed": False,
            "message": "Please enter your User ID and Key / Password in the Login section.",
            "permissions": {}
        }

    cache_key = (uid.lower(), key)
    now = time.time()
    cached = _SHEET_PERM_CACHE.get(cache_key)
    if (not force_refresh) and cached and (now - cached["ts"]) < 15.0:
        if not cached.get("key_valid", True):
            return {
                "allowed": False,
                "message": cached.get("error_msg", "Invalid User ID or Key / Password."),
                "permissions": {}
            }
        status_c = cached.get("status", "Active")
        perms_c = cached.get("permissions", {})
        if status_c.strip().lower() != "active":
            return {
                "allowed": False,
                "message": f"Membership for User '{uid}' is '{status_c}'.\n\n{IRRIPDN_PREMIUM_CONTACT_TEXT}",
                "permissions": perms_c
            }
        if not perms_c.get(act, True):
            return {
                "allowed": False,
                "message": TOOL_DENIED_MESSAGE,
                "permissions": perms_c
            }
        return {
            "allowed": True,
            "message": "OK",
            "permissions": perms_c
        }

    # Query Cloud Run server.py (/api/v1/verify-permission)
    body_bytes = json.dumps({"action_type": act, "log_check": False}).encode("utf-8")
    for base_url in FALLBACK_CLOUD_RUN_URLS:
        url = f"{base_url.rstrip('/')}/api/v1/verify-permission"
        try:
            ssl_ctx = ssl.create_default_context()
            opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl_ctx))
            req = urllib.request.Request(
                url,
                data=body_bytes,
                headers={
                    "Content-Type": "application/json",
                    "Accept-Encoding": "gzip",
                    "x-user-id": uid,
                    "x-api-key": key,
                    "x-device-id": device_id or "",
                    "x-session-token": _get_session_token(uid),
                    "Connection": "close"
                },
                method="POST"
            )
            with _safe_open_https(opener, req, timeout=timeout_s) as resp:
                _rb = resp.read()
                if str(resp.headers.get("Content-Encoding", "")).lower() == "gzip":
                    _rb = gzip.decompress(_rb)
                resp_data = json.loads(_rb.decode("utf-8", errors="ignore"))
            try:
                opener.close()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            if isinstance(resp_data, dict) and resp_data.get("allowed", False):
                if resp_data.get("session_token"):
                    _set_session_token(uid, resp_data.get("session_token"))
                perms = resp_data.get("permissions", {})
                _SHEET_PERM_CACHE[cache_key] = {
                    "ts": now,
                    "key_valid": True,
                    "status": "Active",
                    "permissions": perms
                }
                if not perms.get(act, True):
                    return {
                        "allowed": False,
                        "message": TOOL_DENIED_MESSAGE,
                        "permissions": perms
                    }
                return {
                    "allowed": True,
                    "message": "OK",
                    "permissions": perms
                }
        except urllib.error.HTTPError as he:
            err_detail = "Invalid User ID or Key / Password."
            try:
                err_json = json.loads(he.read().decode("utf-8", errors="ignore"))
                if isinstance(err_json, dict) and err_json.get("detail"):
                    err_detail = str(err_json["detail"])
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            if he.code in (401, 403, 429):
                if he.code == 401:
                    _SHEET_PERM_CACHE[cache_key] = {
                        "ts": now,
                        "key_valid": False,
                        "error_msg": err_detail,
                        "status": "Invalid",
                        "permissions": {}
                    }
                return {
                    "allowed": False,
                    "message": err_detail,
                    "permissions": {}
                }
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    # If Cloud Run is waking up from cold start, defer strict verification to the main task call
    return {
        "allowed": True,
        "message": "Deferred to Cloud Run server authentication",
        "permissions": {}
    }


# ==============================================================================
# 2D GEOMETRY HELPERS (CLIENT UI ONLY — 3D HGL & WELDING RUN ON SERVER.PY)
# ==============================================================================
def _poly_len_2d(verts):
    tot = 0.0
    for i in range(len(verts) - 1):
        tot += math.hypot(verts[i + 1][0] - verts[i][0], verts[i + 1][1] - verts[i][1])
    return tot


def _exact_polyline_chainage_2d(geom, pt_xy):
    """
    Computes exact (dist, chainage_m) of pt_xy onto any LineString or MultiLineString geometry
    (including pipes with multiple horizontal bends). Immune to QGIS MultiLineString lineLocatePoint bugs.
    """
    if not geom or geom.isEmpty() or pt_xy is None:
        return float("inf"), 0.0
    g_use = QgsGeometry(geom)
    if g_use.isMultipart():
        with contextlib.suppress(Exception):
            merged = g_use.mergeLines()
            if merged and not merged.isEmpty():
                g_use = merged
    verts = [QgsPointXY(v.x(), v.y()) for v in g_use.vertices()]
    if len(verts) < 2:
        return float("inf"), 0.0
    px, py = float(pt_xy.x()), float(pt_xy.y())
    best_d = float("inf")
    best_ch = 0.0
    cum_len = 0.0
    for i in range(len(verts) - 1):
        x1, y1 = verts[i].x(), verts[i].y()
        x2, y2 = verts[i + 1].x(), verts[i + 1].y()
        seg_len = math.hypot(x2 - x1, y2 - y1)
        if seg_len <= 1e-9:
            continue
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        proj_x, proj_y = x1 + t * dx, y1 + t * dy
        d = math.hypot(px - proj_x, py - proj_y)
        if d < best_d:
            best_d = d
            best_ch = cum_len + t * seg_len
        cum_len += seg_len
    return best_d, max(0.0, min(cum_len, best_ch))


def _pt_seg_proj(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 <= 1e-16:
        return math.hypot(px - x1, py - y1), 0.0, x1, y1
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    proj_x, proj_y = x1 + t * dx, y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t, proj_x, proj_y


class PlainPasteTextEdit(QTextEdit):
    """Strips HTML formatting when pasting from Excel/Google Sheets."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptRichText(False)

    def insertFromMimeData(self, source):
        if source.hasText():
            self.insertPlainText(source.text())
        else:
            super().insertFromMimeData(source)


# ==============================================================================
# Regarding Copyright and Strict Warning - The cloud computation API, backend
# algorithms, and user credentials are proprietary services. Sharing API
# credentials, automated abuse, or unauthorized access to the cloud backend is
# prohibited and may result in account suspension and legal action.
# (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
# ==============================================================================
class HydraulicCloudTask(QgsTask):
    """
    Asynchronous QgsTask worker that executes all Alignment Validation and Hydraulic Network
    Calculations strictly on the Cloud Run server (server.py), keeping all proprietary
    hydraulic and alignment algorithms hidden on the server while keeping QGIS 100% crash-proof.
    """
    def __init__(self, description, endpoint_path, user_id, api_key, payload_dict, callback_success, callback_error, device_id="", action_type="hydraulic_calc"):
        super().__init__(description, _TASK_CAN_CANCEL)
        self.endpoint_path = endpoint_path
        self.user_id = user_id
        self.api_key = api_key
        _stable_id, self.device_info = _compute_stable_device_identity()
        self.device_id = str(device_id or "").strip() or _stable_id
        self.action_type = action_type
        self.payload_dict = payload_dict
        self.body_bytes = json.dumps(payload_dict).encode("utf-8")
        self.callback_success = callback_success
        self.callback_error = callback_error
        self.response_data = None
        self.error_msg = ""
        self._active_resp = None
        self._aborted = False

    def abort_network(self):
        """Immediately aborts any active HTTP request so Stop Process / QGIS close never hangs."""
        self._aborted = True
        with contextlib.suppress(Exception):
            self.cancel()
        if self._active_resp is not None:
            with contextlib.suppress(Exception):
                self._active_resp.close()
            self._active_resp = None

    def _build_isolated_opener(self, use_direct=False):
        handlers = []
        if use_direct:
            handlers.append(urllib.request.ProxyHandler({}))
        try:
            ssl_ctx = ssl.create_default_context()
            handlers.append(urllib.request.HTTPSHandler(context=ssl_ctx))
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return urllib.request.build_opener(*handlers)

    def _wake_up_server(self, base_url):
        if self.isCanceled():
            return
        try:
            direct_opener = self._build_isolated_opener(use_direct=True)
            ping_req = urllib.request.Request(f"{base_url.rstrip('/')}/health", headers={"Connection": "close"}, method="GET")
            with _safe_open_https(direct_opener, ping_req, timeout=5) as resp_ping:
                resp_ping.read()
            try:
                direct_opener.close()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _send_post(self, full_url, body_bytes):
        is_local = ("127.0.0.1" in full_url) or ("localhost" in full_url)
        base_url = full_url.split("/api/v1/")[0] if "/api/v1/" in full_url else full_url
        req_timeout = 15 if self.action_type == "map_click_dia" else 25
        last_exc = None
        for attempt in range(2):
            if self.isCanceled():
                raise TimeoutError("Task cancelled")
            use_direct = is_local or (attempt > 0)
            opener = self._build_isolated_opener(use_direct=use_direct)
            req = urllib.request.Request(
                full_url,
                data=body_bytes,
                headers={
                    "Content-Type": "application/json",
                    "Accept-Encoding": "gzip",
                    "Connection": "close",
                    "x-user-id": self.user_id,
                    "x-api-key": self.api_key,
                    "x-device-id": self.device_id,
                    "x-session-token": _get_session_token(self.user_id)
                },
                method="POST"
            )
            try:
                with _safe_open_https(opener, req, timeout=req_timeout) as resp:
                    self._active_resp = resp
                    try:
                        raw_bytes = resp.read()
                        if str(resp.headers.get("Content-Encoding", "")).lower() == "gzip":
                            raw_bytes = gzip.decompress(raw_bytes)
                        raw_resp = raw_bytes.decode("utf-8")
                    finally:
                        self._active_resp = None
                try:
                    opener.close()
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                parsed_resp = json.loads(raw_resp)
                if isinstance(parsed_resp, dict) and parsed_resp.get("session_token"):
                    _set_session_token(self.user_id, parsed_resp.get("session_token"))
                return parsed_resp
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503, 504) and attempt < 1 and not self.isCanceled():
                    if e.code in (502, 503, 504):
                        self._wake_up_server(base_url)
                    time.sleep(1.2)
                    last_exc = e
                    continue
                raise
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < 1 and not self.isCanceled():
                    self._wake_up_server(base_url)
                    time.sleep(1.0)
                    last_exc = e
                    continue
                raise
        if last_exc:
            raise last_exc

    def run(self):
        try:
            return self._run_impl()
        except Exception as ex:
            self.error_msg = f"Unexpected worker error: {ex}"
            return False

    def _run_impl(self):
        self.setProgress(10)
        # 1. Instant local cache short-circuit if already denied; otherwise verify & execute in ONE Cloud Run round-trip
        _ck_fast = (self.user_id.strip().lower(), self.api_key.strip())
        _cached_fast = _SHEET_PERM_CACHE.get(_ck_fast)
        if _cached_fast and (time.time() - _cached_fast.get("ts", 0)) < 15.0:
            if not _cached_fast.get("permissions", {}).get(self.action_type, True):
                self.error_msg = TOOL_DENIED_MESSAGE
                return False

        self.setProgress(30)
        last_404_or_net_err = None

        # 2. Execute 100% of Alignment Validation and Hydraulic Calculation on Cloud Run (server.py)
        for base_url in FALLBACK_CLOUD_RUN_URLS:
            if self.isCanceled():
                return False
            full_url = f"{base_url.rstrip('/')}{self.endpoint_path}"
            try:
                self.setProgress(50)
                resp_json = self._send_post(full_url, self.body_bytes)
                srv_perms = resp_json.get("permissions") if isinstance(resp_json, dict) else None
                if isinstance(srv_perms, dict):
                    _SHEET_PERM_CACHE[(self.user_id.strip().lower(), self.api_key.strip())] = {
                        "ts": time.time(),
                        "key_valid": True,
                        "status": "Active",
                        "permissions": srv_perms
                    }
                    if not srv_perms.get(self.action_type, True):
                        self.error_msg = TOOL_DENIED_MESSAGE
                        return False

                # If calling /api/v1/validate-alignment against an older Cloud Run container that omitted healed_pipes,
                # obtain healed_pipes directly from Cloud Run's /api/v1/calculate-network endpoint so 100% of logic stays on Cloud Run
                if self.endpoint_path == "/api/v1/validate-alignment" and isinstance(resp_json, dict) and "healed_pipes" not in resp_json:
                    mode_str = str(self.payload_dict.get("mode", "pro_split")).strip().lower()
                    calc_payload = {
                        "action_type": self.action_type,
                        "auto_split_junctions": (mode_str == "pro_split"),
                        "strict_alignment_gatekeeper": False,
                        "snap_tol": float(self.payload_dict.get("snap_tol", 0.60)),
                        "dangle_tol": float(self.payload_dict.get("dangle_tol", 2.50)),
                        "pipes": self.payload_dict.get("pipes", []),
                        "sources": self.payload_dict.get("sources", []),
                        "chaks": []
                    }
                    calc_url = f"{base_url.rstrip('/')}/api/v1/calculate-network"
                    calc_resp = self._send_post(calc_url, json.dumps(calc_payload).encode("utf-8"))
                    if isinstance(calc_resp, dict):
                        all_issues = resp_json.get("issues") or calc_resp.get("alignment_issues") or []
                        rev_fids = {
                            iss.get("fid") for iss in all_issues
                            if iss.get("fid") is not None and ("REVERSED" in str(iss.get("issue_type", "")).upper() or "REVERSED" in str(iss.get("text", "")).upper())
                        }
                        healed_list = []
                        for cp in calc_resp.get("pipes", []):
                            healed_list.append({
                                "fid": cp.get("fid"),
                                "sub_idx": cp.get("sub_idx", 0),
                                "is_split_child": bool(cp.get("is_split_child", False)),
                                "label": cp.get("label"),
                                "orig_label": cp.get("label"),
                                "verts": cp.get("verts_2d", []),
                                "length": cp.get("length", 0.0),
                                "elev_start": cp.get("elev_start", 250.0),
                                "elev_end": cp.get("elev_end", 250.0),
                                "existing_dia": cp.get("dia"),
                                "reversed_fixed": (cp.get("fid") in rev_fids)
                            })
                        resp_json["healed_pipes"] = healed_list
                        if not resp_json.get("issues"):
                            resp_json["issues"] = all_issues
                        stats_c = calc_resp.get("summary_stats") or {}
                        if "split_count" not in resp_json:
                            resp_json["split_count"] = stats_c.get("split_count", 0)
                        if "flipped_count" not in resp_json:
                            resp_json["flipped_count"] = stats_c.get("flipped_count", 0)

                self.response_data = resp_json
                self.setProgress(100)
                return True
            except urllib.error.HTTPError as e:
                try:
                    err_body = e.read().decode("utf-8", errors="ignore")
                finally:
                    try:
                        e.close()
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                try:
                    err_json = json.loads(err_body)
                    clean_detail = err_json.get("detail", err_body)
                except Exception:
                    clean_detail = err_body if (err_body and "<html" not in err_body.lower()) else e.reason

                if e.code in (400, 401, 403, 429):
                    if e.code == 403 and ("not activated" in str(clean_detail).lower() or "not allowed" in str(clean_detail).lower()):
                        self.error_msg = TOOL_DENIED_MESSAGE
                    else:
                        self.error_msg = f"Cloud Server Error ({e.code}): {clean_detail}"
                    return False

                if e.code in (500, 502, 503, 504):
                    if e.code == 503 and ("401" in str(clean_detail) or "403" in str(clean_detail)):
                        self.error_msg = (
                            "Cloud authentication service is temporarily unavailable (HTTP 503). "
                            "Please try again in a few moments.\n\n"
                            + IRRIPDN_PREMIUM_CONTACT_TEXT
                        )
                        return False
                    last_404_or_net_err = f"Cloud Server Error ({e.code}): {clean_detail}"
                    continue

                last_404_or_net_err = f"Cloud service error (HTTP {e.code}). Please try again."
            except (urllib.error.URLError, TimeoutError, OSError) as _net_ex:
                last_404_or_net_err = _classify_network_exception(_net_ex)
            except Exception as e:
                last_404_or_net_err = _sanitize_user_message(f"Unexpected network error: {str(e)}") or _NO_INTERNET_MSG

        self.error_msg = _sanitize_user_message(last_404_or_net_err or _NO_INTERNET_MSG)
        return False

    def finished(self, result):
        pass
        if result and self.response_data:
            self.callback_success(self.response_data)
        else:
            self.callback_error(self.error_msg or "Cloud calculation task was cancelled or failed.")


class _CloudJsonPostTask(QgsTask):
    """Generic non-blocking QgsTask for lightweight JSON POST requests (OTP & Registration)."""
    def __init__(self, description, endpoint_path, payload_dict, on_done):
        super().__init__(description, _TASK_CAN_CANCEL)
        self.endpoint_path = endpoint_path
        self.payload_dict = payload_dict
        self.on_done = on_done
        self.ok = False
        self.data = {}
        self.err_msg = ""

    def run(self):
        try:
            url = f"{CLOUD_RUN_BASE_URL.rstrip('/')}{self.endpoint_path}"
            body = json.dumps(self.payload_dict).encode("utf-8")
            opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context()))
            req = urllib.request.Request(
                url, data=body, headers={"Content-Type": "application/json", "Accept-Encoding": "gzip", "Connection": "close"}, method="POST"
            )
            with _safe_open_https(opener, req, timeout=18.0) as resp:
                _rb = resp.read()
                if str(resp.headers.get("Content-Encoding", "")).lower() == "gzip":
                    _rb = gzip.decompress(_rb)
                self.data = json.loads(_rb.decode("utf-8", errors="ignore"))
            self.ok = True
            return True
        except urllib.error.HTTPError as e:
            raw_e = ""
            with contextlib.suppress(Exception):
                raw_e = e.read().decode("utf-8", errors="ignore")
            try:
                self.err_msg = json.loads(raw_e).get("detail", raw_e) or str(e)
            except Exception:
                self.err_msg = _sanitize_user_message(raw_e or f"Server error (HTTP {e.code}).")
            return False
        except (urllib.error.URLError, TimeoutError, OSError) as _net_ex:
            self.err_msg = _classify_network_exception(_net_ex)
            return False
        except Exception as ex:
            self.err_msg = _sanitize_user_message(str(ex)) or _NO_INTERNET_MSG
            return False

    def finished(self, result):
        if callable(self.on_done):
            self.on_done(self.ok, self.data, self.err_msg)


class _PermissionWarmupTask(QgsTask):
    """Lightweight background QgsTask to warm _SHEET_PERM_CACHE without ever blocking the main Qt GUI thread."""
    def __init__(self, user_id, api_key, action_type, device_id="", on_denied=None):
        super().__init__("Verify PDN Tool Permission", _TASK_CAN_CANCEL)
        self.user_id = user_id
        self.api_key = api_key
        self.action_type = action_type
        self.device_id = device_id
        self.on_denied = on_denied
        self.res = None

    def run(self):
        try:
            self.res = verify_user_tool_permission_sync(
                user_id=self.user_id,
                api_key=self.api_key,
                action_type=self.action_type,
                device_id=self.device_id,
                timeout_s=4.0,
                force_refresh=False
            )
            return True
        except Exception:
            return False

    def finished(self, result):
        pass
        if isinstance(self.res, dict) and not self.res.get("allowed", True) and self.on_denied is not None:
            try:
                self.on_denied(self.res.get("message", TOOL_DENIED_MESSAGE))
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)


def _get_session_canvas_items(canvas):
    """
    Returns persistent singleton QgsVertexMarker and QgsRubberBand instances attached to `canvas`.
    NEVER removes or destroys QGraphicsItem instances from QGraphicsScene during a QGIS session,
    completely eliminating C++ Access Violations in QGraphicsScene::drawItems / paintEvent / sendPostedEvents!
    """
    store = getattr(_get_iface(), "_pdn_persistent_canvas_items", None)
    if not isinstance(store, dict) or store.get("canvas") is not canvas:
        hover_m = QgsVertexMarker(canvas)
        hover_m.hide()
        snap_m = QgsVertexMarker(canvas)
        snap_m.setIconType(_VM_BOX)
        snap_m.setColor(QColor(213, 0, 249))
        snap_m.setFillColor(QColor(213, 0, 249, 45))
        snap_m.setIconSize(11)
        snap_m.setPenWidth(2)
        snap_m.hide()
        rub_b = QgsRubberBand(canvas, _WKB_LINE_GEOM)
        rub_b.setColor(QColor(255, 87, 34, 230))
        rub_b.setWidth(3)
        if hasattr(rub_b, "setLineStyle"):
            rub_b.setLineStyle(_QT_DASH_LINE)
        rub_b.hide()
        hl_line = QgsRubberBand(canvas, _WKB_LINE_GEOM)
        hl_line.setColor(QColor(255, 0, 0, 235))
        hl_line.setWidth(5)
        hl_line.hide()
        hl_poly = QgsRubberBand(canvas, _WKB_POLY_GEOM)
        hl_poly.setColor(QColor(255, 0, 0, 235))
        hl_poly.setFillColor(QColor(255, 255, 0, 140))
        hl_poly.setWidth(4)
        hl_poly.hide()
        store = {
            "canvas": canvas,
            "hover_marker": hover_m,
            "snap_marker": snap_m,
            "rubber_band": rub_b,
            "highlight_line": hl_line,
            "highlight_poly": hl_poly,
        }
        try:
            setattr(_get_iface(), "_pdn_persistent_canvas_items", store)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
    return store


class PipeClickDiameterMapTool(QgsMapTool):
    """
    Zero-Hang Map Click Diameter Tool:
      - Checks calculation/busy locks before processing clicks.
      - Uses safe CRS transforms and bounded feature scanning.
      - Defers QMenu popup and recalculation via QTimer.singleShot(0, ...) outside canvasReleaseEvent
        so the QGIS Map Canvas mouse grab is released immediately and never deadlocks/hangs QGIS.
    """
    def __init__(self, canvas, dialog):
        super().__init__(canvas)
        self.canvas = canvas
        self.dlg = dialog
        self._busy_popup = False
        self.setCursor(_QT_CROSS_CURSOR)

    def activate(self):
        super().activate()
        self.setCursor(_QT_CROSS_CURSOR)

    def deactivate(self):
        self._busy_popup = False
        try:
            if (
                self.dlg is not None and
                hasattr(self.dlg, "btn_map_tool") and
                self.dlg.btn_map_tool is not None and
                self.dlg.btn_map_tool.isChecked()
            ):
                self.dlg.btn_map_tool.blockSignals(True)
                self.dlg.btn_map_tool.setChecked(False)
                self.dlg.btn_map_tool.blockSignals(False)
                self.dlg.btn_map_tool.setText("Map Click Diameter Tool: OFF")
                self.dlg.btn_map_tool.setStyleSheet(
                    "background-color: #ffffff; color: #1b5e20; font-weight: bold; padding: 6px 6px; "
                    "font-size: 11px; border: 1px solid #2e7d32; border-radius: 4px;"
                )
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().deactivate()

    def canvasReleaseEvent(self, event):
        if self._busy_popup or getattr(self.dlg, "_is_updating_layers", False):
            return

        # Verify Google Sheet permission for Map Click Diameter Tool
        if not self.dlg.check_tool_permission_with_alert("map_click_dia"):
            if self.dlg.btn_map_tool.isChecked():
                self.dlg.btn_map_tool.setChecked(False)
            return

        layer = self.dlg.get_active_pipe_layer()
        if not layer or not layer.isValid():
            self.dlg.log_error("No valid Pipe Alignment layer is active. Please select a valid Pipe layer first.")
            return

        try:
            click_pt = self.toMapCoordinates(event.pos())
            global_cursor_pos = QCursor.pos()
            mupp = self.canvas.mapUnitsPerPixel()
            search_tol = max(float(mupp) * 10.0, 0.5) if (mupp and mupp > 0) else 5.0
            rect_map = QgsRectangle(
                click_pt.x() - search_tol, click_pt.y() - search_tol,
                click_pt.x() + search_tol, click_pt.y() + search_tol
            )
            rect_lyr = self.toLayerCoordinates(layer, rect_map)
            pt_lyr = self.toLayerCoordinates(layer, click_pt)
            pt_geom = QgsGeometry.fromPointXY(pt_lyr)
        except Exception as ex:
            self.dlg.log_error(f"Coordinate transform warning on clicked point: {ex}", show_popup=False)
            return

        best_feat = None
        best_dist = float("inf")
        scanned = 0
        try:
            req = QgsFeatureRequest().setFilterRect(rect_lyr).setSubsetOfAttributes([])
            for f in layer.getFeatures(req):
                scanned += 1
                if scanned > 2000:
                    break
                if not f.hasGeometry() or f.geometry().isEmpty():
                    continue
                d = f.geometry().distance(pt_geom)
                if d < best_dist:
                    best_dist = d
                    best_feat = f
        except Exception as ex:
            self.dlg.log_error(f"Could not read features from Pipe layer: {ex}", show_popup=False)
            return

        if best_feat is None:
            _get_iface().messageBar().pushMessage(
                LOG_TAG,
                "No pipe found at clicked location. Click directly on a pipe line.",
                level=_MSG_INFO,
                duration=2
            )
            return

        # Defer popup menu out of canvasReleaseEvent to prevent Qt mouse-grab / modal dialog deadlock
        self._busy_popup = True
        feat_id = best_feat.id()
        QTimer.singleShot(0, lambda: self._open_diameter_menu_deferred(layer, feat_id, global_cursor_pos))

    def _open_diameter_menu_deferred(self, layer, feat_id, global_cursor_pos):
        try:
            if not layer or not layer.isValid():
                return
            best_feat = layer.getFeature(feat_id)
            if not best_feat or not best_feat.isValid():
                return

            f_names = layer.fields().names()
            lbl_field = self.dlg.cmb_pipe_id.currentField()
            f_lbl_fallback = self.dlg.resolve_actual_field_name(layer, "Label")
            if f_lbl_fallback in f_names and best_feat[f_lbl_fallback] != NULL and str(best_feat[f_lbl_fallback]).strip():
                p_label = str(best_feat[f_lbl_fallback]).strip()
            elif lbl_field and lbl_field in f_names and best_feat[lbl_field] != NULL and str(best_feat[lbl_field]).strip():
                p_label = str(best_feat[lbl_field]).strip()
            else:
                p_label = f"P_{best_feat.id()}"

            f_dia_actual = self.dlg.resolve_actual_field_name(layer, "Diameter (mm)")
            f_flw_actual = self.dlg.resolve_actual_field_name(layer, "Flow (L/s)")
            curr_dia = best_feat[f_dia_actual] if f_dia_actual in f_names else None
            curr_flow = best_feat[f_flw_actual] if f_flw_actual in f_names else 0.0
            boq_list = self.dlg._get_cached_boq_catalog()
            if not boq_list:
                self.dlg.log_error("Pipe Diameter Catalog (BOQ) is empty. Please check Excel Paste -> Pipe Catalog.")
                return

            menu = QMenu(_get_iface().mainWindow())
            hdr = menu.addAction(f"🔧 Pipe: {p_label}  |  Q: {curr_flow} L/s  |  Current ID: {curr_dia} mm")
            hdr.setEnabled(False)
            menu.addSeparator()

            action_map = {}
            for b in boq_list:
                q_m3s = (float(curr_flow) / 1000.0) if (curr_flow and curr_flow != NULL) else 0.0
                area_m2 = math.pi * math.pow((b["id"] / 1000.0) / 2.0, 2)
                v_est = (q_m3s / area_m2) if area_m2 > 0 else 0.0
                prefix = "✅ " if (curr_dia is not None and curr_dia != NULL and abs(float(curr_dia) - b["id"]) < 0.15) else "    "
                act = menu.addAction(f"{prefix}{b['name']}   (ID: {b['id']:g} mm  |  V ≈ {v_est:.2f} m/s)")
                action_map[act] = b

            chosen_act = menu.exec(global_cursor_pos)
            if chosen_act in action_map:
                chosen_spec = action_map[chosen_act]
                QTimer.singleShot(0, lambda: self.dlg.update_single_pipe_diameter_and_recalc(layer, feat_id, p_label, chosen_spec))
        except Exception as ex:
            self.dlg.log_error(f"Map Click Diameter Tool error: {ex}")
        finally:
            self._busy_popup = False


class NodeAndBendShifterMapTool(QgsMapTool):
    """
    QGIS Vertex Tool-like Interactive Node & Bend Shifter with Snapping Enabled:
      - Hover over any Terminal Node (Outlet or Junction) -> highlights vertex with red circle marker.
        Clicking & moving shifts the node for ALL connected pipes, updates connected pipe lengths,
        re-samples ground elevation from the DEM raster at the new location, and triggers automatic
        hydraulic recalculation, '=' label refresh, and Interactive Issue Finder update.
      - Hover over any existing intermediate pipe bend -> highlights bend vertex with blue circle marker.
        Clicking & moving shifts that bend vertex, updates only that pipe's length (elevations unchanged),
        and triggers automatic hydraulic recalculation, labels, and issue display.
      - Hover over any pipe segment midpoint / edge ('+' marker) -> clicking & moving inserts a new
        intermediate bend vertex into the pipe (just like the native QGIS Vertex Tool), updates that
        pipe's length, and triggers automatic hydraulic recalculation, labels, and issue display.
      - Supports both QGIS Vertex Tool Click-Move-Click and Click-Drag-Release workflows, with live
        QgsRubberBand preview and active QGIS Snapping (Esc or Right-Click cancels current grab).
    """
    def __init__(self, canvas, dialog):
        super().__init__(canvas)
        self.canvas = canvas
        self.dlg = dialog
        self.setCursor(_QT_CROSS_CURSOR)
        items = _get_session_canvas_items(canvas)
        self._hover_marker = items["hover_marker"]
        self._snap_marker = items["snap_marker"]
        self._rubber_band = items["rubber_band"]
        self._hover_kind = None
        self._grab_state = None
        self._hover_candidate = None
        self._press_screen_pos = None
        self._last_hover_ts = 0.0
        self._last_hover_pt = None
        self._prev_snap_enabled = None

    def _bind_canvas_items(self):
        items = _get_session_canvas_items(self.canvas)
        self._hover_marker = items["hover_marker"]
        self._snap_marker = items["snap_marker"]
        self._rubber_band = items["rubber_band"]

    def activate(self):
        super().activate()
        self.setCursor(_QT_CROSS_CURSOR)
        self._bind_canvas_items()
        self._ensure_snapping_enabled()

    def deactivate(self):
        self._hide_all_graphics_for_calc()
        self._grab_state = None
        self._hover_candidate = None
        self._press_screen_pos = None
        try:
            if self._prev_snap_enabled is not None and QgsSnappingConfig is not None:
                proj = QgsProject.instance()
                if hasattr(proj, "snappingConfig"):
                    cfg = proj.snappingConfig()
                    if cfg.enabled() != bool(self._prev_snap_enabled):
                        cfg.setEnabled(bool(self._prev_snap_enabled))
                        proj.setSnappingConfig(cfg)
                self._prev_snap_enabled = None
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        try:
            if (
                self.dlg is not None and
                hasattr(self.dlg, "btn_node_shifter") and
                self.dlg.btn_node_shifter is not None and
                self.dlg.btn_node_shifter.isChecked()
            ):
                self.dlg.btn_node_shifter.blockSignals(True)
                self.dlg.btn_node_shifter.setChecked(False)
                self.dlg.btn_node_shifter.blockSignals(False)
                self.dlg.btn_node_shifter.setText("Node Shifter: OFF")
                self.dlg.btn_node_shifter.setStyleSheet(
                    "background-color: #ffffff; color: #0d47a1; font-weight: bold; padding: 6px 6px; "
                    "font-size: 11px; border: 1px solid #1565c0; border-radius: 4px;"
                )
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().deactivate()

    def _ensure_snapping_enabled(self):
        """Ensures QGIS project snapping is enabled on Vertex & Segment so the shifter snaps like QGIS Vertex Tool."""
        try:
            proj = QgsProject.instance()
            if QgsSnappingConfig is not None and hasattr(proj, "snappingConfig"):
                cfg = proj.snappingConfig()
                self._prev_snap_enabled = cfg.enabled()
                if not cfg.enabled():
                    cfg.setEnabled(True)
                    if hasattr(QgsSnappingConfig, "AllLayers"):
                        cfg.setMode(_enum(QgsSnappingConfig, "SnappingMode", "AllLayers"))
                    if hasattr(QgsSnappingConfig, "VertexAndSegment"):
                        cfg.setType(_enum(QgsSnappingConfig, "SnappingType", "VertexAndSegment"))
                    elif hasattr(QgsSnappingConfig, "Vertex"):
                        cfg.setType(_enum(QgsSnappingConfig, "SnappingType", "Vertex"))
                    cfg.setTolerance(12.0)
                    if QgsTolerance is not None and hasattr(QgsTolerance, "Pixels"):
                        cfg.setUnits(_enum(QgsTolerance, "UnitType", "Pixels"))
                    proj.setSnappingConfig(cfg)
                    if hasattr(self.canvas, "snappingUtils") and self.canvas.snappingUtils():
                        self.canvas.snappingUtils().setConfig(cfg)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _clear_all_graphics(self):
        """Hides persistent markers/rubberband without removing them from QGraphicsScene."""
        self._hide_all_graphics_for_calc()

    def _hide_all_graphics_for_calc(self):
        """Safely hides all canvas markers/rubberbands before modifying layers or refreshing the canvas."""
        try:
            self._bind_canvas_items()
            if self._hover_marker is not None:
                self._hover_marker.hide()
            if self._snap_marker is not None:
                self._snap_marker.hide()
            if self._rubber_band is not None:
                self._rubber_band.reset(_WKB_LINE_GEOM)
                self._rubber_band.hide()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _update_hover_marker(self, map_pt: QgsPointXY, kind: str):
        self._bind_canvas_items()
        if self._hover_kind != kind:
            self._hover_kind = kind
            if kind == "node":
                self._hover_marker.setIconType(_VM_CIRCLE)
                self._hover_marker.setColor(QColor(211, 47, 47))
                self._hover_marker.setFillColor(QColor(255, 235, 59, 190))
                self._hover_marker.setIconSize(12)
                self._hover_marker.setPenWidth(3)
            elif kind == "bend":
                self._hover_marker.setIconType(_VM_CIRCLE)
                self._hover_marker.setColor(QColor(21, 101, 192))
                self._hover_marker.setFillColor(QColor(187, 222, 251, 190))
                self._hover_marker.setIconSize(10)
                self._hover_marker.setPenWidth(2)
            else:
                self._hover_marker.setIconType(_VM_CROSS)
                self._hover_marker.setColor(QColor(21, 101, 192))
                self._hover_marker.setIconSize(11)
                self._hover_marker.setPenWidth(2)
        self._hover_marker.setCenter(map_pt)
        if not self._hover_marker.isVisible():
            self._hover_marker.show()

    def _hide_hover_marker(self):
        if self._hover_marker is not None:
            try:
                self._hover_marker.hide()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _update_snap_marker(self, map_pt: QgsPointXY, is_snapped: bool):
        self._bind_canvas_items()
        if not is_snapped:
            if self._snap_marker is not None:
                try:
                    self._snap_marker.hide()
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            return
        self._snap_marker.setCenter(map_pt)
        if not self._snap_marker.isVisible():
            self._snap_marker.show()

    def _get_snapped_map_point(self, screen_pos):
        """
        Returns (QgsPointXY in canvas map CRS, bool is_snapped) using QGIS snapping utils.
        When a vertex is actively grabbed, ignores self-snapping to the vertex's own stationary
        original position so the user can smoothly shift vertices by small or large distances.
        """
        raw_pt = self.toMapCoordinates(screen_pos)
        try:
            su = self.canvas.snappingUtils() if hasattr(self.canvas, "snappingUtils") else None
            if su is not None:
                match = su.snapToMap(screen_pos)
                if match is not None and match.isValid():
                    pt = match.point()
                    if self._grab_state is not None and self._grab_state.get("marker_map_pt") is not None:
                        orig_m = self._grab_state["marker_map_pt"]
                        mupp = self.canvas.mapUnitsPerPixel() or 1.0
                        if math.hypot(pt.x() - orig_m.x(), pt.y() - orig_m.y()) <= max(mupp * 1.5, 1e-4):
                            return QgsPointXY(raw_pt.x(), raw_pt.y()), False
                    return QgsPointXY(pt.x(), pt.y()), True
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return QgsPointXY(raw_pt.x(), raw_pt.y()), False

    def _find_vertex_or_segment_candidate(self, screen_pos):
        """
        Scans the active pipe layer around `screen_pos` and prioritizes:
          1. Terminal Node (Start/Stop vertex of 1 or more connected pipes) -> kind='node'
          2. Existing Intermediate Bend Vertex -> kind='bend'
          3. Segment Midpoint / Edge ('+' virtual vertex to add a new bend) -> kind='add_bend'
        Returns candidate dict or None.
        """
        layer = self.dlg.get_active_pipe_layer()
        if not layer or not layer.isValid():
            return None

        try:
            map_pt = self.toMapCoordinates(screen_pos)
            mupp = self.canvas.mapUnitsPerPixel()
            px_tol_map = max(float(mupp) * 12.0, 0.4) if (mupp and mupp > 0) else 4.0
            rect_map = QgsRectangle(
                map_pt.x() - px_tol_map * 1.5, map_pt.y() - px_tol_map * 1.5,
                map_pt.x() + px_tol_map * 1.5, map_pt.y() + px_tol_map * 1.5
            )
            rect_lyr = self.toLayerCoordinates(layer, rect_map)
            pt_lyr = self.toLayerCoordinates(layer, map_pt)
            p1_lyr = self.toLayerCoordinates(layer, QgsPointXY(map_pt.x() + px_tol_map, map_pt.y()))
            tol_lyr = max(math.hypot(p1_lyr.x() - pt_lyr.x(), p1_lyr.y() - pt_lyr.y()), 0.25)
        except Exception:
            return None

        node_weld_tol = max(float(self.dlg.spn_node_snap.value()), 0.60) if hasattr(self.dlg, "spn_node_snap") else 0.60
        f_lbl = self.dlg.resolve_actual_field_name(layer, "Label")
        lbl_idx = layer.fields().indexFromName(f_lbl)

        nearby_pipes = []
        try:
            req = QgsFeatureRequest().setFilterRect(rect_lyr)
            req.setSubsetOfAttributes([lbl_idx] if lbl_idx >= 0 else [])
            for idx_scan, feat in enumerate(layer.getFeatures(req)):
                if idx_scan > 500:
                    break
                if not feat.hasGeometry() or feat.geometry().isEmpty():
                    continue
                geom = QgsGeometry(feat.geometry())
                if geom.isMultipart():
                    try:
                        merged = geom.mergeLines()
                        if merged and not merged.isEmpty():
                            geom = merged
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts = [QgsPointXY(v.x(), v.y()) for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                if len(verts) < 2:
                    continue
                lbl = self.dlg.safe_str(feat.attribute(lbl_idx), f"P_{feat.id()}") if lbl_idx >= 0 else f"P_{feat.id()}"
                nearby_pipes.append({
                    "fid": int(feat.id()),
                    "label": lbl,
                    "verts": verts
                })
        except Exception:
            return None

        if not nearby_pipes:
            return None

        # 1. Check Terminal Nodes (Start vertex 0 or Stop vertex len-1)
        best_node = None
        best_node_dist = tol_lyr
        for p in nearby_pipes:
            verts = p["verts"]
            for end_idx in (0, len(verts) - 1):
                vpt = verts[end_idx]
                d = math.hypot(pt_lyr.x() - vpt.x(), pt_lyr.y() - vpt.y())
                if d <= best_node_dist:
                    best_node_dist = d
                    best_node = (vpt, p)

        if best_node is not None:
            node_pt_lyr = best_node[0]
            # Convert node_weld_tol (meters) safely into layer CRS units (handles both projected meters & geographic degrees)
            if layer.crs().isValid() and layer.crs().mapUnits() != _DIST_METERS:
                weld_r = max(node_weld_tol / 111320.0, tol_lyr * 0.45)
            else:
                weld_r = max(node_weld_tol, 0.5)

            # Query layer around node_pt_lyr so all pipes meeting at this junction are found even if outside initial cursor box
            node_pipes = list(nearby_pipes)
            seen_fids = {p["fid"] for p in node_pipes}
            try:
                node_box = QgsRectangle(
                    node_pt_lyr.x() - weld_r * 2.0, node_pt_lyr.y() - weld_r * 2.0,
                    node_pt_lyr.x() + weld_r * 2.0, node_pt_lyr.y() + weld_r * 2.0
                )
                n_req = QgsFeatureRequest().setFilterRect(node_box).setSubsetOfAttributes([lbl_idx] if lbl_idx >= 0 else [])
                for feat in layer.getFeatures(n_req):
                    fid_i = int(feat.id())
                    if fid_i in seen_fids or not feat.hasGeometry() or feat.geometry().isEmpty():
                        continue
                    geom = QgsGeometry(feat.geometry())
                    if geom.isMultipart():
                        try:
                            merged = geom.mergeLines()
                            if merged and not merged.isEmpty():
                                geom = merged
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    verts = [QgsPointXY(v.x(), v.y()) for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                    if len(verts) >= 2:
                        lbl = self.dlg.safe_str(feat.attribute(lbl_idx), f"P_{fid_i}") if lbl_idx >= 0 else f"P_{fid_i}"
                        node_pipes.append({"fid": fid_i, "label": lbl, "verts": verts})
                        seen_fids.add(fid_i)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

            connected = []
            for p in node_pipes:
                verts = p["verts"]
                d_start = math.hypot(verts[0].x() - node_pt_lyr.x(), verts[0].y() - node_pt_lyr.y())
                d_end = math.hypot(verts[-1].x() - node_pt_lyr.x(), verts[-1].y() - node_pt_lyr.y())
                if d_start <= weld_r and d_start <= d_end:
                    connected.append({
                        "fid": p["fid"],
                        "label": p["label"],
                        "is_start": True,
                        "v_idx": 0,
                        "anchor_lyr": verts[1] if len(verts) >= 2 else verts[0],
                        "verts": verts
                    })
                elif d_end <= weld_r:
                    connected.append({
                        "fid": p["fid"],
                        "label": p["label"],
                        "is_start": False,
                        "v_idx": len(verts) - 1,
                        "anchor_lyr": verts[-2] if len(verts) >= 2 else verts[-1],
                        "verts": verts
                    })
            map_center = self.toMapCoordinates(layer, node_pt_lyr)
            return {
                "kind": "node",
                "layer": layer,
                "orig_pt_lyr": QgsPointXY(node_pt_lyr.x(), node_pt_lyr.y()),
                "marker_map_pt": QgsPointXY(map_center.x(), map_center.y()),
                "connected_pipes": connected
            }

        # 2. Check Existing Intermediate Bend Vertices (1 .. len-2)
        best_bend = None
        best_bend_dist = tol_lyr
        for p in nearby_pipes:
            verts = p["verts"]
            for v_idx in range(1, len(verts) - 1):
                vpt = verts[v_idx]
                d = math.hypot(pt_lyr.x() - vpt.x(), pt_lyr.y() - vpt.y())
                if d <= best_bend_dist:
                    best_bend_dist = d
                    best_bend = (p, v_idx, vpt)

        if best_bend is not None:
            p, v_idx, vpt = best_bend
            map_center = self.toMapCoordinates(layer, vpt)
            return {
                "kind": "bend",
                "layer": layer,
                "fid": p["fid"],
                "label": p["label"],
                "v_idx": v_idx,
                "verts": p["verts"],
                "orig_pt_lyr": QgsPointXY(vpt.x(), vpt.y()),
                "marker_map_pt": QgsPointXY(map_center.x(), map_center.y()),
                "prev_pt_lyr": p["verts"][v_idx - 1],
                "next_pt_lyr": p["verts"][v_idx + 1]
            }

        # 3. Check Segment Midpoint / Edge ('+' virtual vertex to add a new bend on segment i -> i+1)
        best_seg = None
        best_seg_dist = tol_lyr
        for p in nearby_pipes:
            verts = p["verts"]
            for i in range(len(verts) - 1):
                a, b = verts[i], verts[i + 1]
                dx, dy = b.x() - a.x(), b.y() - a.y()
                seg_len_sq = dx * dx + dy * dy
                if seg_len_sq <= 1e-9:
                    continue
                t = ((pt_lyr.x() - a.x()) * dx + (pt_lyr.y() - a.y()) * dy) / seg_len_sq
                t_clamped = max(0.0, min(1.0, t))
                proj_x = a.x() + t_clamped * dx
                proj_y = a.y() + t_clamped * dy
                d = math.hypot(pt_lyr.x() - proj_x, pt_lyr.y() - proj_y)
                if d <= best_seg_dist:
                    best_seg_dist = d
                    mid_x = 0.5 * (a.x() + b.x())
                    mid_y = 0.5 * (a.y() + b.y())
                    d_mid = math.hypot(pt_lyr.x() - mid_x, pt_lyr.y() - mid_y)
                    # Show '+' at midpoint if near midpoint, otherwise at projected point on segment
                    pick_pt = QgsPointXY(mid_x, mid_y) if d_mid <= tol_lyr * 1.4 else QgsPointXY(proj_x, proj_y)
                    best_seg = (p, i, pick_pt)

        if best_seg is not None:
            p, seg_idx, pick_pt = best_seg
            map_center = self.toMapCoordinates(layer, pick_pt)
            return {
                "kind": "add_bend",
                "layer": layer,
                "fid": p["fid"],
                "label": p["label"],
                "insert_after_idx": seg_idx,
                "verts": p["verts"],
                "orig_pt_lyr": QgsPointXY(pick_pt.x(), pick_pt.y()),
                "marker_map_pt": QgsPointXY(map_center.x(), map_center.y()),
                "prev_pt_lyr": p["verts"][seg_idx],
                "next_pt_lyr": p["verts"][seg_idx + 1]
            }

        return None

    def _draw_rubber_band_preview(self, target_map_pt: QgsPointXY):
        if self._grab_state is None:
            return
        layer = self._grab_state["layer"]
        self._bind_canvas_items()
        self._rubber_band.reset(_WKB_LINE_GEOM)

        kind = self._grab_state["kind"]
        if kind == "node":
            for idx_c, cp in enumerate(self._grab_state["connected_pipes"]):
                anc_map = self.toMapCoordinates(layer, cp["anchor_lyr"])
                self._rubber_band.addPoint(anc_map, False, idx_c)
                self._rubber_band.addPoint(target_map_pt, True, idx_c)
        else:
            prev_map = self.toMapCoordinates(layer, self._grab_state["prev_pt_lyr"])
            next_map = self.toMapCoordinates(layer, self._grab_state["next_pt_lyr"])
            self._rubber_band.addPoint(prev_map, False, 0)
            self._rubber_band.addPoint(target_map_pt, False, 0)
            self._rubber_band.addPoint(next_map, True, 0)
        self._rubber_band.show()

    def canvasMoveEvent(self, event):
        if getattr(self.dlg, "_is_updating_layers", False):
            return
        pos = event.pos()
        if self._grab_state is not None:
            snapped_map_pt, is_snapped = self._get_snapped_map_point(pos)
            self._update_snap_marker(snapped_map_pt, is_snapped)
            self._update_hover_marker(snapped_map_pt, self._grab_state["kind"])
            self._draw_rubber_band_preview(snapped_map_pt)
            return

        # Throttle idle hover scanning to ~40 FPS and >= 2px cursor movement so OGR/SQLite is never flooded
        now_t = time.time()
        if (now_t - self._last_hover_ts) < 0.024:
            return
        if self._last_hover_pt is not None and abs(pos.x() - self._last_hover_pt[0]) < 2 and abs(pos.y() - self._last_hover_pt[1]) < 2:
            return
        self._last_hover_ts = now_t
        self._last_hover_pt = (pos.x(), pos.y())

        snapped_map_pt, is_snapped = self._get_snapped_map_point(pos)
        self._update_snap_marker(snapped_map_pt, is_snapped)

        cand = self._find_vertex_or_segment_candidate(pos)
        self._hover_candidate = cand
        if cand is not None:
            self._update_hover_marker(cand["marker_map_pt"], cand["kind"])
            if cand["kind"] == "node":
                n_conn = len(cand["connected_pipes"])
                self.dlg.lbl_status.setText(
                    f"Node Shifter: Click to move Node ({n_conn} connected pipe(s)) — updates elevation & pipe length."
                )
            elif cand["kind"] == "bend":
                self.dlg.lbl_status.setText(
                    f"Node Shifter: Click to move intermediate bend on Pipe {cand['label']} (updates length only)."
                )
            else:
                self.dlg.lbl_status.setText(
                    f"Node Shifter (+): Click to add & drag a new bend on Pipe {cand['label']} (updates length only)."
                )
        else:
            self._hide_hover_marker()

    def canvasPressEvent(self, event):
        if event.button() == _QT_RIGHT_BTN:
            if self._grab_state is not None:
                self._grab_state = None
                self._press_screen_pos = None
                self._hide_all_graphics_for_calc()
                self.dlg.log_info("Node / Bend shift cancelled.")
            return

        if event.button() != _QT_LEFT_BTN or getattr(self.dlg, "_is_updating_layers", False):
            return

        if self._grab_state is None:
            cand = self._find_vertex_or_segment_candidate(event.pos())
            if cand is not None:
                self._grab_state = cand
                self._press_screen_pos = event.pos()
                self._draw_rubber_band_preview(cand["marker_map_pt"])

    def canvasReleaseEvent(self, event):
        if event.button() != _QT_LEFT_BTN or getattr(self.dlg, "_is_updating_layers", False):
            return
        if self._grab_state is None:
            return

        # Support both Click-Move-Click (QGIS Vertex Tool default) and Press-Drag-Release (> 5 px drag)
        if self._press_screen_pos is not None:
            drag_px = math.hypot(
                event.pos().x() - self._press_screen_pos.x(),
                event.pos().y() - self._press_screen_pos.y()
            )
            self._press_screen_pos = None
            if drag_px < 5.0:
                # First click completed: vertex is now grabbed and follows cursor until second click!
                return

        snapped_map_pt, _ = self._get_snapped_map_point(event.pos())
        grab_info = self._grab_state
        self._grab_state = None
        self._hide_all_graphics_for_calc()

        try:
            new_pt_lyr = self.toLayerCoordinates(grab_info["layer"], snapped_map_pt)
        except Exception as ex:
            self.dlg.log_error(f"Could not transform shifted vertex coordinates: {ex}", show_popup=False)
            return

        # Defer layer edit & async hydraulic recalculation outside canvasReleaseEvent so QGIS never hangs
        QTimer.singleShot(
            0,
            lambda: self.dlg.apply_shifted_node_or_bend_and_recalc(grab_info, QgsPointXY(new_pt_lyr.x(), new_pt_lyr.y()))
        )

    def _is_undo_key_event(self, event) -> bool:
        try:
            mods = event.modifiers()
            key = event.key()
            return bool((mods & _QT_CTRL_MOD) and not (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z)
        except Exception:
            return False

    def _is_redo_key_event(self, event) -> bool:
        try:
            mods = event.modifiers()
            key = event.key()
            return bool(
                ((mods & _QT_CTRL_MOD) and key == _QT_KEY_Y) or
                ((mods & _QT_CTRL_MOD) and (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z)
            )
        except Exception:
            return False

    def keyPressEvent(self, event):
        if event.key() == _QT_KEY_ESC and self._grab_state is not None:
            self._grab_state = None
            self._press_screen_pos = None
            self._hide_all_graphics_for_calc()
            self.dlg.log_info("Node / Bend shift cancelled.")
            event.accept()
            return
        if self._is_undo_key_event(event):
            event.accept()
            if self._grab_state is not None:
                self._grab_state = None
                self._press_screen_pos = None
                self._hide_all_graphics_for_calc()
                self.dlg.log_info("Node / Bend shift cancelled.")
            else:
                QTimer.singleShot(0, self.dlg.undo_node_shift)
            return
        if self._is_redo_key_event(event):
            event.accept()
            if self._grab_state is None:
                QTimer.singleShot(0, self.dlg.redo_node_shift)
            return
        super().keyPressEvent(event)


# ==============================================================================
# Regarding Copyright and Strict Warning - The cloud computation API, backend
# algorithms, and user credentials are proprietary services. Sharing API
# credentials, automated abuse, or unauthorized access to the cloud backend is
# prohibited and may result in account suspension and legal action.
# (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
# ==============================================================================
class AlignmentModifierMapTool(QgsMapTool):
    """
    Unified Interactive Map Tool for the 5 new Alignment Modifier operations in Tab 8/9:
      1. 'reconnect'       : Click pipe -> click one of that pipe's endpoints -> click another existing network node with snapping.
      2. 'add_junction'    : Click on a pipe interior segment to split the pipe into 2 uniquely labeled segments with DEM elevation.
      3. 'remove_junction' : Click an extra junction with ONLY 2 connected pipes to merge them (using larger diameter); blocks >= 3 pipes.
      4. 'draw_pipe'       : Click start point, optional intermediate bends, and double-click / right-click / Enter to finish drawing a new pipe with default diameter.
      5. 'remove_pipe'     : Click on a pipe to remove it from the network.
    All operations support Undo (Ctrl+Z) & Redo (Ctrl+Y), snapping, pre-basic alignment validation,
    and automatic cloud hydraulic calculation + labeling (or clearing labels/attributes if validation fails).
    """
    def __init__(self, canvas, dialog):
        super().__init__(canvas)
        self.canvas = canvas
        self.dlg = dialog
        self.mode = None  # 'reconnect', 'add_junction', 'remove_junction', 'draw_pipe', 'remove_pipe'
        self.setCursor(_QT_CROSS_CURSOR)
        items = _get_session_canvas_items(canvas)
        self._hover_marker = items["hover_marker"]
        self._snap_marker = items["snap_marker"]
        self._rubber_band = items["rubber_band"]
        self._last_hover_ts = 0.0
        self._last_hover_pt = None
        # State for 'reconnect' mode (Step 1: select pipe, Step 2: select pipe endpoint, Step 3: click target network node)
        self._recon_pipe = None       # dict with fid, label, verts, layer
        self._recon_end_is_start = None  # True if start node selected, False if stop node selected
        # State for 'draw_pipe' mode
        self._draw_pts_lyr = []       # list of QgsPointXY in active pipe layer CRS

    def _bind_canvas_items(self):
        items = _get_session_canvas_items(self.canvas)
        self._hover_marker = items["hover_marker"]
        self._snap_marker = items["snap_marker"]
        self._rubber_band = items["rubber_band"]

    def set_modifier_mode(self, mode_str: str):
        self.mode = mode_str
        self.reset_state()

    def reset_state(self):
        self._recon_pipe = None
        self._recon_end_is_start = None
        self._draw_pts_lyr = []
        self._hide_all_graphics()

    def activate(self):
        super().activate()
        self.setCursor(_QT_CROSS_CURSOR)
        self._bind_canvas_items()
        self.reset_state()

    def deactivate(self):
        self.reset_state()
        try:
            if self.dlg is not None:
                self.dlg._sync_modifier_buttons_unchecked(except_mode=None)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().deactivate()

    def _hide_all_graphics(self):
        try:
            self._bind_canvas_items()
            if self._hover_marker is not None:
                self._hover_marker.hide()
            if self._snap_marker is not None:
                self._snap_marker.hide()
            if self._rubber_band is not None:
                self._rubber_band.reset(_WKB_LINE_GEOM)
                self._rubber_band.hide()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _show_marker(self, map_pt: QgsPointXY, color_rgb=(211, 47, 47), fill_rgba=(255, 235, 59, 200), size=12, icon_type=None):
        self._bind_canvas_items()
        self._hover_marker.setIconType(icon_type if icon_type is not None else _VM_CIRCLE)
        self._hover_marker.setColor(QColor(*color_rgb))
        self._hover_marker.setFillColor(QColor(*fill_rgba))
        self._hover_marker.setIconSize(size)
        self._hover_marker.setPenWidth(3)
        self._hover_marker.setCenter(map_pt)
        if not self._hover_marker.isVisible():
            self._hover_marker.show()

    def _get_pixel_tol_in_layer_crs(self, layer, screen_pos, px_radius=12.0):
        map_pt = self.toMapCoordinates(screen_pos)
        mupp = self.canvas.mapUnitsPerPixel()
        px_tol_map = max(float(mupp) * px_radius, 0.4) if (mupp and mupp > 0) else 4.0
        rect_map = QgsRectangle(
            map_pt.x() - px_tol_map * 1.6, map_pt.y() - px_tol_map * 1.6,
            map_pt.x() + px_tol_map * 1.6, map_pt.y() + px_tol_map * 1.6
        )
        rect_lyr = self.toLayerCoordinates(layer, rect_map)
        pt_lyr = self.toLayerCoordinates(layer, map_pt)
        p1_lyr = self.toLayerCoordinates(layer, QgsPointXY(map_pt.x() + px_tol_map, map_pt.y()))
        tol_lyr = max(math.hypot(p1_lyr.x() - pt_lyr.x(), p1_lyr.y() - pt_lyr.y()), 0.35)
        return map_pt, pt_lyr, rect_lyr, tol_lyr

    def _scan_nearby_pipes(self, layer, rect_lyr):
        f_lbl = self.dlg.resolve_actual_field_name(layer, "Label")
        user_lbl = self.dlg.cmb_pipe_id.currentField() if hasattr(self.dlg, "cmb_pipe_id") else ""
        f_names = layer.fields().names()
        pipes = []
        try:
            req = QgsFeatureRequest().setFilterRect(rect_lyr)
            for idx_s, feat in enumerate(layer.getFeatures(req)):
                if idx_s > 600:
                    break
                if not feat.hasGeometry() or feat.geometry().isEmpty():
                    continue
                geom = QgsGeometry(feat.geometry())
                if geom.isMultipart():
                    try:
                        merged = geom.mergeLines()
                        if merged and not merged.isEmpty():
                            geom = merged
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts = [QgsPointXY(v.x(), v.y()) for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                if len(verts) < 2:
                    continue
                lbl = self.dlg.safe_str(feat[f_lbl], "") if f_lbl in f_names else ""
                if not lbl and user_lbl and user_lbl in f_names:
                    lbl = self.dlg.safe_str(feat[user_lbl], "")
                if not lbl:
                    lbl = f"P_{feat.id()}"
                pipes.append({
                    "fid": int(feat.id()),
                    "label": lbl,
                    "verts": verts,
                    "feat": feat
                })
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return pipes

    def _find_closest_pipe_and_projection(self, layer, screen_pos):
        try:
            _, pt_lyr, rect_lyr, tol_lyr = self._get_pixel_tol_in_layer_crs(layer, screen_pos, px_radius=12.0)
        except Exception:
            return None
        pipes = self._scan_nearby_pipes(layer, rect_lyr)
        best = None
        best_d = tol_lyr
        for p in pipes:
            verts = p["verts"]
            tot_len = 0.0
            for i in range(len(verts) - 1):
                tot_len += math.hypot(verts[i + 1].x() - verts[i].x(), verts[i + 1].y() - verts[i].y())
            accum = 0.0
            for i in range(len(verts) - 1):
                a, b = verts[i], verts[i + 1]
                seg_len = math.hypot(b.x() - a.x(), b.y() - a.y())
                d, t, px, py = _pt_seg_proj(pt_lyr.x(), pt_lyr.y(), a.x(), a.y(), b.x(), b.y())
                if d <= best_d:
                    best_d = d
                    best = {
                        "pipe": p,
                        "seg_idx": i,
                        "t": t,
                        "proj_pt_lyr": QgsPointXY(px, py),
                        "chain_d": accum + t * seg_len,
                        "tot_len": tot_len,
                        "dist_lyr": d,
                        "tol_lyr": tol_lyr
                    }
                accum += seg_len
        return best

    def _find_existing_network_node(self, layer, screen_pos, exclude_fid=None, exclude_pt_lyr=None):
        """Finds an existing pipe endpoint or source point near screen_pos for snapping."""
        try:
            _, pt_lyr, rect_lyr, tol_lyr = self._get_pixel_tol_in_layer_crs(layer, screen_pos, px_radius=14.0)
        except Exception:
            return None
        pipes = self._scan_nearby_pipes(layer, rect_lyr)
        best_pt = None
        best_d = tol_lyr
        for p in pipes:
            if exclude_fid is not None and p["fid"] == exclude_fid:
                continue
            for end_v in (p["verts"][0], p["verts"][-1]):
                if exclude_pt_lyr is not None and math.hypot(end_v.x() - exclude_pt_lyr.x(), end_v.y() - exclude_pt_lyr.y()) <= 1e-3:
                    continue
                d = math.hypot(pt_lyr.x() - end_v.x(), pt_lyr.y() - end_v.y())
                if d <= best_d:
                    best_d = d
                    best_pt = QgsPointXY(end_v.x(), end_v.y())

        # Also check Source Points Layer so user can snap a drawn/reconnected pipe to a Source node
        src_lyr = self.dlg.cmb_sources.currentLayer() if hasattr(self.dlg, "cmb_sources") else None
        if src_lyr and src_lyr.isValid():
            try:
                xf_s_to_p = (
                    QgsCoordinateTransform(src_lyr.crs(), layer.crs(), QgsProject.instance())
                    if (src_lyr.crs().isValid() and layer.crs().isValid() and src_lyr.crs() != layer.crs())
                    else None
                )
                for sf in src_lyr.getFeatures():
                    if sf.hasGeometry() and not sf.geometry().isEmpty():
                        for sv in sf.geometry().vertices():
                            spt = QgsPointXY(sv.x(), sv.y())
                            if xf_s_to_p:
                                spt = xf_s_to_p.transform(spt)
                            d = math.hypot(pt_lyr.x() - spt.x(), pt_lyr.y() - spt.y())
                            if d <= best_d:
                                best_d = d
                                best_pt = spt
                            break
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return best_pt

    def _find_junction_cluster(self, layer, screen_pos):
        """Finds a junction node near screen_pos and returns all pipes connected at that junction."""
        try:
            _, pt_lyr, rect_lyr, tol_lyr = self._get_pixel_tol_in_layer_crs(layer, screen_pos, px_radius=14.0)
        except Exception:
            return None
        pipes = self._scan_nearby_pipes(layer, rect_lyr)
        best_v = None
        best_d = tol_lyr
        for p in pipes:
            for end_v in (p["verts"][0], p["verts"][-1]):
                d = math.hypot(pt_lyr.x() - end_v.x(), pt_lyr.y() - end_v.y())
                if d <= best_d:
                    best_d = d
                    best_v = QgsPointXY(end_v.x(), end_v.y())
        if best_v is None:
            return None

        snap_m = max(float(self.dlg.spn_node_snap.value()), 0.60) if hasattr(self.dlg, "spn_node_snap") else 0.60
        weld_r = (snap_m / 111320.0) if (layer.crs().isValid() and layer.crs().mapUnits() != _DIST_METERS) else max(snap_m, 0.50)
        box = QgsRectangle(best_v.x() - weld_r * 2.5, best_v.y() - weld_r * 2.5, best_v.x() + weld_r * 2.5, best_v.y() + weld_r * 2.5)
        all_near = self._scan_nearby_pipes(layer, box)
        connected = []
        for p in all_near:
            d0 = math.hypot(p["verts"][0].x() - best_v.x(), p["verts"][0].y() - best_v.y())
            d1 = math.hypot(p["verts"][-1].x() - best_v.x(), p["verts"][-1].y() - best_v.y())
            if d0 <= weld_r and d0 <= d1:
                connected.append({"pipe": p, "is_start": True})
            elif d1 <= weld_r:
                connected.append({"pipe": p, "is_start": False})
        return {"node_pt_lyr": best_v, "connected": connected, "weld_r": weld_r}

    def canvasMoveEvent(self, event):
        if getattr(self.dlg, "_is_updating_layers", False) or not self.mode:
            return
        pos = event.pos()
        now_t = time.time()
        if (now_t - self._last_hover_ts) < 0.024:
            return
        self._last_hover_ts = now_t

        layer = self.dlg.get_active_pipe_layer()
        if not layer or not layer.isValid():
            return

        if False:
            if self._recon_pipe is None:
                hit = self._find_closest_pipe_and_projection(layer, pos)
                if hit:
                    mp = self.toMapCoordinates(layer, hit["proj_pt_lyr"])
                    self._show_marker(mp, (21, 101, 192), (187, 222, 251, 200), 11)
                    self.dlg.lbl_status.setText(f"Reconnect (Step 1/3): Click to select Pipe {hit['pipe']['label']}.")
                else:
                    self._hover_marker.hide()
            elif self._recon_end_is_start is None:
                # Step 2: only allow hovering/selecting start or stop node of self._recon_pipe
                _, pt_lyr, _, tol_lyr = self._get_pixel_tol_in_layer_crs(layer, pos, px_radius=16.0)
                v0 = self._recon_pipe["verts"][0]
                v1 = self._recon_pipe["verts"][-1]
                d0 = math.hypot(pt_lyr.x() - v0.x(), pt_lyr.y() - v0.y())
                d1 = math.hypot(pt_lyr.x() - v1.x(), pt_lyr.y() - v1.y())
                if d0 <= d1 and d0 <= tol_lyr * 1.8:
                    mp = self.toMapCoordinates(layer, v0)
                    self._show_marker(mp, (211, 47, 47), (255, 235, 59, 220), 13)
                    self.dlg.lbl_status.setText(f"Reconnect (Step 2/3): Click to grab START node of Pipe {self._recon_pipe['label']}.")
                elif d1 <= tol_lyr * 1.8:
                    mp = self.toMapCoordinates(layer, v1)
                    self._show_marker(mp, (211, 47, 47), (255, 235, 59, 220), 13)
                    self.dlg.lbl_status.setText(f"Reconnect (Step 2/3): Click to grab STOP node of Pipe {self._recon_pipe['label']}.")
                else:
                    self._hover_marker.hide()
                    self.dlg.lbl_status.setText(f"Reconnect (Step 2/3): Click either endpoint of selected Pipe {self._recon_pipe['label']}.")
            else:
                # Step 3: snap to another existing node in the network
                orig_end = self._recon_pipe["verts"][0] if self._recon_end_is_start else self._recon_pipe["verts"][-1]
                other_end = self._recon_pipe["verts"][-1] if self._recon_end_is_start else self._recon_pipe["verts"][0]
                snap_node = self._find_existing_network_node(layer, pos, exclude_fid=self._recon_pipe["fid"], exclude_pt_lyr=orig_end)
                if snap_node is not None and math.hypot(snap_node.x() - other_end.x(), snap_node.y() - other_end.y()) <= 1e-2:
                    snap_node = None
                target_map = self.toMapCoordinates(layer, snap_node) if snap_node is not None else self.toMapCoordinates(pos)
                if snap_node is not None:
                    self._show_marker(target_map, (46, 125, 50), (200, 230, 201, 230), 13)
                    self.dlg.lbl_status.setText(f"Reconnect (Step 3/3): Snapped to existing network node! Click to reconnect Pipe {self._recon_pipe['label']}.")
                else:
                    self._hover_marker.hide()
                    self.dlg.lbl_status.setText("Reconnect (Step 3/3): Move cursor onto an existing network node to snap & reconnect.")
                # Draw rubber-band preview of reconnected pipe
                self._bind_canvas_items()
                self._rubber_band.reset(_WKB_LINE_GEOM)
                verts = list(self._recon_pipe["verts"])
                if self._recon_end_is_start:
                    self._rubber_band.addPoint(target_map, False)
                    for v in verts[1:]:
                        self._rubber_band.addPoint(self.toMapCoordinates(layer, v), False)
                else:
                    for v in verts[:-1]:
                        self._rubber_band.addPoint(self.toMapCoordinates(layer, v), False)
                    self._rubber_band.addPoint(target_map, False)
                self._rubber_band.show()

        elif self.mode == "add_junction":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if hit and hit["tol_lyr"] < hit["chain_d"] < (hit["tot_len"] - hit["tol_lyr"]):
                mp = self.toMapCoordinates(layer, hit["proj_pt_lyr"])
                self._show_marker(mp, (46, 125, 50), (200, 230, 201, 220), 12)
                self.dlg.lbl_status.setText(f"Add Junction: Click to split Pipe {hit['pipe']['label']} at ({hit['proj_pt_lyr'].x():.1f}, {hit['proj_pt_lyr'].y():.1f}).")
            else:
                self._hover_marker.hide()

        elif self.mode == "remove_junction":
            jc = self._find_junction_cluster(layer, pos)
            if jc and jc["connected"]:
                mp = self.toMapCoordinates(layer, jc["node_pt_lyr"])
                n_c = len(jc["connected"])
                if n_c == 2:
                    self._show_marker(mp, (46, 125, 50), (200, 230, 201, 220), 13)
                    p_names = " & ".join(c["pipe"]["label"] for c in jc["connected"])
                    self.dlg.lbl_status.setText(f"Remove Junction: Click to merge 2 pipes ({p_names}) into 1 pipe.")
                else:
                    self._show_marker(mp, (198, 40, 40), (255, 205, 210, 220), 13, _VM_X)
                    self.dlg.lbl_status.setText(f"Remove Junction Blocked: Node has {n_c} pipes connected (only 2-pipe junctions can be removed).")
            else:
                self._hover_marker.hide()

        elif self.mode == "draw_pipe":
            snap_node = self._find_existing_network_node(layer, pos)
            cur_map = self.toMapCoordinates(layer, snap_node) if snap_node is not None else self.toMapCoordinates(pos)
            if snap_node is not None:
                self._show_marker(cur_map, (46, 125, 50), (200, 230, 201, 220), 12)
            else:
                self._hover_marker.hide()
            if self._draw_pts_lyr:
                self._bind_canvas_items()
                self._rubber_band.reset(_WKB_LINE_GEOM)
                for pt_l in self._draw_pts_lyr:
                    self._rubber_band.addPoint(self.toMapCoordinates(layer, pt_l), False)
                self._rubber_band.addPoint(cur_map, True)
                self._rubber_band.show()

        elif self.mode == "add_valve":
            hit_v = self._find_closest_pipe_and_projection(layer, pos)
            if hit_v is not None:
                mp = self.toMapCoordinates(layer, hit_v["proj_pt_lyr"])
                self._show_marker(mp, (21, 101, 192), (187, 222, 251, 220), 12)
                self.dlg.lbl_status.setText(f"Add Valve: Click to place valve on Pipe {hit_v['pipe']['label']} at Ch {hit_v['chain_d']:.1f} m.")
            else:
                self._hover_marker.hide()
            return
        elif self.mode == "remove_valve":
            hit_rv = self._find_closest_pipe_and_projection(layer, pos)
            if hit_rv is not None:
                mp = self.toMapCoordinates(layer, hit_rv["proj_pt_lyr"])
                self._show_marker(mp, (198, 40, 40), (255, 205, 210, 220), 12, _VM_X)
                self.dlg.lbl_status.setText(f"Remove Valve: Click Pipe {hit_rv['pipe']['label']} to clear its valve.")
            else:
                self._hover_marker.hide()
            return
        if self.mode == "remove_pipe":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if hit:
                mp = self.toMapCoordinates(layer, hit["proj_pt_lyr"])
                self._show_marker(mp, (198, 40, 40), (255, 205, 210, 220), 12, _VM_X)
                self.dlg.lbl_status.setText(f"Remove Pipe: Click to delete Pipe {hit['pipe']['label']} (FID {hit['pipe']['fid']}).")
            else:
                self._hover_marker.hide()

    def canvasDoubleClickEvent(self, event):
        if self.mode == "draw_pipe" and len(self._draw_pts_lyr) >= 2:
            pts_copy = list(self._draw_pts_lyr)
            self.reset_state()
            QTimer.singleShot(0, lambda: self.dlg.execute_draw_pipe_and_recalc(pts_copy))
            event.accept()

    def canvasReleaseEvent(self, event):
        if getattr(self.dlg, "_is_updating_layers", False) or not self.mode:
            return
        _am_perm = "valve_add" if self.mode == "add_valve" else ("valve_remove" if self.mode == "remove_valve" else "hydraulic_calc")
        if not self.dlg.check_tool_permission_with_alert(_am_perm, force_refresh=False):
            return

        layer = self.dlg.get_active_pipe_layer()
        if not layer or not layer.isValid():
            self.dlg.log_error("No valid Pipe Alignment layer is active.")
            return

        if event.button() == _QT_RIGHT_BTN:
            if self.mode == "draw_pipe" and len(self._draw_pts_lyr) >= 2:
                pts_copy = list(self._draw_pts_lyr)
                self.reset_state()
                QTimer.singleShot(0, lambda: self.dlg.execute_draw_pipe_and_recalc(pts_copy))
            else:
                self.reset_state()
                self.dlg.log_info(f"{self.mode.replace('_', ' ').title()} selection reset.")
            return

        if event.button() != _QT_LEFT_BTN:
            return

        pos = event.pos()

        if False:
            if self._recon_pipe is None:
                hit = self._find_closest_pipe_and_projection(layer, pos)
                if not hit:
                    _get_iface().messageBar().pushMessage(LOG_TAG, "Reconnect: Click directly on a pipe first.", level=_MSG_INFO, duration=2)
                    return
                self._recon_pipe = hit["pipe"]
                self._bind_canvas_items()
                self._rubber_band.reset(_WKB_LINE_GEOM)
                for v in self._recon_pipe["verts"]:
                    self._rubber_band.addPoint(self.toMapCoordinates(layer, v), False)
                self._rubber_band.show()
                self.dlg.log_info(f"Reconnect (Step 2/3): Selected Pipe {self._recon_pipe['label']}. Now click its Start or Stop endpoint to reconnect.")
            elif self._recon_end_is_start is None:
                _, pt_lyr, _, tol_lyr = self._get_pixel_tol_in_layer_crs(layer, pos, px_radius=18.0)
                v0 = self._recon_pipe["verts"][0]
                v1 = self._recon_pipe["verts"][-1]
                d0 = math.hypot(pt_lyr.x() - v0.x(), pt_lyr.y() - v0.y())
                d1 = math.hypot(pt_lyr.x() - v1.x(), pt_lyr.y() - v1.y())
                if d0 <= d1 and d0 <= tol_lyr * 2.2:
                    self._recon_end_is_start = True
                    self.dlg.log_info(f"Reconnect (Step 3/3): Grabbed START node of Pipe {self._recon_pipe['label']}. Click an existing network node to connect.")
                elif d1 <= tol_lyr * 2.2:
                    self._recon_end_is_start = False
                    self.dlg.log_info(f"Reconnect (Step 3/3): Grabbed STOP node of Pipe {self._recon_pipe['label']}. Click an existing network node to connect.")
                else:
                    _get_iface().messageBar().pushMessage(
                        LOG_TAG,
                        f"Please click one of the endpoints (Start or Stop node) of selected Pipe {self._recon_pipe['label']} (or Right-click to pick a different pipe).",
                        level=_MSG_WARN,
                        duration=3
                    )
            else:
                orig_end = self._recon_pipe["verts"][0] if self._recon_end_is_start else self._recon_pipe["verts"][-1]
                other_end = self._recon_pipe["verts"][-1] if self._recon_end_is_start else self._recon_pipe["verts"][0]
                snap_node = self._find_existing_network_node(layer, pos, exclude_fid=self._recon_pipe["fid"], exclude_pt_lyr=orig_end)
                if snap_node is not None and math.hypot(snap_node.x() - other_end.x(), snap_node.y() - other_end.y()) <= 1e-2:
                    snap_node = None
                if snap_node is None:
                    _get_iface().messageBar().pushMessage(
                        LOG_TAG,
                        "Reconnect requires clicking an existing node in the network. Move cursor onto an existing pipe node/source until the green snap circle appears.",
                        level=_MSG_WARN,
                        duration=4
                    )
                    return
                p_info = dict(self._recon_pipe)
                is_start_flag = bool(self._recon_end_is_start)
                target_pt = QgsPointXY(snap_node.x(), snap_node.y())
                self.reset_state()
                QTimer.singleShot(0, lambda: self.dlg.execute_reconnect_pipe_and_recalc(p_info, is_start_flag, target_pt))

        elif self.mode == "add_junction":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if not hit:
                _get_iface().messageBar().pushMessage(LOG_TAG, "Add Junction: Click directly on a pipe line.", level=_MSG_INFO, duration=2)
                return
            if hit["chain_d"] <= hit["tol_lyr"] or hit["chain_d"] >= (hit["tot_len"] - hit["tol_lyr"]):
                _get_iface().messageBar().pushMessage(LOG_TAG, "Add Junction: Click on the interior of a pipe segment (away from existing endpoints).", level=_MSG_WARN, duration=3)
                return
            self.reset_state()
            QTimer.singleShot(0, lambda h=hit: self.dlg.execute_add_junction_and_recalc(h))

        elif self.mode == "remove_junction":
            jc = self._find_junction_cluster(layer, pos)
            if not jc or not jc["connected"]:
                _get_iface().messageBar().pushMessage(LOG_TAG, "Remove Junction: Click directly on a junction node.", level=_MSG_INFO, duration=2)
                return
            self.reset_state()
            QTimer.singleShot(0, lambda j_info=jc: self.dlg.execute_remove_junction_and_recalc(j_info))

        elif self.mode == "draw_pipe":
            snap_node = self._find_existing_network_node(layer, pos)
            if snap_node is not None:
                pt_lyr = QgsPointXY(snap_node.x(), snap_node.y())
            else:
                pt_lyr = self.toLayerCoordinates(layer, self.toMapCoordinates(pos))
            if not self._draw_pts_lyr or math.hypot(pt_lyr.x() - self._draw_pts_lyr[-1].x(), pt_lyr.y() - self._draw_pts_lyr[-1].y()) > 0.01:
                self._draw_pts_lyr.append(QgsPointXY(pt_lyr.x(), pt_lyr.y()))
            if len(self._draw_pts_lyr) == 1:
                self.dlg.log_info("Draw Pipe: Start point set. Click intermediate bends or endpoint, then Right-Click / Double-Click / press Enter to finish.")
            else:
                self.dlg.log_info(f"Draw Pipe: {len(self._draw_pts_lyr)} vertices placed. Right-Click / Double-Click / press Enter to finish pipe.")

        elif self.mode == "add_valve":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if not hit:
                _get_iface().messageBar().pushMessage(LOG_TAG, "Add Valve: Click directly on a pipe to place a valve.", level=_MSG_INFO, duration=2)
                return
            v_hit = dict(hit["pipe"])
            v_hit["chainage_m"] = float(hit.get("chain_d", 0.0))
            self.reset_state()
            QTimer.singleShot(0, lambda vh=v_hit: self.dlg.open_valve_panel_for_pipe_hit(vh))

        elif self.mode == "remove_valve":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if not hit:
                _get_iface().messageBar().pushMessage(LOG_TAG, "Remove Valve: Click directly on a pipe with a valve.", level=_MSG_INFO, duration=2)
                return
            v_hit = dict(hit["pipe"])
            v_hit["chainage_m"] = float(hit.get("chain_d", 0.0))
            self.reset_state()
            QTimer.singleShot(0, lambda vh=v_hit: self.dlg.remove_valve_from_pipe(vh))

        elif self.mode == "remove_pipe":
            hit = self._find_closest_pipe_and_projection(layer, pos)
            if not hit:
                _get_iface().messageBar().pushMessage(LOG_TAG, "Remove Pipe: Click directly on a pipe to remove it.", level=_MSG_INFO, duration=2)
                return
            p_info = dict(hit["pipe"])
            self.reset_state()
            QTimer.singleShot(0, lambda: self.dlg.execute_remove_pipe_and_recalc(p_info))

    def keyPressEvent(self, event):
        if event.key() == _QT_KEY_ESC:
            self.reset_state()
            self.dlg.log_info("Operation cancelled.")
            event.accept()
            return
        if self.mode == "draw_pipe" and event.key() in (_QT_KEY_RET, _QT_KEY_ENT) and len(self._draw_pts_lyr) >= 2:
            pts_copy = list(self._draw_pts_lyr)
            self.reset_state()
            QTimer.singleShot(0, lambda: self.dlg.execute_draw_pipe_and_recalc(pts_copy))
            event.accept()
            return
        mods = event.modifiers()
        key = event.key()
        if (mods & _QT_CTRL_MOD) and not (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z:
            event.accept()
            self.reset_state()
            QTimer.singleShot(0, self.dlg.undo_node_shift)
            return
        if ((mods & _QT_CTRL_MOD) and key == _QT_KEY_Y) or ((mods & _QT_CTRL_MOD) and (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z):
            event.accept()
            self.reset_state()
            QTimer.singleShot(0, self.dlg.redo_node_shift)
            return
        super().keyPressEvent(event)


class InputSubWindowDialog(QDialog):
    """
    Resizable, scrollable QDialog wrapper allowing any input panel (Alignment Validation,
    Hydraulic Solver & Limits, or Excel Paste) to be opened as a standalone QDialog
    and automatically docked back into the Left QDockWidget when minimized or closed.
    """
    def __init__(self, title, scroll_widget, inner_widget, on_close_return_callback, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(
            _QT_WINDOW |
            _QT_WIN_MIN |
            _QT_WIN_MAX |
            _QT_WIN_CLOSE
        )
        self.setSizeGripEnabled(True)
        self.setMinimumSize(300, 320)
        self.setMaximumSize(16777215, 16777215)
        self.resize(560, 680)

        self.scroll_widget = scroll_widget
        self.inner_widget = inner_widget
        self.on_close_return_callback = on_close_return_callback
        self._restored = False

        # Ensure scroll_widget is a working QScrollArea hosting inner_widget
        if isinstance(self.scroll_widget, QScrollArea):
            if self.inner_widget is not None and self.scroll_widget.widget() is not self.inner_widget:
                self.scroll_widget.setWidget(self.inner_widget)
            self.scroll_widget.setWidgetResizable(True)
            self.scroll_widget.setVerticalScrollBarPolicy(_SB_ALWAYS_ON)
            self.scroll_widget.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(6)
        lay.addWidget(self.scroll_widget, stretch=1)
        self.scroll_widget.show()
        if self.inner_widget is not None:
            self.inner_widget.show()

        btn_bar = QHBoxLayout()
        self.btn_dock_back = QPushButton("📌 Dock to Left Panel")
        self.btn_dock_back.setToolTip("Return this window to the Left QDockWidget panel")
        self.btn_dock_back.setStyleSheet("background-color: #1565c0; color: white; font-weight: bold; padding: 5px 12px; border-radius: 4px;")
        self.btn_dock_back.clicked.connect(self.restore_and_close)

        self.btn_dialog_close = QPushButton("✖ Close")
        self.btn_dialog_close.setToolTip("Close dialog and return panel to Left QDockWidget")
        self.btn_dialog_close.setStyleSheet("background-color: #c62828; color: white; font-weight: bold; padding: 5px 12px; border-radius: 4px;")
        self.btn_dialog_close.clicked.connect(self.restore_and_close)

        btn_bar.addStretch(1)
        btn_bar.addWidget(self.btn_dock_back)
        btn_bar.addWidget(self.btn_dialog_close)
        lay.addLayout(btn_bar)

    def _do_restore(self):
        if not self._restored:
            self._restored = True
            if self.on_close_return_callback:
                self.on_close_return_callback(self.scroll_widget, self.inner_widget)

    def restore_and_close(self):
        self._do_restore()
        self.close()

    def changeEvent(self, event):
        try:
            if event is not None and event.type() == _QEV_WIN_STATE:
                if self.isMinimized():
                    # When minimized, immediately return the panel to the Left QDockWidget so it is visible there!
                    self._do_restore()
                    QTimer.singleShot(0, self.close)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().changeEvent(event)

    def reject(self):
        self._do_restore()
        super().reject()

    def closeEvent(self, event):
        self._do_restore()
        super().closeEvent(event)


# ==============================================================================
# Regarding Copyright and Strict Warning - The cloud computation API, backend
# algorithms, and user credentials are proprietary services. Sharing API
# credentials, automated abuse, or unauthorized access to the cloud backend is
# prohibited and may result in account suspension and legal action.
# (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
# ==============================================================================
class CloudPDNHydraulicClientDialog(QWidget):
    """
    Compact Left-Docked PDN Hydraulic & Alignment Panel (hosted inside a left QDockWidget,
    with QDialog pop-out support and docked Interactive Issue Finder / Validation Notification sub-windows).
    All references to 'Free' and 'Pro' are removed from the UI display.
    """
    SETTINGS_PREFIX = "PDN_Advance_Cloud_Client_v4/"
    LEGACY_SETTINGS_PREFIX = "PDN_Advance_Cloud_Client_v3/"

    # Stacked sub-window page indices in Left QDockWidget
    PAGE_HOME_COMPACT = 0
    PAGE_ALIGN_AUDIT_INPUT = 1          # 1. Alignment Validation (Input)
    PAGE_ALIGN_AUDIT_ISSUES = 2         # 1B. Alignment Validation Issues Notification Window
    PAGE_ALIGN_SPLIT_INPUT = 3          # 2. Alignment Validation (Split Pipes) (Input)
    PAGE_ALIGN_SPLIT_ISSUES = 4         # 2B. Alignment Validation (Split Pipes) Issues Notification Window
    PAGE_HYDRAULIC_INPUTS = 5           # 3. Inputs (Output Mode, Layers & Modified Hazen-Williams)
    PAGE_EXCEL_PASTE = 6                # 5. Excel Paste (Dia, Chak, BOQ)
    PAGE_HYDRAULIC_ISSUES = 7           # Interactive Issue Finder & Summary Notification Window
    PAGE_HYDRAULIC_LIMITS_LABELS = 8    # 4. Hydraulic Limits Notifier & Labels
    PAGE_ALIGNMENT_MODIFIER = 9
    PAGE_CLICK_INSPECT_LABEL = 10         # 8. Alignment Modifier (Interactive Network Editing Tools)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = QSettings()
        self.setMinimumWidth(240)
        self.setMaximumWidth(16777215)
        self._dock_page_containers = {}
        self.map_click_tool = None
        self.node_shifter_tool = None
        self.alignment_modifier_tool = None
        self._last_server_boq_list = []
        self.active_task = None
        self.is_calculating = False
        self.highlight = None
        self.work_crs = QgsCoordinateReferenceSystem("EPSG:32643")
        self.last_calculated_pipe_layer = None
        self.last_calculated_outlet_layer = None
        self.last_calculated_junction_layer = None
        self.last_export_rows = []
        self.custom_label_dia_map = {}
        self.map_click_dia_overrides = {}
        self._shifter_geom_overrides = {}
        self._shifter_undo_stack = []
        self._shifter_redo_stack = []
        self._pending_context = None
        self._cached_calc_state = None
        self._perm_cache = {}
        self._nav_history = [self.PAGE_HOME_COMPACT]
        self._active_popup_dialog = None
        self.dock_widget = None
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.timeout.connect(self._perform_auto_save_to_disk)
        self._project_save_timer = QTimer(self)
        self._project_save_timer.setSingleShot(True)
        self._project_save_timer.timeout.connect(self._perform_project_file_save)
        self._queued_calc_request = None
        self._is_updating_layers = False
        self._task_keepalive = []
        self._cached_chak_index = None
        self._interactive_recalc_timer = QTimer(self)
        self._interactive_recalc_timer.setSingleShot(True)
        self._interactive_recalc_timer.timeout.connect(self._flush_queued_cloud_recalc)

        self.device_id, self.device_info = _compute_stable_device_identity()
        self.settings.setValue(self.SETTINGS_PREFIX + "device_id", self.device_id)
        self._last_server_min_catalog_dia = None

        self._is_closing = False
        try:
            QgsProject.instance().layerWillBeRemoved.connect(self._on_project_layer_will_be_removed)
            QgsProject.instance().readProject.connect(self._on_qgis_project_opened)
            QgsProject.instance().cleared.connect(self._on_qgis_project_cleared)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        self.init_ui()
        self._default_boq_text = self.txt_boq.toPlainText() if _is_qgis_obj_alive(getattr(self, "txt_boq", None)) else ""
        self.load_saved_settings()

    def _on_project_layer_will_be_removed(self, layer_id: str):
        """Immediately clears cached layer references if a layer is removed from the QGIS project."""
        try:
            if self.last_calculated_pipe_layer is not None:
                if not _is_qgis_obj_alive(self.last_calculated_pipe_layer) or self.last_calculated_pipe_layer.id() == layer_id:
                    self.last_calculated_pipe_layer = None
                    self.last_calculated_outlet_layer = None
                    self.last_calculated_junction_layer = None
        except Exception:
            self.last_calculated_pipe_layer = None
            self.last_calculated_outlet_layer = None
            self.last_calculated_junction_layer = None

    def _on_qgis_project_cleared(self):
        """Resets project-specific inputs, valves, and overrides when a new/blank QGIS project is created."""
        if getattr(self, "_is_closing", False) or not _is_qgis_obj_alive(self):
            return
        try:
            self._apply_project_defaults(silent=True)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _on_qgis_project_opened(self, _doc=None):
        """Loads project-specific inputs and valves after a QGIS project file finishes loading."""
        if getattr(self, "_is_closing", False) or not _is_qgis_obj_alive(self):
            return
        try:
            QTimer.singleShot(0, self.load_saved_settings)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    @staticmethod
    def safe_float(val, default=None):
        if val is None or val == NULL:
            return default
        try:
            f_val = float(val)
            return default if math.isnan(f_val) else f_val
        except (ValueError, TypeError):
            return default

    @staticmethod
    def safe_str(val, default=""):
        if val is None or val == NULL:
            return default
        s = str(val).strip()
        return default if (not s or s.upper() in ("NULL", "NONE", "NAN")) else s

    @staticmethod
    def is_pure_float(s):
        return bool(re.match(r"^[-+]?\d+(\.\d+)?$", s.strip().replace(",", "")))

    @staticmethod
    def norm_chak_key(s):
        return re.sub(r"\s*([/\-])\s*", r"\1", s.strip().upper())

    def log_info(self, msg):
        clean_msg = _sanitize_user_message(msg)
        QgsMessageLog.logMessage(clean_msg, LOG_TAG, _MSG_INFO)
        self.lbl_status.setText(clean_msg)

    def log_warning(self, msg, show_popup=False):
        clean_msg = _sanitize_user_message(msg)
        QgsMessageLog.logMessage(clean_msg, LOG_TAG, _MSG_WARN)
        self.lbl_status.setText(f"⚠️ {clean_msg}")
        _get_iface().messageBar().pushMessage(LOG_TAG, clean_msg, level=_MSG_WARN, duration=6)
        if show_popup:
            QMessageBox.warning(self, "PDN Hydraulic Client — Notice", clean_msg)

    def log_error(self, msg, show_popup=True):
        clean_msg = _sanitize_user_message(msg)
        QgsMessageLog.logMessage(clean_msg, LOG_TAG, _MSG_CRIT)
        self.lbl_status.setText(f"❌ {clean_msg}")
        _get_iface().messageBar().pushMessage(LOG_TAG, clean_msg, level=_MSG_CRIT, duration=8)
        if show_popup:
            QMessageBox.warning(self, "PDN Hydraulic Client — Alert", clean_msg)

    def clear_highlight(self):
        try:
            canvas = _get_iface().mapCanvas()
            if canvas is not None:
                items = _get_session_canvas_items(canvas)
                items["highlight_line"].reset(_WKB_LINE_GEOM)
                items["highlight_line"].hide()
                items["highlight_poly"].reset(_WKB_POLY_GEOM)
                items["highlight_poly"].hide()
                items["hover_marker"].hide()
                items["snap_marker"].hide()
                items["rubber_band"].reset(_WKB_LINE_GEOM)
                items["rubber_band"].hide()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        self.highlight = None

    def closeEvent(self, event):
        self._is_closing = True
        try:
            self.clear_highlight()
            self.save_current_settings()
            self._perform_auto_save_to_disk(force_flush=True)
            self._perform_project_file_save(force_flush=True)
            self.deactivate_all_modifier_tools()
            with contextlib.suppress(Exception):
                QgsProject.instance().layerWillBeRemoved.disconnect(self._on_project_layer_will_be_removed)
            with contextlib.suppress(Exception):
                QgsProject.instance().readProject.disconnect(self._on_qgis_project_opened)
            with contextlib.suppress(Exception):
                QgsProject.instance().cleared.disconnect(self._on_qgis_project_cleared)
            if self.active_task is not None:
                if hasattr(self.active_task, "abort_network"):
                    self.active_task.abort_network()
                else:
                    self.active_task.cancel()
            for _bt in list(getattr(self, "_bg_tasks", [])):
                with contextlib.suppress(Exception):
                    if hasattr(_bt, "abort_network"):
                        _bt.abort_network()
                    else:
                        _bt.cancel()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().closeEvent(event)

    def close_panel_or_dock(self):
        """Closes the active sub-window if one is open, or hides the dock widget if on Home."""
        if self.stack.currentIndex() != self.PAGE_HOME_COMPACT:
            self.show_subwindow(self.PAGE_HOME_COMPACT, record_history=False)
        elif self.dock_widget is not None:
            self.dock_widget.close()
        else:
            self.close()

    def navigate_back(self):
        """Returns to the previous sub-window in the Left QDockWidget."""
        while self._nav_history and self._nav_history[-1] == self.stack.currentIndex():
            self._nav_history.pop()
        prev_page = self._nav_history.pop() if self._nav_history else self.PAGE_HOME_COMPACT
        self.show_subwindow(prev_page, record_history=False)

    def show_subwindow(self, page_idx: int, record_history: bool = True, restore_floating_dialog: bool = True):
        # If a floating QDialog is currently holding this page's widgets, restore it to the Left QDockWidget first!
        if restore_floating_dialog and self._active_popup_dialog is not None:
            try:
                self._active_popup_dialog.restore_and_close()
            except Exception:
                self._active_popup_dialog = None

        if self.dock_widget is not None:
            try:
                if not self.dock_widget.isVisible():
                    self.dock_widget.show()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        curr = self.stack.currentIndex()
        # Requirement (Tab 9): Moving to any other tab automatically turns off all Alignment Modifier tools!
        if curr == self.PAGE_ALIGNMENT_MODIFIER and page_idx != self.PAGE_ALIGNMENT_MODIFIER:
            self.deactivate_all_modifier_tools()
        elif page_idx != self.PAGE_ALIGNMENT_MODIFIER:
            self.deactivate_all_modifier_tools()

        if record_history and curr != page_idx:
            self._nav_history.append(curr)
        self.stack.setCurrentIndex(page_idx)
        # Sync the tool dropdown selector to reflect the active page
        page_to_combo_idx = {
            self.PAGE_ALIGN_AUDIT_INPUT: 0,
            self.PAGE_ALIGN_AUDIT_ISSUES: 0,
            self.PAGE_ALIGN_SPLIT_INPUT: 1,
            self.PAGE_ALIGN_SPLIT_ISSUES: 1,
            self.PAGE_HYDRAULIC_INPUTS: 2,
            self.PAGE_HYDRAULIC_LIMITS_LABELS: 3,
            self.PAGE_EXCEL_PASTE: 4,
            self.PAGE_ALIGNMENT_MODIFIER: 5,
            self.PAGE_CLICK_INSPECT_LABEL: 6,
        }
        if hasattr(self, "cmb_tool_selector") and self.cmb_tool_selector is not None and page_idx in page_to_combo_idx:
            try:
                self.cmb_tool_selector.blockSignals(True)
                self.cmb_tool_selector.setCurrentIndex(page_to_combo_idx[page_idx])
                self.cmb_tool_selector.blockSignals(False)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _make_subwindow_header(self, title_text: str, back_target_page: int = None, popout_page_idx: int = None):
        """Creates a compact header bar with Title, '⬅ Back', optional '🗗 Dialog', and '✖ Close' buttons."""
        hdr = QFrame()
        hdr.setStyleSheet("QFrame { background-color: #e3f2fd; border: 1px solid #90caf9; border-radius: 4px; padding: 2px; }")
        h_lay = QHBoxLayout(hdr)
        h_lay.setContentsMargins(4, 2, 4, 2)
        h_lay.setSpacing(4)

        lbl = QLabel(f"<b>{title_text}</b>")
        lbl.setStyleSheet("color: #0d47a1; font-size: 11px; border: none;")
        lbl.setWordWrap(True)
        h_lay.addWidget(lbl, stretch=1)

        btn_back = QPushButton("⬅ Back")
        btn_back.setToolTip("Go back to previous view")
        btn_back.setStyleSheet("background-color: #ffffff; color: #1565c0; font-weight: bold; padding: 2px 6px; font-size: 10px; border: 1px solid #1565c0; border-radius: 3px;")
        if back_target_page is not None:
            btn_back.clicked.connect(lambda: self.show_subwindow(back_target_page))
        else:
            btn_back.clicked.connect(self.navigate_back)
        h_lay.addWidget(btn_back)

        if popout_page_idx is not None:
            btn_pop = QPushButton("🗗 Dialog")
            btn_pop.setToolTip("Open this panel in a resizable, scrollable QDialog window")
            btn_pop.setStyleSheet("background-color: #ffffff; color: #2e7d32; font-weight: bold; padding: 2px 6px; font-size: 10px; border: 1px solid #2e7d32; border-radius: 3px;")
            btn_pop.clicked.connect(lambda: self.open_widget_in_qdialog(title_text, popout_page_idx))
            h_lay.addWidget(btn_pop)

        btn_cls = QPushButton("✖ Close")
        btn_cls.setToolTip("Close this sub-window")
        btn_cls.setStyleSheet("background-color: #c62828; color: #ffffff; font-weight: bold; padding: 2px 6px; font-size: 10px; border: none; border-radius: 3px;")
        btn_cls.clicked.connect(lambda: self.show_subwindow(self.PAGE_HOME_COMPACT, record_history=False))
        h_lay.addWidget(btn_cls)
        return hdr

    def open_widget_in_qdialog(self, title_text: str, page_idx: int):
        """
        Opens any input sub-window (including its QScrollArea) in a resizable, scrollable QDialog.
        When minimized or closed, automatically restores the QScrollArea and inner widget back into
        the Left QDockWidget and switches the Left QDockWidget to `page_idx`!
        """
        if self._active_popup_dialog is not None:
            try:
                self._active_popup_dialog.restore_and_close()
            except Exception:
                self._active_popup_dialog = None

        dock_entry = getattr(self, "_dock_page_containers", {}).get(page_idx)
        if not dock_entry:
            return
        scroll_w, inner_w, container_layout = dock_entry

        def _restore_to_dock(sw, iw):
            try:
                if isinstance(sw, QScrollArea) and iw is not None and sw.widget() is not iw:
                    sw.setWidget(iw)
                container_layout.addWidget(sw, stretch=1)
                if iw is not None:
                    iw.show()
                sw.show()
                if self.dock_widget is not None:
                    self.dock_widget.show()
                    self.dock_widget.raise_()
                self._active_popup_dialog = None
                self.show_subwindow(page_idx, record_history=False, restore_floating_dialog=False)
            except Exception:
                self._active_popup_dialog = None

        dlg = InputSubWindowDialog(title_text, scroll_w, inner_w, _restore_to_dock, _get_iface().mainWindow())
        self._active_popup_dialog = dlg
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def _register_background_task(self, task_obj):
        """Keeps a bounded Python reference to QgsTask objects so Python GC never destroys a task while C++ QgsTaskManager emits signals."""
        self._task_keepalive.append(task_obj)
        if len(self._task_keepalive) > 25:
            self._task_keepalive.pop(0)
        QgsApplication.taskManager().addTask(task_obj)

    def _on_async_perm_denied(self, err_msg: str):
        self.deactivate_all_modifier_tools()
        self.log_error(err_msg)

    def check_tool_permission_with_alert(self, action_type: str, force_refresh: bool = False, skip_bg_warmup: bool = False) -> bool:
        """
        Zero-Hang Permission Check on Main GUI Thread:
        Checks in-memory _SHEET_PERM_CACHE (< 0.01 ms, zero main-thread SSL/network calls!).
        If cache is cold, warms _SHEET_PERM_CACHE asynchronously on a background QgsTask while
        HydraulicCloudTask._run_impl() enforces the live Google Sheet permission before any cloud run.
        """
        uid = self.txt_user_id.text().strip()
        key = self.txt_api_key.text().strip()
        if not uid or not key:
            self.log_error("Please enter your User ID and Key / Password in the Login section.")
            return False

        cache_key = (uid.lower(), key)
        now = time.time()
        mod_cached = _SHEET_PERM_CACHE.get(cache_key)
        if (not force_refresh) and mod_cached and (now - mod_cached.get("ts", 0.0)) < 15.0:
            if not mod_cached.get("key_valid", True):
                self.log_error("Invalid User ID or Key / Password.")
                return False
            status_c = str(mod_cached.get("status", "Active")).strip()
            if status_c.lower() != "active":
                self.log_error(f"Membership for User '{uid}' is '{status_c}'.\n\n{IRRIPDN_PREMIUM_CONTACT_TEXT}")
                return False
            perms = mod_cached.get("permissions", {})
            if not perms.get(action_type, True):
                self.log_error(TOOL_DENIED_MESSAGE)
                return False
            return True

        # If caller is immediately launching a cloud task that authenticates directly, skip duplicate warmup hit
        if skip_bg_warmup:
            return True

        # Non-blocking permission check via background QgsTask (zero main-thread freeze)

        warmup_task = _PermissionWarmupTask(
            user_id=uid,
            api_key=key,
            action_type=action_type,
            device_id=self.device_id,
            on_denied=self._on_async_perm_denied
        )
        self._register_background_task(warmup_task)
        return True

    def _on_credentials_edited(self):
        _SHEET_PERM_CACHE.clear()
        self.save_current_settings()

    def set_action_buttons_enabled(self, enabled: bool):
        if hasattr(self, "btn_stop_process") and self.btn_stop_process is not None:
            self.btn_stop_process.setEnabled(not enabled)
        """Strict 1-to-1 click protection across all cloud action buttons."""
        self.btn_run.setEnabled(enabled)
        if _is_qgis_obj_alive(getattr(self, "btn_tab3_calc", None)):
            self.btn_tab3_calc.setEnabled(enabled)
        self.btn_pro_align.setEnabled(enabled)
        self.btn_free_align.setEnabled(enabled)
        if hasattr(self, "btn_paste_excel") and self.btn_paste_excel:
            self.btn_paste_excel.setEnabled(enabled)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(4)

        # ======================================================================
        # PINNED COMPACT TOP CONTROL PANEL (ALWAYS VISIBLE IN LEFT DOCK)
        # ======================================================================
        top_bar = QFrame()
        top_bar.setStyleSheet("QFrame { background-color: #e8f5e9; border: 1px solid #a5d6a7; border-radius: 5px; padding: 3px; }")
        top_vbox = QVBoxLayout(top_bar)
        top_vbox.setContentsMargins(4, 4, 4, 4)
        top_vbox.setSpacing(4)

        # Compact Login Row (User ID & Key)
        login_row = QHBoxLayout()
        login_row.setSpacing(4)
        self.txt_user_id = QLineEdit("")
        self.txt_user_id.setPlaceholderText("User ID")
        self.txt_user_id.setToolTip("Enter your assigned User ID")
        self.txt_api_key = QLineEdit("")
        self.txt_api_key.setEchoMode(_QLE_PASSWORD)
        self.txt_api_key.setPlaceholderText("Key / Password")
        self.txt_api_key.setToolTip("Enter your assigned Key / Password")
        self.txt_user_id.editingFinished.connect(self._on_credentials_edited)
        self.txt_api_key.editingFinished.connect(self._on_credentials_edited)
        login_row.addWidget(QLabel("<b>ID:</b>"))
        login_row.addWidget(self.txt_user_id, stretch=1)
        login_row.addWidget(QLabel("<b>Key:</b>"))
        login_row.addWidget(self.txt_api_key, stretch=1)
        top_vbox.addLayout(login_row)

        # Primary Action Buttons: 1) Calculate Hydraulics  2) Map Click Diameter Tool: OFF
        row1 = QHBoxLayout()
        row1.setSpacing(4)
        self.btn_run = QPushButton("Calculate Hydraulics")
        self.btn_run.setToolTip("Run hydraulic calculation and open Interactive Issue Finder in left panel")
        self.btn_run.setStyleSheet("background-color: #0F9D58; color: white; font-weight: bold; padding: 6px 8px; font-size: 11px; border-radius: 4px;")

        self.btn_map_tool = QPushButton("Map Click Diameter Tool: OFF")
        self.btn_map_tool.setCheckable(True)
        self.btn_map_tool.setToolTip("Click any pipe on the map to change its diameter and recalculate")
        self.btn_map_tool.setStyleSheet("background-color: #ffffff; color: #1b5e20; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #2e7d32; border-radius: 4px;")

        self.btn_node_shifter = QPushButton("Node Shifter: OFF")
        self.btn_node_shifter.setCheckable(True)
        self.btn_node_shifter.setToolTip(
            "Node, Bend & Valve Shifter (Snapping OFF to prevent node-on-node errors; valves slide along pipe only): "
            "Move any Outlet/Junction node (updates DEM elevation & connected pipe lengths), "
            "move intermediate pipe bends, or click '+' on a segment to add a new bend, then auto-recalculate!"
        )
        self.btn_node_shifter.setStyleSheet(
            "background-color: #ffffff; color: #0d47a1; font-weight: bold; padding: 6px 6px; "
            "font-size: 11px; border: 1px solid #1565c0; border-radius: 4px;"
        )

        self.btn_undo_shift = QPushButton("↩ Undo")
        self.btn_undo_shift.setEnabled(False)
        self.btn_undo_shift.setToolTip("Undo last Node / Bend Shift (Ctrl+Z)")
        self.btn_undo_shift.setStyleSheet(
            "QPushButton { background-color: #ffffff; color: #37474f; font-weight: bold; padding: 5px 5px; "
            "font-size: 10px; border: 1px solid #90a4ae; border-radius: 4px; }"
            "QPushButton:disabled { background-color: #eceff1; color: #b0bec5; border: 1px solid #cfd8dc; }"
        )

        self.btn_redo_shift = QPushButton("↪ Redo")
        self.btn_redo_shift.setEnabled(False)
        self.btn_redo_shift.setToolTip("Redo Node / Bend Shift (Ctrl+Y)")
        self.btn_redo_shift.setStyleSheet(
            "QPushButton { background-color: #ffffff; color: #37474f; font-weight: bold; padding: 5px 5px; "
            "font-size: 10px; border: 1px solid #90a4ae; border-radius: 4px; }"
            "QPushButton:disabled { background-color: #eceff1; color: #b0bec5; border: 1px solid #cfd8dc; }"
        )

        self.btn_stop_process = QPushButton("⏹ Stop")
        self.btn_stop_process.setEnabled(False)
        self.btn_stop_process.setToolTip("Immediately stop any running validation or calculation process")
        self.btn_stop_process.setStyleSheet(
            "QPushButton { background-color: #c62828; color: white; font-weight: bold; padding: 6px 8px; font-size: 11px; border-radius: 4px; }"
            "QPushButton:disabled { background-color: #eceff1; color: #b0bec5; border: 1px solid #cfd8dc; }"
        )
        self.btn_register_agree = QPushButton("Register / Terms")
        self.btn_register_agree.setToolTip("Register a new account (Email OTP) or review the User Agreement")
        self.btn_register_agree.setStyleSheet(
            "background-color: #ffffff; color: #1a237e; font-weight: bold; padding: 5px 6px; font-size: 10px; border: 1px solid #3949ab; border-radius: 4px;"
        )
        self.btn_customize_top_panel = QPushButton("Customize Top Panel")
        self.btn_customize_top_panel.setCheckable(True)
        self.btn_customize_top_panel.setToolTip(
            "Arrange QGIS top toolbars into a clean 2-row PDN workspace "
            "(Row 1: Selection, Digitizing, Advanced Digitizing; Row 2: Snapping, Attributes) "
            "and hide other toolbars. Click again to restore your previous toolbars."
        )
        self.btn_customize_top_panel.setStyleSheet(
            "QPushButton { background-color: #1565c0; color: white; font-weight: bold; padding: 6px 8px; font-size: 10px; border-radius: 4px; }"
            "QPushButton:checked { background-color: #00695c; color: white; border: 1px solid #004d40; }"
        )
        self._saved_qgis_toolbar_visibility = None
        row1.addWidget(self.btn_customize_top_panel, stretch=2)
        row1.addWidget(self.btn_stop_process, stretch=1)
        self.btn_logout_switch = QPushButton("Log Out")
        self.btn_logout_switch.setToolTip("Clear locally saved login credentials and switch account")
        self.btn_logout_switch.setStyleSheet("background-color: #ffffff; color: #546e7a; font-weight: bold; padding: 5px 6px; font-size: 10px; border: 1px solid #90a4ae; border-radius: 4px;")
        row1.addWidget(self.btn_register_agree, stretch=1)
        row1.addWidget(self.btn_logout_switch, stretch=1)
        top_vbox.addLayout(row1)

        # Compact 7-Item Dropdown Selector (Replaces top utility & individual tab buttons as per Tab 4 prompt)
        nav_row = QHBoxLayout()
        nav_row.setContentsMargins(0, 2, 0, 0)
        nav_row.setSpacing(4)
        lbl_tab_sel = QLabel("<b>Tab:</b>")
        lbl_tab_sel.setStyleSheet("color: #1b5e20; font-size: 11px; border: none;")
        self.cmb_tool_selector = QComboBox()
        self.cmb_tool_selector.setMinimumWidth(140)
        self.cmb_tool_selector.setSizePolicy(_QSP_EXPANDING, _QSP_FIXED)
        self.cmb_tool_selector.setStyleSheet(
            "QComboBox { background-color: #ffffff; color: #1a237e; font-weight: bold; padding: 4px 6px; "
            "border: 1px solid #283593; border-radius: 4px; font-size: 11px; }"
        )
        self.TOOL_DROPDOWN_ITEMS = [
            "1. Alignment Validation",
            "2. Alignment Validation (Split Pipes)",
            "3. Inputs",
            "4. Hydraulic Limits Notifier & Labels",
            "5. Excel Paste (Dia, Chak, BOQ)",
            "6. Alignment Modifier",
            "7. Click to Change Labels / View Results",
        ]
        for item_txt in self.TOOL_DROPDOWN_ITEMS:
            self.cmb_tool_selector.addItem(item_txt)

        nav_row.addWidget(lbl_tab_sel)
        nav_row.addWidget(self.cmb_tool_selector, stretch=1)
        top_vbox.addLayout(nav_row)

        self.lbl_status = QLabel("Ready. Select a tool from the dropdown or click Calculate Hydraulics.")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("font-size: 10px; font-weight: bold; color: #1b5e20; border: none;")
        top_vbox.addWidget(self.lbl_status)
        self.lbl_quota_badge = QLabel("")
        self.lbl_quota_badge.setVisible(False)
        self.lbl_quota_badge.setStyleSheet("font-size: 10px; font-weight: bold; color: #1a237e; background: #e8eaf6; padding: 2px 6px; border-radius: 3px;")
        top_vbox.addWidget(self.lbl_quota_badge)
        main_layout.addWidget(top_bar)

        # ======================================================================
        # STACKED SUB-WINDOWS INSIDE LEFT QDockWidget
        # ======================================================================
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack, stretch=1)

        self.lbl_irripdn_footer = QLabel(
            "<b>IrriPDN</b> — Contact for Premium Services: "
            "<b>Mob: 9172577696</b> | <b>irripdn@gmail.com</b> | vaishnavizende06@gmail.com"
        )
        self.lbl_irripdn_footer.setWordWrap(True)
        self.lbl_irripdn_footer.setTextInteractionFlags(getattr(Qt, "TextSelectableByMouse", getattr(getattr(Qt, "TextInteractionFlag", None), "TextSelectableByMouse", 1)))
        self.lbl_irripdn_footer.setStyleSheet(
            "font-size: 9px; color: #37474f; background: #f1f5f9; "
            "border-top: 1px solid #cbd5e1; padding: 3px 6px;"
        )
        main_layout.addWidget(self.lbl_irripdn_footer)

        # --- PAGE 0: COMPACT HOME VIEW ---
        page_home = QWidget()
        lay_home = QVBoxLayout(page_home)
        lay_home.setContentsMargins(4, 4, 4, 4)
        lbl_home_hint = QLabel(
            "<b>Compact Docked Mode Active</b><br><br>"
            "Use the <b>Tab</b> dropdown above to open:<br>"
            "• <b>1. Alignment Validation</b> or <b>2. Alignment Validation (Split Pipes)</b><br>"
            "• <b>3. Inputs</b> (Layers, DEM, Valves & Hazen-Williams parameters)<br>"
            "• <b>4. Hydraulic Limits Notifier & Labels</b> (Local limits check, styles & labels)<br>"
            "• <b>5. Excel Paste (Dia, Chak, BOQ)</b><br>"
            "• <b>6. Alignment Modifier</b> & <b>7. Click to Change Labels / View Results (with Copy to Excel)</b>"
        )
        lbl_home_hint.setWordWrap(True)
        lbl_home_hint.setStyleSheet("color: #37474f; font-size: 11px; background: #fafafa; border: 1px solid #cfd8dc; border-radius: 4px; padding: 8px;")
        lay_home.addWidget(lbl_home_hint)
        btn_home_open_issues = QPushButton("📊 Open Interactive Issue Finder")
        btn_home_open_issues.setStyleSheet("background-color: #0d47a1; color: white; font-weight: bold; padding: 5px; border-radius: 4px;")
        btn_home_open_issues.clicked.connect(lambda: self.show_subwindow(self.PAGE_HYDRAULIC_ISSUES))
        lay_home.addWidget(btn_home_open_issues)
        lay_home.addStretch(1)
        self.stack.addWidget(page_home)  # Index 0

        # --- PAGE 1: 1. ALIGNMENT VALIDATION (INPUTS) ---
        page_align_audit_in = QWidget()
        lay_a1 = QVBoxLayout(page_align_audit_in)
        lay_a1.setContentsMargins(2, 2, 2, 2)
        self.w_align_audit_body = QWidget()
        lay_a1_body = QVBoxLayout(self.w_align_audit_body)
        lay_a1_body.setContentsMargins(2, 2, 2, 2)

        grp_free = QGroupBox("Alignment Validation & Flow Reverser")
        form_free = QFormLayout(grp_free)
        self.cmb_free_pipes = QgsMapLayerComboBox()
        self.cmb_free_pipes.setFilters(_MLP_LINE)
        form_free.addRow("Pipes Line Layer:", self.cmb_free_pipes)

        self.cmb_free_sources = QgsMapLayerComboBox()
        self.cmb_free_sources.setFilters(_MLP_POINT)
        form_free.addRow("Source Points Layer:", self.cmb_free_sources)

        self.spn_free_snap = QDoubleSpinBox()
        self.spn_free_snap.setRange(0.01, 25.0)
        self.spn_free_snap.setValue(0.60)
        self.spn_free_snap.setSuffix(" m")
        form_free.addRow("Snap / Junction Tolerance:", self.spn_free_snap)

        self.spn_free_dangle = QDoubleSpinBox()
        self.spn_free_dangle.setRange(0.1, 50.0)
        self.spn_free_dangle.setValue(2.50)
        self.spn_free_dangle.setSuffix(" m")
        form_free.addRow("Max Overshoot Dangle Length:", self.spn_free_dangle)
        self.chk_free_ignore_x = QCheckBox("Ignore Crossed Pipes (X-Crossings)")
        self.chk_free_ignore_x.setChecked(False)
        self.chk_free_ignore_x.setToolTip("When checked, hides X-Crossing warning notifications during alignment validation and hydraulic calculations.")
        form_free.addRow("", self.chk_free_ignore_x)
        lay_a1_body.addWidget(grp_free)

        self.btn_free_align = QPushButton("🔍 Find Alignment Issues & Reverse Pipes to Flow Direction")
        self.btn_free_align.setStyleSheet("background:#1565C0; color:white; font-weight:bold; padding:7px; border-radius:4px;")
        lay_a1_body.addWidget(self.btn_free_align)
        lay_a1_body.addStretch(1)

        self.scroll_align_audit = QScrollArea()
        self.scroll_align_audit.setWidgetResizable(True)
        self.scroll_align_audit.setFrameShape(_QF_NO_FRAME)
        self.scroll_align_audit.setVerticalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_align_audit.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_align_audit.setWidget(self.w_align_audit_body)
        lay_a1.addWidget(self._make_subwindow_header("1. Alignment Validation", self.PAGE_HOME_COMPACT, self.PAGE_ALIGN_AUDIT_INPUT))
        lay_a1.addWidget(self.scroll_align_audit, stretch=1)
        self._dock_page_containers[self.PAGE_ALIGN_AUDIT_INPUT] = (self.scroll_align_audit, self.w_align_audit_body, lay_a1)
        self.stack.addWidget(page_align_audit_in)  # Index 1

        # --- PAGE 2: 1B. ALIGNMENT VALIDATION ISSUES NOTIFICATION WINDOW ---
        page_align_audit_iss = QWidget()
        lay_a1_iss = QVBoxLayout(page_align_audit_iss)
        lay_a1_iss.setContentsMargins(2, 2, 2, 2)
        lay_a1_iss.addWidget(self._make_subwindow_header("Alignment Validation — Issues Notification", self.PAGE_ALIGN_AUDIT_INPUT))
        self.lbl_free_summary = QLabel("Click any row below to pan, zoom & highlight on map:")
        self.lbl_free_summary.setWordWrap(True)
        self.lbl_free_summary.setStyleSheet("font-weight:bold; color:#333; font-size: 11px;")
        lay_a1_iss.addWidget(self.lbl_free_summary)
        self.lst_free_issues = QListWidget()
        self.lst_free_issues.setFont(QFont("Consolas", 9))
        self.lst_free_issues.itemClicked.connect(self.highlight_notification_item)
        lay_a1_iss.addWidget(self.lst_free_issues, stretch=1)
        self.stack.addWidget(page_align_audit_iss)  # Index 2

        # --- PAGE 3: 2. ALIGNMENT VALIDATION (SPLIT PIPES) (INPUTS) ---
        page_align_split_in = QWidget()
        lay_a2 = QVBoxLayout(page_align_split_in)
        lay_a2.setContentsMargins(2, 2, 2, 2)
        self.w_align_split_body = QWidget()
        lay_a2_body = QVBoxLayout(self.w_align_split_body)
        lay_a2_body.setContentsMargins(2, 2, 2, 2)

        grp_pro = QGroupBox("Alignment Validation with Splitting Pipes")
        form_pro = QFormLayout(grp_pro)
        self.cmb_pro_pipes = QgsMapLayerComboBox()
        self.cmb_pro_pipes.setFilters(_MLP_LINE)
        form_pro.addRow("Pipes Line Layer:", self.cmb_pro_pipes)

        self.cmb_pro_sources = QgsMapLayerComboBox()
        self.cmb_pro_sources.setFilters(_MLP_POINT)
        form_pro.addRow("Source Points Layer:", self.cmb_pro_sources)

        self.spn_pro_snap = QDoubleSpinBox()
        self.spn_pro_snap.setRange(0.01, 25.0)
        self.spn_pro_snap.setValue(0.60)
        self.spn_pro_snap.setSuffix(" m")
        form_pro.addRow("Snap & Junction Split Tolerance:", self.spn_pro_snap)

        self.spn_pro_dangle = QDoubleSpinBox()
        self.spn_pro_dangle.setRange(0.1, 50.0)
        self.spn_pro_dangle.setValue(2.50)
        self.spn_pro_dangle.setSuffix(" m")
        form_pro.addRow("Max Overshoot Dangle Length:", self.spn_pro_dangle)
        self.chk_pro_ignore_x = QCheckBox("Ignore Crossed Pipes (X-Crossings)")
        self.chk_pro_ignore_x.setChecked(False)
        self.chk_pro_ignore_x.setToolTip("When checked, hides X-Crossing warning notifications during alignment validation and hydraulic calculations.")
        form_pro.addRow("", self.chk_pro_ignore_x)
        lay_a2_body.addWidget(grp_pro)

        self.btn_pro_align = QPushButton("✂️ Split Junctions, Reverse Flow & Find Alignment Issues")
        self.btn_pro_align.setStyleSheet("background:#1565C0; color:white; font-weight:bold; padding:7px; border-radius:4px;")
        lay_a2_body.addWidget(self.btn_pro_align)
        lay_a2_body.addStretch(1)

        self.scroll_align_split = QScrollArea()
        self.scroll_align_split.setWidgetResizable(True)
        self.scroll_align_split.setFrameShape(_QF_NO_FRAME)
        self.scroll_align_split.setVerticalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_align_split.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_align_split.setWidget(self.w_align_split_body)
        lay_a2.addWidget(self._make_subwindow_header("2. Alignment Validation (Split Pipes)", self.PAGE_HOME_COMPACT, self.PAGE_ALIGN_SPLIT_INPUT))
        lay_a2.addWidget(self.scroll_align_split, stretch=1)
        self._dock_page_containers[self.PAGE_ALIGN_SPLIT_INPUT] = (self.scroll_align_split, self.w_align_split_body, lay_a2)
        self.stack.addWidget(page_align_split_in)  # Index 3

        # --- PAGE 4: 2B. ALIGNMENT VALIDATION (SPLIT PIPES) ISSUES NOTIFICATION WINDOW ---
        page_align_split_iss = QWidget()
        lay_a2_iss = QVBoxLayout(page_align_split_iss)
        lay_a2_iss.setContentsMargins(2, 2, 2, 2)
        lay_a2_iss.addWidget(self._make_subwindow_header("Alignment (Split Pipes) — Issues Notification", self.PAGE_ALIGN_SPLIT_INPUT))
        self.lbl_pro_summary = QLabel("Click any row below to pan, zoom & highlight on map:")
        self.lbl_pro_summary.setWordWrap(True)
        self.lbl_pro_summary.setStyleSheet("font-weight:bold; color:#333; font-size: 11px;")
        lay_a2_iss.addWidget(self.lbl_pro_summary)
        self.lst_pro_issues = QListWidget()
        self.lst_pro_issues.setFont(QFont("Consolas", 9))
        self.lst_pro_issues.itemClicked.connect(self.highlight_notification_item)
        lay_a2_iss.addWidget(self.lst_pro_issues, stretch=1)
        self.stack.addWidget(page_align_split_iss)  # Index 4

        # --- PAGE 5: 3. INPUTS (GROUPS 1, 2 & PART OF 3 UP TO MODIFIED HAZEN-WILLIAMS) ---
        page_hyd_in = QWidget()
        lay_h_outer = QVBoxLayout(page_hyd_in)
        lay_h_outer.setContentsMargins(2, 2, 2, 2)

        self.scroll_hyd = QScrollArea()
        self.scroll_hyd.setWidgetResizable(True)
        self.scroll_hyd.setFrameShape(_QF_NO_FRAME)
        self.scroll_hyd.setVerticalScrollBarPolicy(_SB_ALWAYS_ON)
        self.scroll_hyd.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.w_hyd_inputs_body = QWidget()
        self.w_hyd_inputs_body.setMinimumWidth(200)
        self.w_hyd_inputs_body.setSizePolicy(_QSP_EXPANDING, _QSP_MIN_EXP)
        lay1 = QVBoxLayout(self.w_hyd_inputs_body)
        lay1.setContentsMargins(2, 2, 2, 2)
        lay1.setSpacing(5)

        reset_bar = QHBoxLayout()
        self.btn_reset = QPushButton("🔄 Reset Defaults")
        self.btn_reset.setStyleSheet("background-color: #f57c00; color: white; font-weight: bold; padding: 5px 10px; border-radius: 4px;")
        reset_bar.addWidget(self.btn_reset)
        reset_bar.addStretch(1)
        lay1.addLayout(reset_bar)

        grp_mode = QGroupBox("1. Output Mode & Default Diameter")
        mode_lay = QVBoxLayout(grp_mode)
        self.rad_modify = QRadioButton("Modify Selected Pipe Layer In-Place (Single Layer)")
        self.rad_new_layer = QRadioButton("Create New Unified Pipe Layer in Group")
        self.rad_modify.setChecked(False)
        self.rad_new_layer.setChecked(True)
        mode_lay.addWidget(self.rad_modify)
        mode_lay.addWidget(self.rad_new_layer)

        dia_ctrl_row = QHBoxLayout()
        self.spn_default_dia = QDoubleSpinBox()
        self.spn_default_dia.setRange(20.0, 3000.0)
        self.spn_default_dia.setDecimals(1)
        self.spn_default_dia.setValue(200.0)
        self.spn_default_dia.setSuffix(" mm")
        self.chk_reset_dia = QCheckBox("Force reset all to Default")
        dia_ctrl_row.addWidget(QLabel("Default ID:"))
        dia_ctrl_row.addWidget(self.spn_default_dia)
        dia_ctrl_row.addWidget(self.chk_reset_dia)
        mode_lay.addLayout(dia_ctrl_row)
        lay1.addWidget(grp_mode)

        grp_layers = QGroupBox("2. Spatial Layers & Local DEM")
        form_l = QFormLayout(grp_layers)

        self.cmb_pipes = QgsMapLayerComboBox()
        self.cmb_pipes.setFilters(_MLP_LINE)
        form_l.addRow("Pipe Alignment Layer:", self.cmb_pipes)

        self.cmb_pipe_id = QgsFieldComboBox()
        self.cmb_pipe_id.setAllowEmptyFieldName(True)
        form_l.addRow("Pipe Label/ID Field:", self.cmb_pipe_id)

        self.cmb_pipe_dia_field = QgsFieldComboBox()
        self.cmb_pipe_dia_field.setAllowEmptyFieldName(True)
        form_l.addRow("Existing Diameter Field:", self.cmb_pipe_dia_field)

        # Pipe Start/Stop Elev Field selectors removed from visible UI (kept hidden/empty for safe internal fallback)
        self.cmb_elev_start = QgsFieldComboBox(self)
        self.cmb_elev_start.setAllowEmptyFieldName(True)
        self.cmb_elev_start.setVisible(False)
        self.cmb_elev_end = QgsFieldComboBox(self)
        self.cmb_elev_end.setAllowEmptyFieldName(True)
        self.cmb_elev_end.setVisible(False)

        self.cmb_dem = QgsMapLayerComboBox()
        self.cmb_dem.setFilters(_MLP_RASTER)
        self.cmb_dem.setAllowEmptyLayer(True)
        self.cmb_dem.setLayer(None)
        form_l.addRow("Local DEM Raster:", self.cmb_dem)

        self.cmb_sources = QgsMapLayerComboBox()
        self.cmb_sources.setFilters(_MLP_POINT)
        form_l.addRow("Source Points Layer:", self.cmb_sources)

        self.cmb_source_hgl = QgsFieldComboBox()
        self.cmb_source_hgl.setAllowEmptyFieldName(True)
        form_l.addRow("Source Starting HGL Field:", self.cmb_source_hgl)

        self.cmb_chaks = QgsMapLayerComboBox()
        self.cmb_chaks.setFilters(_MLP_POLY)
        form_l.addRow("Chak Polygons Layer:", self.cmb_chaks)

        self.cmb_chak_id = QgsFieldComboBox()
        self.cmb_chak_id.setAllowEmptyFieldName(True)
        form_l.addRow("Chak Name/ID Field:", self.cmb_chak_id)

        self.cmb_chak_area = QgsFieldComboBox()
        self.cmb_chak_area.setAllowEmptyFieldName(True)
        form_l.addRow("Chak Area Attribute (Ha):", self.cmb_chak_area)

        self.cmb_valves = QgsMapLayerComboBox(self)
        self.cmb_valves.setFilters(_MLP_POINT)
        self.cmb_valves.setAllowEmptyLayer(True)
        self.cmb_valves.setLayer(None)
        self.cmb_valves.setVisible(False)
        self.cmb_valve_type = QgsFieldComboBox(self)
        self.cmb_valve_type.setAllowEmptyFieldName(True)
        self.cmb_valve_type.setVisible(False)
        self.cmb_valve_setting = QgsFieldComboBox(self)
        self.cmb_valve_setting.setAllowEmptyFieldName(True)
        self.cmb_valve_setting.setVisible(False)
        lay1.addWidget(grp_layers)

        self.cmb_pipes.layerChanged.connect(self.on_pipe_layer_changed)
        self.cmb_sources.layerChanged.connect(self.cmb_source_hgl.setLayer)
        self.cmb_chaks.layerChanged.connect(self.on_chak_layer_changed)
        self.cmb_valves.layerChanged.connect(self.on_valve_layer_changed)

        if self.cmb_pipes.currentLayer():
            self.on_pipe_layer_changed(self.cmb_pipes.currentLayer())
        if self.cmb_sources.currentLayer():
            self.cmb_source_hgl.setLayer(self.cmb_sources.currentLayer())
        if self.cmb_chaks.currentLayer():
            self.on_chak_layer_changed(self.cmb_chaks.currentLayer())
        if self.cmb_valves.currentLayer():
            self.on_valve_layer_changed(self.cmb_valves.currentLayer())

        grp_hyd = QGroupBox("3. Hydraulic Parameters (Modified Hazen-Williams)")
        form_h = QFormLayout(grp_hyd)

        self.txt_duty = QLineEdit("0.52")
        self.txt_duty.setValidator(QDoubleValidator(0.0, 1000.0, 10, self))
        self.chk_round_7_8 = QCheckBox("Round 7–8 L/s to 8.0 L/s")
        self.chk_round_7_8.setChecked(False)
        duty_row = QHBoxLayout()
        duty_row.addWidget(self.txt_duty)
        duty_row.addWidget(self.chk_round_7_8)
        form_h.addRow("Duty (L/s/ha):", duty_row)

        self.spn_minor_loss = QDoubleSpinBox()
        self.spn_minor_loss.setRange(0.0, 100.0)
        self.spn_minor_loss.setDecimals(2)
        self.spn_minor_loss.setValue(10.0)
        self.spn_minor_loss.setSuffix(" %")
        form_h.addRow("Minor Losses (%):", self.spn_minor_loss)

        self.spn_default_cr = QDoubleSpinBox()
        self.spn_default_cr.setRange(0.40, 1.50)
        self.spn_default_cr.setDecimals(4)
        self.spn_default_cr.setValue(1.0000)
        form_h.addRow("Modified Hazen-Williams Cr:", self.spn_default_cr)
        lay1.addWidget(grp_hyd)

        self.btn_tab3_calc = QPushButton("Calculate Hydraulics")
        self.btn_tab3_calc.setToolTip("Run hydraulic calculation and open Interactive Issue Finder in left panel")
        self.btn_tab3_calc.setStyleSheet(
            "background-color: #0F9D58; color: white; font-weight: bold; padding: 7px 10px; font-size: 11px; border-radius: 4px; margin-top: 4px;"
        )
        lay1.addWidget(self.btn_tab3_calc)
        lay1.addStretch(1)

        # Internal tolerance spinboxes synced with Alignment Validation (removed from visible 3. Inputs UI as requested)
        self.spn_node_snap = self.spn_pro_snap
        self.spn_dangle_tol = self.spn_pro_dangle

        self.scroll_hyd.setWidget(self.w_hyd_inputs_body)
        lay_h_outer.addWidget(self._make_subwindow_header("3. Inputs", self.PAGE_HOME_COMPACT, self.PAGE_HYDRAULIC_INPUTS))
        lay_h_outer.addWidget(self.scroll_hyd, stretch=1)
        self._dock_page_containers[self.PAGE_HYDRAULIC_INPUTS] = (self.scroll_hyd, self.w_hyd_inputs_body, lay_h_outer)
        self.stack.addWidget(page_hyd_in)  # Index 5

        # --- PAGE 6: 5. EXCEL PASTE (DIA, CHAK, VALVES BOQ) ---
        page_excel = QWidget()
        lay2_outer = QVBoxLayout(page_excel)
        lay2_outer.setContentsMargins(2, 2, 2, 2)
        self.w_excel_body = QWidget()
        lay2 = QVBoxLayout(self.w_excel_body)
        lay2.setContentsMargins(2, 2, 2, 2)
        splitter = QSplitter(_QT_VERTICAL)

        w_pdia = QWidget()
        l_pdia = QVBoxLayout(w_pdia)
        l_pdia.setContentsMargins(0, 0, 0, 0)
        l_pdia.addWidget(QLabel("<b>1. Paste Pipe Diameters from Excel (`P-1   315.0` or 6-Column Table)</b>:"))
        self.txt_excel_pipes = PlainPasteTextEdit()
        self.txt_excel_pipes.setPlaceholderText("Example:\nP_1\t315.0\nP_2\t250.0")
        self.txt_excel_pipes.setMinimumHeight(65)
        l_pdia.addWidget(self.txt_excel_pipes)
        splitter.addWidget(w_pdia)

        w_chak = QWidget()
        l_chak = QVBoxLayout(w_chak)
        l_chak.setContentsMargins(0, 0, 0, 0)
        l_chak.addWidget(QLabel("<b>2. Optional Chak Field Area (Ha) Paste Box</b> (Overrides polygon area):"))
        self.txt_chaks = PlainPasteTextEdit()
        self.txt_chaks.setPlaceholderText("Example:\nChak_1\t14.25\nChak_2\t9.80")
        self.txt_chaks.setMinimumHeight(60)
        l_chak.addWidget(self.txt_chaks)
        splitter.addWidget(w_chak)

        w_valves = QWidget(self)
        self._w_valves_hidden = w_valves
        l_valves = QVBoxLayout(w_valves)
        l_valves.setContentsMargins(0, 0, 0, 0)
        l_valves.addWidget(QLabel(
            "<b>3. Optional Control Valves (`PRV`, `TCV`, `HGL_CAP`, `OPEN`, `CLOSED`)</b>:"
        ))
        self.txt_valves = PlainPasteTextEdit()
        self.txt_valves.setPlaceholderText(
            "Examples (Pipe_or_Node   Valve_Type   Setting):\n"
            "P_12\tPRV\t25.0       # Pressure Reducing Valve (caps downstream pressure at 25.0 m)\n"
            "P_18\tTCV\t3.0        # Throttle / Check Valve (causes fixed 3.0 m head loss drop)\n"
            "J-4\tHGL_CAP\t245.0  # HGL Cap Valve (caps downstream HGL at 245.0 m MSL)\n"
            "P_30\tCLOSED\t0       # Closed / Isolation Valve (shuts off pipe flow = 0 L/s)"
        )
        self.txt_valves.setMinimumHeight(85)
        l_valves.addWidget(self.txt_valves)
        w_valves.setVisible(False)

        w_boq = QWidget()
        l_boq = QVBoxLayout(w_boq)
        l_boq.setContentsMargins(0, 0, 0, 0)
        l_boq.addWidget(QLabel("<b>3. Pipe Diameter Catalog (Dropdown & Map Click Tool)</b>:"))
        self.txt_boq = PlainPasteTextEdit()
        self.txt_boq.setPlainText(
            "HDPE 90/4\t81.8\t1.0\nHDPE 110/4\t100.0\t1.0\nHDPE 125/4\t116.9\t1.0\n"
            "HDPE 140/4\t130.9\t1.0\nHDPE 160/4\t149.6\t1.0\nHDPE 180/4\t168.3\t1.0\n"
            "HDPE 200/4\t187.1\t1.0\nDEFAULT 200mm\t200.0\t1.0\nHDPE 225/4\t210.4\t1.0\n"
            "HDPE 250/4\t233.9\t1.0\nHDPE 280/4\t262.0\t1.0\nHDPE 315/4\t294.7\t1.0\n"
            "HDPE 355/4\t332.2\t1.0\nHDPE 400/4\t374.3\t1.0\nHDPE 450/4\t421.1\t1.0\n"
            "HDPE 500/4\t468.0\t1.0\nHDPE 560/4\t524.2\t1.0\nHDPE 630/4\t589.8\t1.0\n"
            "HDPE 710/4\t664.5\t1.0\nHDPE 800/4\t748.9\t1.0\nPCCP 900/4\t900.0\t1.0\n"
            "PCCP 1000/4\t1000.0\t1.0\nPCCP 1100/4\t1100.0\t1.0\nPCCP 1200/4\t1200.0\t1.0"
        )
        l_boq.addWidget(self.txt_boq)
        splitter.addWidget(w_boq)

        lay2.addWidget(splitter)
        self.btn_paste_excel = QPushButton("📋 Calculate with Excel Paste")
        self.btn_paste_excel.setStyleSheet("background-color: #e65100; color: white; font-weight: bold; padding: 6px 10px; font-size: 11px; border-radius: 4px;")
        lay2.addWidget(self.btn_paste_excel)

        self.scroll_excel = QScrollArea()
        self.scroll_excel.setWidgetResizable(True)
        self.scroll_excel.setFrameShape(_QF_NO_FRAME)
        self.scroll_excel.setVerticalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_excel.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_excel.setWidget(self.w_excel_body)
        lay2_outer.addWidget(self._make_subwindow_header("5. Excel Paste (Dia, Chak, BOQ)", self.PAGE_HOME_COMPACT, self.PAGE_EXCEL_PASTE))
        lay2_outer.addWidget(self.scroll_excel, stretch=1)
        self._dock_page_containers[self.PAGE_EXCEL_PASTE] = (self.scroll_excel, self.w_excel_body, lay2_outer)
        self.stack.addWidget(page_excel)  # Index 6

        # --- PAGE 7: INTERACTIVE ISSUE FINDER & POST-RUN VIOLATION NOTIFICATIONS ---
        page_hyd_issues = QWidget()
        lay_notif = QVBoxLayout(page_hyd_issues)
        lay_notif.setContentsMargins(2, 2, 2, 2)
        lay_notif.addWidget(self._make_subwindow_header("Interactive Issue Finder & Summary", self.PAGE_HYDRAULIC_LIMITS_LABELS))
        self.lbl_hyd_summary = QLabel("Click 'Calculate Hydraulics' or 'Check Hydraulic Limits' to view global Min/Max Velocity & Pressure and interactive violation alerts.")
        self.lbl_hyd_summary.setWordWrap(True)
        self.lbl_hyd_summary.setStyleSheet("font-weight: bold; color: #0d47a1; font-size: 11px;")
        lay_notif.addWidget(self.lbl_hyd_summary)
        self.lst_notifications = QListWidget()
        self.lst_notifications.setFont(QFont("Consolas", 9))
        self.lst_notifications.itemClicked.connect(self.highlight_notification_item)
        lay_notif.addWidget(self.lst_notifications, stretch=1)
        self.stack.addWidget(page_hyd_issues)  # Index 7

        # --- PAGE 8: 4. HYDRAULIC LIMITS NOTIFIER & LABELS ---
        page_limits_lbl = QWidget()
        lay_ll_outer = QVBoxLayout(page_limits_lbl)
        lay_ll_outer.setContentsMargins(2, 2, 2, 2)

        self.scroll_limits_labels = QScrollArea()
        self.scroll_limits_labels.setWidgetResizable(True)
        self.scroll_limits_labels.setFrameShape(_QF_NO_FRAME)
        self.scroll_limits_labels.setVerticalScrollBarPolicy(_SB_ALWAYS_ON)
        self.scroll_limits_labels.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.w_limits_labels_body = QWidget()
        self.w_limits_labels_body.setMinimumWidth(200)
        self.w_limits_labels_body.setSizePolicy(_QSP_EXPANDING, _QSP_MIN_EXP)
        lay_ll = QVBoxLayout(self.w_limits_labels_body)
        lay_ll.setContentsMargins(2, 2, 2, 2)
        lay_ll.setSpacing(5)

        grp_limits = QGroupBox("1. Hydraulic Limits (Pressure & Velocity)")
        form_lim = QFormLayout(grp_limits)

        lim_junc_press_row = QHBoxLayout()
        self.spn_min_junc_press = QDoubleSpinBox()
        self.spn_min_junc_press.setRange(-100.0, 500.0)
        self.spn_min_junc_press.setDecimals(2)
        self.spn_min_junc_press.setValue(-0.50)
        self.spn_min_junc_press.setSuffix(" m")
        self.spn_max_junc_press = QDoubleSpinBox()
        self.spn_max_junc_press.setRange(-50.0, 1000.0)
        self.spn_max_junc_press.setDecimals(2)
        self.spn_max_junc_press.setValue(7.00)
        self.spn_max_junc_press.setSuffix(" m")
        lim_junc_press_row.addWidget(QLabel("Min:"))
        lim_junc_press_row.addWidget(self.spn_min_junc_press)
        lim_junc_press_row.addWidget(QLabel("Max:"))
        lim_junc_press_row.addWidget(self.spn_max_junc_press)
        form_lim.addRow("Junction Pressure Range:", lim_junc_press_row)

        lim_outlet_press_row = QHBoxLayout()
        self.spn_min_outlet_press = QDoubleSpinBox()
        self.spn_min_outlet_press.setRange(-100.0, 500.0)
        self.spn_min_outlet_press.setDecimals(2)
        self.spn_min_outlet_press.setValue(0.60)
        self.spn_min_outlet_press.setSuffix(" m")
        self.spn_max_outlet_press = QDoubleSpinBox()
        self.spn_max_outlet_press.setRange(-50.0, 1000.0)
        self.spn_max_outlet_press.setDecimals(2)
        self.spn_max_outlet_press.setValue(8.00)
        self.spn_max_outlet_press.setSuffix(" m")
        lim_outlet_press_row.addWidget(QLabel("Min:"))
        lim_outlet_press_row.addWidget(self.spn_min_outlet_press)
        lim_outlet_press_row.addWidget(QLabel("Max:"))
        lim_outlet_press_row.addWidget(self.spn_max_outlet_press)
        form_lim.addRow("Outlet Pressure Range:", lim_outlet_press_row)

        self.spn_min_press = self.spn_min_junc_press
        self.spn_max_press = self.spn_max_junc_press

        lim_vel_row = QHBoxLayout()
        self.spn_min_vel = QDoubleSpinBox()
        self.spn_min_vel.setRange(0.01, 20.0)
        self.spn_min_vel.setDecimals(2)
        self.spn_min_vel.setValue(0.60)
        self.spn_min_vel.setSuffix(" m/s")
        self.spn_max_vel = QDoubleSpinBox()
        self.spn_max_vel.setRange(0.10, 30.0)
        self.spn_max_vel.setDecimals(2)
        self.spn_max_vel.setValue(1.50)
        self.spn_max_vel.setSuffix(" m/s")
        lim_vel_row.addWidget(QLabel("Min:"))
        lim_vel_row.addWidget(self.spn_min_vel)
        lim_vel_row.addWidget(QLabel("Max:"))
        lim_vel_row.addWidget(self.spn_max_vel)
        form_lim.addRow("Pipe Velocity Range:", lim_vel_row)
        lay_ll.addWidget(grp_limits)

        # Local check & apply button (Zero cloud requests!)
        self.btn_check_limits_local = QPushButton("🔍 Check Hydraulic Limits, Apply Styles & Labels")
        self.btn_check_limits_local.setToolTip("Locally check velocity/pressure limits, update grouped layer styles & labels, and show violations in Interactive Issue Finder without any cloud request")
        self.btn_check_limits_local.setStyleSheet("background-color: #1565c0; color: white; font-weight: bold; padding: 7px 10px; font-size: 11px; border-radius: 4px;")
        lay_ll.addWidget(self.btn_check_limits_local)

        grp_lbl = QGroupBox("2. Unified Single-Layer Pipe, Junction & Outlet Labels")
        lay_lbl = QVBoxLayout(grp_lbl)

        scale_row = QHBoxLayout()
        self.chk_scale_vis = QCheckBox("Scale-based visibility")
        self.chk_scale_vis.setChecked(True)
        self.spn_label_scale = QDoubleSpinBox()
        self.spn_label_scale.setRange(100.0, 10000000.0)
        self.spn_label_scale.setDecimals(0)
        self.spn_label_scale.setSingleStep(1000.0)
        self.spn_label_scale.setValue(15000.0)
        self.spn_label_scale.setPrefix("1 : ")
        scale_row.addWidget(self.chk_scale_vis)
        scale_row.addWidget(self.spn_label_scale)
        lay_lbl.addLayout(scale_row)

        font_row = QHBoxLayout()
        self.spn_pipe_font = QDoubleSpinBox()
        self.spn_pipe_font.setRange(4.0, 24.0)
        self.spn_pipe_font.setDecimals(1)
        self.spn_pipe_font.setValue(8.0)
        self.spn_outlet_font = QDoubleSpinBox()
        self.spn_outlet_font.setRange(4.0, 24.0)
        self.spn_outlet_font.setDecimals(1)
        self.spn_outlet_font.setValue(8.5)
        font_row.addWidget(QLabel("Pipe Font:"))
        font_row.addWidget(self.spn_pipe_font)
        font_row.addWidget(QLabel("Node/Outlet Font:"))
        font_row.addWidget(self.spn_outlet_font)
        lay_lbl.addLayout(font_row)

        p_chk_grid = QGridLayout()
        self.chk_pl_name = QCheckBox("Pipe Name"); self.chk_pl_name.setChecked(True)
        self.chk_pl_len = QCheckBox("Length"); self.chk_pl_len.setChecked(True)
        self.chk_pl_flow = QCheckBox("Flow (Q)"); self.chk_pl_flow.setChecked(True)
        self.chk_pl_dia = QCheckBox("Dia (D)"); self.chk_pl_dia.setChecked(True)
        self.chk_pl_vel = QCheckBox("Vel (V)"); self.chk_pl_vel.setChecked(True)
        self.chk_pl_hl = QCheckBox("Headloss"); self.chk_pl_hl.setChecked(False)
        self.chk_vl_details = QCheckBox("Valve Details"); self.chk_vl_details.setChecked(True)
        for idx_w, w in enumerate((self.chk_pl_name, self.chk_pl_len, self.chk_pl_flow, self.chk_pl_dia, self.chk_pl_vel, self.chk_pl_hl, self.chk_vl_details)):
            p_chk_grid.addWidget(w, idx_w // 3, idx_w % 3)
        lay_lbl.addWidget(QLabel("<b>Pipe Body Center Labels:</b>"))
        lay_lbl.addLayout(p_chk_grid)

        o_chk_grid = QGridLayout()
        self.chk_ol_name = QCheckBox("Node/Chak ID"); self.chk_ol_name.setChecked(True)
        self.chk_ol_area = QCheckBox("Area (Ha)"); self.chk_ol_area.setChecked(True)
        self.chk_ol_flow = QCheckBox("Demand (Q)"); self.chk_ol_flow.setChecked(True)
        self.chk_ol_elev = QCheckBox("Elev (Z)"); self.chk_ol_elev.setChecked(False)
        self.chk_ol_hgl = QCheckBox("HGL (m)"); self.chk_ol_hgl.setChecked(True)
        self.chk_ol_press = QCheckBox("Pressure (m)"); self.chk_ol_press.setChecked(True)
        self.chk_jl_show = QCheckBox("Show Junction Labels at Pipe Ends"); self.chk_jl_show.setChecked(True)
        for idx_w, w in enumerate((self.chk_ol_name, self.chk_ol_area, self.chk_ol_flow, self.chk_ol_elev, self.chk_ol_hgl, self.chk_ol_press)):
            o_chk_grid.addWidget(w, idx_w // 3, idx_w % 3)
        lay_lbl.addWidget(QLabel("<b>Pipe End-Vertex Labels (Outlets & Junctions):</b>"))
        lay_lbl.addLayout(o_chk_grid)
        lay_lbl.addWidget(self.chk_jl_show)

        self.btn_refresh_labels = QPushButton("🏷️ Apply Label")
        self.btn_refresh_labels.setToolTip("Apply label visibility and font changes locally without hitting cloud")
        self.btn_refresh_labels.setStyleSheet("background-color: #5f6368; color: white; font-weight: bold; padding: 5px 8px; font-size: 11px; border-radius: 4px;")
        lay_lbl.addWidget(self.btn_refresh_labels)
        lay_ll.addWidget(grp_lbl)
        lay_ll.addStretch(1)

        self.scroll_limits_labels.setWidget(self.w_limits_labels_body)
        lay_ll_outer.addWidget(self._make_subwindow_header("4. Hydraulic Limits Notifier & Labels", self.PAGE_HOME_COMPACT, self.PAGE_HYDRAULIC_LIMITS_LABELS))
        lay_ll_outer.addWidget(self.scroll_limits_labels, stretch=1)
        self._dock_page_containers[self.PAGE_HYDRAULIC_LIMITS_LABELS] = (self.scroll_limits_labels, self.w_limits_labels_body, lay_ll_outer)
        self.stack.addWidget(page_limits_lbl)  # Index 8

        # --- PAGE 9: 8. ALIGNMENT MODIFIER (MAP CLICK DIA, NODE SHIFTER, RECONNECT, ADD/REMOVE JUNCTION, DRAW/REMOVE PIPE) ---
        page_align_mod = QWidget()
        lay_am_outer = QVBoxLayout(page_align_mod)
        lay_am_outer.setContentsMargins(2, 2, 2, 2)

        self.scroll_align_mod = QScrollArea()
        self.scroll_align_mod.setWidgetResizable(True)
        self.scroll_align_mod.setFrameShape(_QF_NO_FRAME)
        self.scroll_align_mod.setVerticalScrollBarPolicy(_SB_AS_NEEDED)
        self.scroll_align_mod.setHorizontalScrollBarPolicy(_SB_AS_NEEDED)
        self.w_align_mod_body = QWidget()
        lay_am = QVBoxLayout(self.w_align_mod_body)
        lay_am.setContentsMargins(2, 2, 2, 2)
        lay_am.setSpacing(5)

        # Undo / Redo Bar (Ctrl+Z / Ctrl+Y)
        ur_row = QHBoxLayout()
        ur_row.setSpacing(4)
        self.btn_undo_shift.setText("↩ Undo (Ctrl+Z)")
        self.btn_redo_shift.setText("↪ Redo (Ctrl+Y)")
        ur_row.addWidget(self.btn_undo_shift, stretch=1)
        ur_row.addWidget(self.btn_redo_shift, stretch=1)
        lay_am.addLayout(ur_row)

        # Group 1: Interactive Diameter & Vertex Tools (moved from Top Bar into Alignment Modifier)
        grp_am_existing = QGroupBox("1. Diameter & Node / Bend Shifter Tools")
        lay_am_ex = QVBoxLayout(grp_am_existing)
        lay_am_ex.setSpacing(4)
        lay_am_ex.addWidget(self.btn_map_tool)
        lay_am_ex.addWidget(self.btn_node_shifter)
        lay_am.addWidget(grp_am_existing)

        # Group 2: Network Topology & Pipe Modifier Tools
        grp_am_topo = QGroupBox("2. Alignment & Topology Modifier Tools (Single Active Tool)")
        lay_am_topo = QGridLayout(grp_am_topo)
        lay_am_topo.setSpacing(5)

        self.btn_add_valve_tool = QPushButton("🔧 Add Valve: OFF")
        self.btn_add_valve_tool.setCheckable(True)
        self.btn_add_valve_tool.setToolTip("Click on any pipe to place a Control Valve (PRV/TCV/HGL_CAP/OPEN/CLOSED) and recalculate dynamically")
        self.btn_add_valve_tool.setStyleSheet("background-color: #ffffff; color: #880e4f; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #ad1457; border-radius: 4px;")

        self.btn_remove_valve_tool = QPushButton("✖ Remove Valve: OFF")
        self.btn_remove_valve_tool.setCheckable(True)
        self.btn_remove_valve_tool.setToolTip("Click on a pipe with a valve to remove it and recalculate")
        self.btn_remove_valve_tool.setStyleSheet("background-color: #ffffff; color: #6a1b9a; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #8e24aa; border-radius: 4px;")

        self.btn_add_junction_tool = QPushButton("➕ Add Junction: OFF")
        self.btn_add_junction_tool.setCheckable(True)
        self.btn_add_junction_tool.setToolTip("Click on any pipe to split it with a new junction (non-dynamic; click Re-Calculate when finished)")
        self.btn_add_junction_tool.setStyleSheet("background-color: #ffffff; color: #2e7d32; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #43a047; border-radius: 4px;")

        self.btn_remove_junction_tool = QPushButton("➖ Remove Junction / Valve: OFF")
        self.btn_remove_junction_tool.setCheckable(True)
        self.btn_remove_junction_tool.setToolTip("Merge a 2-pipe junction into one pipe, or click a valve to delete it (junctions with 3+ pipes cannot be deleted)")
        self.btn_remove_junction_tool.setStyleSheet("background-color: #ffffff; color: #e65100; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #fb8c00; border-radius: 4px;")

        self.btn_draw_pipe_tool = QPushButton("✏️ Draw Pipe: OFF")
        self.btn_draw_pipe_tool.setCheckable(True)
        self.btn_draw_pipe_tool.setToolTip("Draw a new pipe with minimum catalog diameter and node snapping (non-dynamic; click Re-Calculate when finished)")
        self.btn_draw_pipe_tool.setStyleSheet("background-color: #ffffff; color: #4527a0; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #5e35b1; border-radius: 4px;")

        self.btn_remove_pipe_tool = QPushButton("🗑️ Remove Pipe: OFF")
        self.btn_remove_pipe_tool.setCheckable(True)
        self.btn_remove_pipe_tool.setToolTip("Click any pipe to delete it and its valve (non-dynamic; click Re-Calculate when finished)")
        self.btn_remove_pipe_tool.setStyleSheet("background-color: #ffffff; color: #b71c1c; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #e53935; border-radius: 4px;")

        self.btn_nodes_generator = QPushButton("📍 Nodes Generator")
        self.btn_nodes_generator.setToolTip("Create a point vector layer with all Junction & Outlet nodes (hidden and unlabeled by default)")
        self.btn_nodes_generator.setStyleSheet("background-color: #e8eaf6; color: #1a237e; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #3949ab; border-radius: 4px;")

        self.btn_recalc_modified = QPushButton("🔄 Re-Calculate Modified Network")
        self.btn_recalc_modified.setToolTip("Validate alignment on cloud and recalculate hydraulics for the modified network (supports native QGIS edits too)")
        self.btn_recalc_modified.setStyleSheet("background-color: #0F9D58; color: white; font-weight: bold; padding: 8px 8px; font-size: 11px; border-radius: 4px;")

        lay_am_topo.addWidget(self.btn_add_valve_tool, 0, 0)
        lay_am_topo.addWidget(self.btn_remove_valve_tool, 0, 1)
        lay_am_topo.addWidget(self.btn_add_junction_tool, 1, 0)
        lay_am_topo.addWidget(self.btn_remove_junction_tool, 1, 1)
        lay_am_topo.addWidget(self.btn_draw_pipe_tool, 2, 0)
        lay_am_topo.addWidget(self.btn_remove_pipe_tool, 2, 1)
        lay_am_topo.addWidget(self.btn_nodes_generator, 3, 0, 1, 2)
        lay_am_topo.addWidget(self.btn_recalc_modified, 4, 0, 1, 2)
        lay_am.addWidget(grp_am_topo)

        # Inline Left-Docked Valve Config Box (shown when Add Valve clicks a pipe)
        self.grp_valve_popup = QGroupBox("Add / Edit Valve on Clicked Pipe")
        self.grp_valve_popup.setVisible(False)
        lay_vp = QFormLayout(self.grp_valve_popup)
        self.lbl_vp_pipe = QLabel("-")
        self.cmb_vp_type = QComboBox()
        self.cmb_vp_type.addItems(["PRV", "TCV", "HGL_CAP", "OPEN", "CLOSED"])
        self.spn_vp_setting = QDoubleSpinBox()
        self.spn_vp_setting.setRange(0.0, 2000.0)
        self.spn_vp_setting.setDecimals(2)
        self.spn_vp_setting.setValue(20.0)
        self.cmb_vp_type.currentTextChanged.connect(
            lambda vt: self.spn_vp_setting.setValue(20.0 if vt == "PRV" else (245.0 if vt == "HGL_CAP" else 0.0))
        )
        vp_btn_row = QHBoxLayout()
        self.btn_vp_apply = QPushButton("Apply Valve & Calculate")
        self.btn_vp_apply.setStyleSheet("background-color: #ad1457; color: white; font-weight: bold; padding: 5px;")
        self.btn_vp_cancel = QPushButton("Cancel")
        vp_btn_row.addWidget(self.btn_vp_apply)
        vp_btn_row.addWidget(self.btn_vp_cancel)
        lay_vp.addRow("Pipe / Chainage:", self.lbl_vp_pipe)
        lay_vp.addRow("Valve Type:", self.cmb_vp_type)
        lay_vp.addRow("Setting / Headloss (m):", self.spn_vp_setting)
        lay_vp.addRow(vp_btn_row)
        lay_am.addWidget(self.grp_valve_popup)
        self._pending_valve_hit = None

        # Live Validation & Calculation Status Panel inside Alignment Modifier so active tools aren't interrupted
        grp_am_status = QGroupBox("3. Live Validation & Hydraulic Status (Click to Zoom)")
        lay_am_stat = QVBoxLayout(grp_am_status)
        self.lbl_modifier_summary = QLabel("Select a tool above to edit the network. Only one tool is active at a time; switching tabs turns off all tools.")
        self.lbl_modifier_summary.setWordWrap(True)
        self.lbl_modifier_summary.setStyleSheet("font-weight: bold; color: #0d47a1; font-size: 10px;")
        lay_am_stat.addWidget(self.lbl_modifier_summary)
        self.lst_modifier_notifications = QListWidget()
        self.lst_modifier_notifications.setFont(QFont("Consolas", 9))
        self.lst_modifier_notifications.setMinimumHeight(110)
        self.lst_modifier_notifications.itemClicked.connect(self.highlight_notification_item)
        lay_am_stat.addWidget(self.lst_modifier_notifications, stretch=1)
        lay_am.addWidget(grp_am_status, stretch=1)

        self.scroll_align_mod.setWidget(self.w_align_mod_body)
        lay_am_outer.addWidget(self._make_subwindow_header("6. Alignment Modifier", self.PAGE_HOME_COMPACT, self.PAGE_ALIGNMENT_MODIFIER))
        lay_am_outer.addWidget(self.scroll_align_mod, stretch=1)
        self._dock_page_containers[self.PAGE_ALIGNMENT_MODIFIER] = (self.scroll_align_mod, self.w_align_mod_body, lay_am_outer)
        self.stack.addWidget(page_align_mod)

        # ======================================================================
        # PAGE 10: CLICK TO CHANGE LABELS / VIEW RESULTS (TWO-SUBSECTION FORM)
        # ======================================================================
        page_inspect = QWidget()
        lay_insp_outer = QVBoxLayout(page_inspect)
        lay_insp_outer.setContentsMargins(0, 0, 0, 0)
        lay_insp_outer.setSpacing(4)
        lay_insp_outer.addWidget(self._make_subwindow_header("7. Click to Change Labels / View Results", self.PAGE_HOME_COMPACT, self.PAGE_CLICK_INSPECT_LABEL))

        self.scroll_inspect = QScrollArea()
        self.scroll_inspect.setWidgetResizable(True)
        self.scroll_inspect.setFrameShape(_QF_NO_FRAME)
        self.w_inspect_body = QWidget()
        lay_insp = QVBoxLayout(self.w_inspect_body)
        lay_insp.setContentsMargins(4, 4, 4, 4)
        lay_insp.setSpacing(6)

        self.lbl_inspect_hint = QLabel("Click any Pipe, Junction, Outlet, or Valve on the map to view results or rename its label.")
        self.lbl_inspect_hint.setWordWrap(True)
        self.lbl_inspect_hint.setStyleSheet("color: #1565c0; font-weight: bold; font-size: 10px;")
        lay_insp.addWidget(self.lbl_inspect_hint)

        # Sub-section 1: Editable Label
        self.grp_insp_edit = QGroupBox("1. Editable Label")
        lay_ie = QFormLayout(self.grp_insp_edit)
        self.lbl_insp_kind = QLabel("None selected")
        self.txt_insp_label = QLineEdit()
        self.txt_insp_label.setPlaceholderText("Click a Pipe or Node on the map...")
        self.btn_insp_save_label = QPushButton("Apply Label Change")
        self.btn_insp_save_label.setStyleSheet("background-color: #1565c0; color: white; font-weight: bold; padding: 5px;")
        lay_ie.addRow("Feature Type:", self.lbl_insp_kind)
        lay_ie.addRow("Label / Name:", self.txt_insp_label)
        lay_ie.addRow(self.btn_insp_save_label)
        lay_insp.addWidget(self.grp_insp_edit)

        # Sub-section 2: Results (Non-Editable)
        self.grp_insp_results = QGroupBox("2. Results (Read-Only)")
        lay_ir = QVBoxLayout(self.grp_insp_results)
        self.tbl_insp_results = QTableWidget(0, 2)
        self.tbl_insp_results.setHorizontalHeaderLabels(["Attribute", "Value"])
        self.tbl_insp_results.verticalHeader().setVisible(False)
        self.tbl_insp_results.setEditTriggers(getattr(QTableWidget, "NoEditTriggers", getattr(getattr(QTableWidget, "EditTrigger", QTableWidget), "NoEditTriggers", 0)))
        self.tbl_insp_results.horizontalHeader().setStretchLastSection(True)
        self.tbl_insp_results.setMinimumHeight(260)
        lay_ir.addWidget(self.tbl_insp_results)
        self.btn_insp_copy_excel = QPushButton("📋 Copy to Excel (Visible Attributes Only)")
        self.btn_insp_copy_excel.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; padding: 6px 8px; font-size: 11px; border-radius: 4px;")
        self.btn_insp_copy_excel.setToolTip("Copies the current active layer's visible attribute table columns to clipboard (excludes hidden columns).")
        lay_ir.addWidget(self.btn_insp_copy_excel)
        lay_insp.addWidget(self.grp_insp_results, stretch=1)

        self.scroll_inspect.setWidget(self.w_inspect_body)
        lay_insp_outer.addWidget(self.scroll_inspect, stretch=1)
        self._dock_page_containers[self.PAGE_CLICK_INSPECT_LABEL] = (self.scroll_inspect, self.w_inspect_body, lay_insp_outer)
        self.stack.addWidget(page_inspect)
        self._inspected_target = None  # Index 9

        # Make all form layouts and controls freely width-resizable & wheel-scrollable
        for fl in (form_free, form_pro, form_l, form_h, form_lim):
            if hasattr(QFormLayout, "WrapLongRows") and hasattr(fl, "setRowWrapPolicy"):
                fl.setRowWrapPolicy(_enum(QFormLayout, "RowWrapPolicy", "WrapLongRows"))
            if hasattr(QFormLayout, "AllNonFixedFieldsGrow") and hasattr(fl, "setFieldGrowthPolicy"):
                fl.setFieldGrowthPolicy(_enum(QFormLayout, "FieldGrowthPolicy", "AllNonFixedFieldsGrow"))

        for ctrl in (
            self.cmb_free_pipes, self.cmb_free_sources, self.spn_free_snap, self.spn_free_dangle,
            self.cmb_pro_pipes, self.cmb_pro_sources, self.spn_pro_snap, self.spn_pro_dangle,
            self.spn_default_dia, self.cmb_pipes, self.cmb_pipe_id, self.cmb_pipe_dia_field,
            self.cmb_elev_start, self.cmb_elev_end, self.cmb_dem, self.cmb_sources, self.cmb_source_hgl,
            self.cmb_chaks, self.cmb_chak_id, self.cmb_chak_area, self.cmb_valves, self.cmb_valve_type,
            self.cmb_valve_setting, self.txt_duty, self.spn_minor_loss, self.spn_default_cr,
            self.spn_min_junc_press, self.spn_max_junc_press,
            self.spn_min_outlet_press, self.spn_max_outlet_press, self.spn_min_vel, self.spn_max_vel,
            self.spn_label_scale, self.spn_pipe_font, self.spn_outlet_font
        ):
            try:
                ctrl.setMinimumWidth(65)
                ctrl.setSizePolicy(_QSP_EXPANDING, _QSP_FIXED)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        # Native Qt QShortcuts for Undo (Ctrl+Z) and Redo (Ctrl+Y / Ctrl+Shift+Z) without any eventFilter
        try:
            self._sc_undo = QShortcut(QKeySequence("Ctrl+Z"), self)
            self._sc_undo.setContext(_QT_WIDGET_SHORTCUT)
            self._sc_undo.activated.connect(self._on_shortcut_undo)
            self._sc_redo = QShortcut(QKeySequence("Ctrl+Y"), self)
            self._sc_redo.setContext(_QT_WIDGET_SHORTCUT)
            self._sc_redo.activated.connect(self._on_shortcut_redo)
            self._sc_redo2 = QShortcut(QKeySequence("Ctrl+Shift+Z"), self)
            self._sc_redo2.setContext(_QT_WIDGET_SHORTCUT)
            self._sc_redo2.activated.connect(self._on_shortcut_redo)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        # Sync initial layers into Alignment pages
        if self.cmb_pipes.currentLayer():
            self.cmb_pro_pipes.setLayer(self.cmb_pipes.currentLayer())
            self.cmb_free_pipes.setLayer(self.cmb_pipes.currentLayer())
        if self.cmb_sources.currentLayer():
            self.cmb_pro_sources.setLayer(self.cmb_sources.currentLayer())
            self.cmb_free_sources.setLayer(self.cmb_sources.currentLayer())

        # Connect 7-item dropdown & action buttons
        if hasattr(self.cmb_tool_selector, "activated"):
            self.cmb_tool_selector.activated.connect(self.on_tool_dropdown_activated)
        elif hasattr(self.cmb_tool_selector, "currentIndexChanged"):
            self.cmb_tool_selector.currentIndexChanged.connect(self.on_tool_dropdown_activated)

        self.btn_run.clicked.connect(lambda: self.start_async_calculation(action_type="hydraulic_calc"))
        self.btn_tab3_calc.clicked.connect(lambda: self.start_async_calculation(action_type="hydraulic_calc"))
        self.btn_customize_top_panel.clicked.connect(self.toggle_customize_top_panel)
        self.btn_map_tool.toggled.connect(self.toggle_map_click_tool)
        self.btn_node_shifter.toggled.connect(self.toggle_node_shifter_tool)
        self.btn_add_junction_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("add_junction", checked))
        self.btn_remove_junction_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("remove_junction", checked))
        self.btn_draw_pipe_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("draw_pipe", checked))
        self.btn_add_valve_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("add_valve", checked))
        self.btn_remove_valve_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("remove_valve", checked))
        self.btn_remove_pipe_tool.toggled.connect(lambda checked: self.toggle_alignment_modifier_subtool("remove_pipe", checked))
        self.btn_nodes_generator.clicked.connect(self.generate_nodes_point_layer)
        self.btn_recalc_modified.clicked.connect(self.recalculate_modified_network)
        self.btn_stop_process.clicked.connect(self.stop_active_process)
        self.btn_register_agree.clicked.connect(self.open_registration_and_agreement_dialog)
        self.btn_logout_switch.clicked.connect(self.logout_and_switch_account)
        self.btn_vp_apply.clicked.connect(self.apply_pending_valve_from_panel)
        self.btn_vp_cancel.clicked.connect(lambda: self.grp_valve_popup.setVisible(False))
        self.btn_insp_save_label.clicked.connect(self.apply_inspected_label_change)
        self.btn_undo_shift.clicked.connect(self.undo_node_shift)
        self.btn_redo_shift.clicked.connect(self.redo_node_shift)
        self.btn_paste_excel.clicked.connect(self.paste_diameters_from_excel)
        self.btn_refresh_labels.clicked.connect(self.refresh_active_labels_only)
        self.btn_check_limits_local.clicked.connect(self.evaluate_limits_and_apply_styles_locally)
        self.btn_reset.clicked.connect(self.reset_defaults)
        self.btn_pro_align.clicked.connect(lambda: self.start_async_alignment(mode="pro_split"))
        self.btn_free_align.clicked.connect(lambda: self.start_async_alignment(mode="free_audit"))
        self.btn_insp_copy_excel.clicked.connect(self.copy_table_to_excel)
        self.chk_free_ignore_x.toggled.connect(lambda v: self._sync_ignore_x_checkboxes(v, source="free"))
        self.chk_pro_ignore_x.toggled.connect(lambda v: self._sync_ignore_x_checkboxes(v, source="pro"))

        # Start with 1. Alignment Validation active in Left QDockWidget
        self.show_subwindow(self.PAGE_ALIGN_AUDIT_INPUT, record_history=False)

    def on_tool_dropdown_activated(self, idx: int):
        """Handles selection from the 7-item Tool Dropdown in the Left QDockWidget."""
        if idx == 0:
            self.show_subwindow(self.PAGE_ALIGN_AUDIT_INPUT)
        elif idx == 1:
            self.show_subwindow(self.PAGE_ALIGN_SPLIT_INPUT)
        elif idx == 2:
            self.show_subwindow(self.PAGE_HYDRAULIC_INPUTS)
        elif idx == 3:
            self.show_subwindow(self.PAGE_HYDRAULIC_LIMITS_LABELS)
        elif idx == 4:
            self.show_subwindow(self.PAGE_EXCEL_PASTE)
        elif idx == 5:
            # 8. Alignment Modifier
            self.show_subwindow(self.PAGE_ALIGNMENT_MODIFIER)
        elif idx == 6:
            # 10. Click to Change Labels / View Results
            self.show_subwindow(self.PAGE_CLICK_INSPECT_LABEL)
            self.activate_click_inspect_tool()

    def _sync_ignore_x_checkboxes(self, checked: bool, source: str = "free"):
        other = self.chk_pro_ignore_x if source == "free" else self.chk_free_ignore_x
        if _is_qgis_obj_alive(other) and other.isChecked() != bool(checked):
            other.blockSignals(True)
            other.setChecked(bool(checked))
            other.blockSignals(False)

    def _should_ignore_x_crossings(self) -> bool:
        c1 = bool(self.chk_free_ignore_x.isChecked()) if _is_qgis_obj_alive(getattr(self, "chk_free_ignore_x", None)) else False
        c2 = bool(self.chk_pro_ignore_x.isChecked()) if _is_qgis_obj_alive(getattr(self, "chk_pro_ignore_x", None)) else False
        return c1 or c2

    @staticmethod
    def _is_x_crossing_issue(iss: dict) -> bool:
        if not isinstance(iss, dict):
            return False
        t_val = str(iss.get("type", "")).strip().upper()
        txt_val = str(iss.get("text", "")).strip().upper()
        return t_val == "X_CROSSING" or "[X-CROSSING]" in txt_val

    def open_paste_from_excel_dialog(self):
        """
        Opens the Excel Paste window as a separate resizable QDialog so the user can manually
        paste/review Pipe Diameters (Box 1) and Chak Field Areas (Box 2) without touching the clipboard.
        """
        self.show_subwindow(self.PAGE_EXCEL_PASTE)
        self.open_widget_in_qdialog("5. Excel Paste (Dia, Chak, BOQ) — Paste & Calculate", self.PAGE_EXCEL_PASTE)
        self.txt_excel_pipes.setFocus()

    def get_active_pipe_layer(self):
        try:
            if _is_qgis_obj_alive(self.last_calculated_pipe_layer):
                # Also verify the layer is still registered in QgsProject.instance()
                if QgsProject.instance().mapLayer(self.last_calculated_pipe_layer.id()) is not None:
                    return self.last_calculated_pipe_layer
            self.last_calculated_pipe_layer = None
            self.last_calculated_outlet_layer = None
            self.last_calculated_junction_layer = None
        except Exception:
            self.last_calculated_pipe_layer = None
            self.last_calculated_outlet_layer = None
            self.last_calculated_junction_layer = None
        try:
            base_lyr = self.cmb_pipes.currentLayer() if hasattr(self, "cmb_pipes") and self.cmb_pipes is not None else None
            if _is_qgis_obj_alive(base_lyr):
                return base_lyr
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return None

    def add_notification_item(self, list_widget: QListWidget, text: str, geom_work_crs: QgsGeometry, fid=None, color="#c62828"):
        item = QListWidgetItem(text)
        item.setForeground(QColor(color))
        item.setData(_QT_USER_ROLE, (geom_work_crs, fid))
        list_widget.addItem(item)

    def build_highlight_geom_from_dict(self, item_dict: dict) -> QgsGeometry:
        g_type = item_dict.get("geom_type", "Point")
        coords = item_dict.get("coords")
        if not coords:
            return QgsGeometry()
        if g_type == "LineString" and isinstance(coords, list) and len(coords) >= 2:
            pts = [QgsPointXY(float(c[0]), float(c[1])) for c in coords]
            return QgsGeometry.fromPolylineXY(pts)
        if isinstance(coords, list) and len(coords) >= 2 and isinstance(coords[0], (int, float)):
            pt = QgsPointXY(float(coords[0]), float(coords[1]))
            return QgsGeometry.fromPointXY(pt).buffer(1.5, 5)
        return QgsGeometry()

    def highlight_notification_item(self, item: QListWidgetItem):
        self.clear_highlight()
        data = item.data(_QT_USER_ROLE)
        if not data:
            return
        geom_work, fid = data
        if not geom_work or geom_work.isEmpty():
            return

        curr_page = self.stack.currentIndex()
        if curr_page in (self.PAGE_ALIGN_SPLIT_INPUT, self.PAGE_ALIGN_SPLIT_ISSUES) and self.cmb_pro_pipes.currentLayer():
            lyr = self.cmb_pro_pipes.currentLayer()
        elif curr_page in (self.PAGE_ALIGN_AUDIT_INPUT, self.PAGE_ALIGN_AUDIT_ISSUES) and self.cmb_free_pipes.currentLayer():
            lyr = self.cmb_free_pipes.currentLayer()
        else:
            lyr = self.get_active_pipe_layer()
        if not lyr or not lyr.isValid():
            return

        proj = QgsProject.instance()
        geom_lyr = QgsGeometry(geom_work)
        if self.work_crs.isValid() and lyr.crs().isValid() and self.work_crs != lyr.crs():
            try:
                geom_lyr.transform(QgsCoordinateTransform(self.work_crs, lyr.crs(), proj))
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        if fid is not None:
            try:
                lyr.selectByIds([int(fid)])
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        else:
            lyr.removeSelection()

        try:
            canvas = _get_iface().mapCanvas()
            items = _get_session_canvas_items(canvas)
            if QgsWkbTypes.geometryType(geom_lyr.wkbType()) == _WKB_POLY_GEOM:
                hb = items["highlight_poly"]
                hb.setToGeometry(geom_lyr, lyr)
                hb.show()
            else:
                hb = items["highlight_line"]
                hb.setToGeometry(geom_lyr, lyr)
                hb.show()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        c_geom = QgsGeometry(geom_work)
        c_crs = _get_iface().mapCanvas().mapSettings().destinationCrs()
        if self.work_crs.isValid() and c_crs.isValid() and self.work_crs != c_crs:
            try:
                c_geom.transform(QgsCoordinateTransform(self.work_crs, c_crs, proj))
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        bbox = QgsRectangle(c_geom.boundingBox())
        bbox.grow(max(bbox.width(), bbox.height(), 30.0) * 0.6)
        _get_iface().mapCanvas().setExtent(bbox)
        _get_iface().mapCanvas().refresh()

    def _build_valve_point_symbol(self, layer):
        """Builds a MultiLineString-safe point symbol at the exact Valve Chainage (m) location."""
        if not _is_qgis_obj_alive(layer):
            return None
        f_vt = self.resolve_actual_field_name(layer, "Valve Type")
        f_vc = self.resolve_actual_field_name(layer, "Valve Chainage (m)")
        f_names = layer.fields().names()
        if f_vt not in f_names or f_vc not in f_names:
            return None
        ch_expr = f'coalesce("{f_vc}", length($geometry)/2.0)'
        expr = (
            f"CASE WHEN \"{f_vt}\" IS NOT NULL AND trim(to_string(\"{f_vt}\")) != '' "
            f"THEN coalesce("
            f"line_interpolate_point(line_merge($geometry), {ch_expr}), "
            f"line_interpolate_point(geometry_n($geometry, 1), {ch_expr}), "
            f"centroid($geometry)) "
            f"ELSE NULL END"
        )
        gg = QgsGeometryGeneratorSymbolLayer.create({
            "geometryModifier": expr,
            "SymbolType": "Marker"
        })
        if gg is None:
            return None
        sub_v = QgsSymbol.defaultSymbol(_WKB_POINT_GEOM)
        if sub_v is None:
            return None
        m_shape = getattr(QgsSimpleMarkerSymbolLayer, "Diamond", None)
        mk = QgsSimpleMarkerSymbolLayer(m_shape, 4.4) if m_shape is not None else QgsSimpleMarkerSymbolLayer()
        mk.setColor(QColor(216, 27, 96))
        mk.setStrokeColor(QColor(255, 255, 255))
        mk.setStrokeWidth(0.55)
        sub_v.changeSymbolLayer(0, mk)
        gg.setSubSymbol(sub_v)
        sym = QgsSymbol.defaultSymbol(_WKB_LINE_GEOM)
        if sym is None:
            return None
        sym.changeSymbolLayer(0, QgsSimpleLineSymbolLayer(QColor(0, 0, 0, 0), 0.0))
        sym.appendSymbolLayer(gg)
        return sym

    def _append_valve_geometry_generator_layer(self, layer, sym):
        """Adds an exact-location diamond valve point marker at Valve Chainage (m) using Geometry Generator."""
        if not _is_qgis_obj_alive(layer) or sym is None:
            return
        v_sym = self._build_valve_point_symbol(layer)
        if v_sym is not None and v_sym.symbolLayerCount() > 1:
            sym.appendSymbolLayer(v_sym.symbolLayer(1).clone())

    def _apply_node_scale_visibility(self, rule_obj):
        """Applies scale-dependent visibility to node/valve point rules so only pipes show when zoomed out."""
        if rule_obj is None:
            return
        scale_vis = bool(self.chk_scale_vis.isChecked()) if hasattr(self, "chk_scale_vis") else False
        min_scale = float(self.spn_label_scale.value()) if hasattr(self, "spn_label_scale") else 15000.0
        with contextlib.suppress(Exception):
            rule_obj.setScaleBasedVisibility(scale_vis)
            if scale_vis:
                rule_obj.setMinimumScale(min_scale)
                rule_obj.setMaximumScale(0.0)

    def apply_flow_arrow_style(self, layer):
        """Applies #000dff pipe + flow-arrow symbology AND scale-dependent junction/outlet/valve node point symbols."""
        if not _is_qgis_obj_alive(layer):
            return
        root_r = QgsRuleBasedRenderer.Rule(None)
        # 1. Pipe + Flow Arrow (always visible at all zoom levels)
        sym_pipe = self.make_line_symbol(QColor("#000dff"), 0.85, QColor("#000dff"), show_arrow=True, end_marker_color=None)
        if sym_pipe is None:
            return
        r_pipe = QgsRuleBasedRenderer.Rule(sym_pipe)
        r_pipe.setLabel("Pipe")
        root_r.appendChild(r_pipe)

        # 2. Node point markers (Junctions & Outlets — visible during Alignment Modifier, scale-dependent)
        f_ntype = self.resolve_actual_field_name(layer, "Node_Type")
        f_names = layer.fields().names()
        if f_ntype in f_names:
            sym_junc = self.make_line_symbol(QColor(0, 0, 0, 0), 0.0, QColor("#000dff"), show_arrow=False, end_marker_color=QColor(255, 140, 0), end_marker_size=2.8, start_marker_color=QColor(255, 140, 0))
            r_junc = QgsRuleBasedRenderer.Rule(sym_junc)
            r_junc.setLabel("Junction")
            r_junc.setFilterExpression(f'"{f_ntype}" IS NULL OR "{f_ntype}" != \'Outlet\'')
            self._apply_node_scale_visibility(r_junc)
            root_r.appendChild(r_junc)

            sym_out = self.make_line_symbol(QColor(0, 0, 0, 0), 0.0, QColor("#000dff"), show_arrow=False, end_marker_color=QColor(0, 170, 70), end_marker_size=3.2)
            r_out = QgsRuleBasedRenderer.Rule(sym_out)
            r_out.setLabel("Outlet")
            r_out.setFilterExpression(f'"{f_ntype}" = \'Outlet\'')
            self._apply_node_scale_visibility(r_out)
            root_r.appendChild(r_out)
        else:
            sym_nodes = self.make_line_symbol(QColor(0, 0, 0, 0), 0.0, QColor("#000dff"), show_arrow=False, end_marker_color=QColor(255, 140, 0), end_marker_size=2.8, start_marker_color=QColor(255, 140, 0))
            r_nodes = QgsRuleBasedRenderer.Rule(sym_nodes)
            r_nodes.setLabel("Nodes")
            self._apply_node_scale_visibility(r_nodes)
            root_r.appendChild(r_nodes)

        # 3. Valve Point Symbol (scale-dependent)
        v_sym = self._build_valve_point_symbol(layer)
        if v_sym is not None:
            f_vt = self.resolve_actual_field_name(layer, "Valve Type")
            r_val = QgsRuleBasedRenderer.Rule(v_sym)
            r_val.setLabel("Control Valve")
            r_val.setFilterExpression(f'"{f_vt}" IS NOT NULL AND trim(to_string("{f_vt}")) != \'\'')
            self._apply_node_scale_visibility(r_val)
            root_r.appendChild(r_val)

        layer.setRenderer(QgsRuleBasedRenderer(root_r))
        with contextlib.suppress(Exception):
            setattr(layer, "_pdn_sym_sig", None)
        layer.updateExtents()
        if hasattr(layer, "emitStyleChanged"):
            layer.emitStyleChanged()
        layer.triggerRepaint()
        ifc = _get_iface(self)
        if ifc is not None and hasattr(ifc, "layerTreeView") and ifc.layerTreeView() is not None:
            with contextlib.suppress(Exception):
                ifc.layerTreeView().refreshLayerSymbology(layer.id())

    def _retire_stale_map_tool(self, canvas, old_tool):
        """Safely detaches and retains a superseded map tool across hot-reloads so C++ QgsMapCanvas never crashes."""
        if old_tool is None:
            return
        with contextlib.suppress(Exception):
            if canvas is not None and canvas.mapTool() == old_tool:
                canvas.unsetMapTool(old_tool)
        with contextlib.suppress(Exception):
            ifc = _get_iface()
            retired = getattr(ifc, "_pdn_retired_map_tools", None)
            if not isinstance(retired, list):
                retired = []
                setattr(ifc, "_pdn_retired_map_tools", retired)
            retired.append(old_tool)
            if len(retired) > 10:
                retired.pop(0)

    def _get_or_create_map_click_tool(self, canvas):
        """Returns a PipeClickDiameterMapTool, recreating cleanly if a newer script version was reloaded."""
        tool = getattr(_get_iface(), "_pdn_singleton_map_click_tool", None)
        if tool is None or getattr(tool, "canvas", None) is not canvas or type(tool) is not PipeClickDiameterMapTool:
            self._retire_stale_map_tool(canvas, tool)
            tool = PipeClickDiameterMapTool(canvas, self)
            try:
                setattr(_get_iface(), "_pdn_singleton_map_click_tool", tool)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        else:
            tool.dlg = self
            tool._busy_popup = False
        self.map_click_tool = tool
        return tool

    def _get_or_create_node_shifter_tool(self, canvas):
        """Returns a NodeAndBendShifterMapTool, recreating cleanly if a newer script version was reloaded."""
        tool = getattr(_get_iface(), "_pdn_singleton_node_shifter_tool", None)
        if tool is None or getattr(tool, "canvas", None) is not canvas or type(tool) is not NodeAndBendShifterMapTool:
            self._retire_stale_map_tool(canvas, tool)
            tool = NodeAndBendShifterMapTool(canvas, self)
            try:
                setattr(_get_iface(), "_pdn_singleton_node_shifter_tool", tool)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        else:
            tool.dlg = self
            tool._grab_state = None
            tool._hover_candidate = None
            tool._press_screen_pos = None
            tool._hide_all_graphics_for_calc()
        self.node_shifter_tool = tool
        return tool

    def _get_or_create_alignment_modifier_tool(self, canvas):
        """Returns an AlignmentModifierMapTool, recreating cleanly if a newer script version was reloaded."""
        tool = getattr(_get_iface(), "_pdn_singleton_align_modifier_tool", None)
        if tool is None or getattr(tool, "canvas", None) is not canvas or type(tool) is not AlignmentModifierMapTool:
            self._retire_stale_map_tool(canvas, tool)
            tool = AlignmentModifierMapTool(canvas, self)
            try:
                setattr(_get_iface(), "_pdn_singleton_align_modifier_tool", tool)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        else:
            tool.dlg = self
            tool.reset_state()
        self.alignment_modifier_tool = tool
        return tool

    def _sync_modifier_buttons_unchecked(self, except_mode=None):
        """Ensures only ONE tool button in Alignment Modifier is checked/ON at any time."""
        btn_specs = [
            ("map_click", getattr(self, "btn_map_tool", None), "Map Click Diameter Tool: OFF",
             "background-color: #ffffff; color: #1b5e20; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #2e7d32; border-radius: 4px;"),
            ("node_shifter", getattr(self, "btn_node_shifter", None), "Node Shifter: OFF",
             "background-color: #ffffff; color: #0d47a1; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #1565c0; border-radius: 4px;"),
            ("add_valve", getattr(self, "btn_add_valve_tool", None), "🔧 Add Valve: OFF",
             "background-color: #ffffff; color: #880e4f; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #ad1457; border-radius: 4px;"),
            ("remove_valve", getattr(self, "btn_remove_valve_tool", None), "✖ Remove Valve: OFF",
             "background-color: #ffffff; color: #6a1b9a; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #8e24aa; border-radius: 4px;"),
            ("add_junction", getattr(self, "btn_add_junction_tool", None), "➕ Add Junction: OFF",
             "background-color: #ffffff; color: #2e7d32; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #43a047; border-radius: 4px;"),
            ("remove_junction", getattr(self, "btn_remove_junction_tool", None), "➖ Remove Junction: OFF",
             "background-color: #ffffff; color: #e65100; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #fb8c00; border-radius: 4px;"),
            ("draw_pipe", getattr(self, "btn_draw_pipe_tool", None), "✏️ Draw Pipe: OFF",
             "background-color: #ffffff; color: #4527a0; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #5e35b1; border-radius: 4px;"),
            ("remove_pipe", getattr(self, "btn_remove_pipe_tool", None), "🗑️ Remove Pipe: OFF",
             "background-color: #ffffff; color: #b71c1c; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #e53935; border-radius: 4px;"),
        ]
        for m_name, btn, off_txt, off_style in btn_specs:
            if m_name == except_mode or btn is None:
                continue
            try:
                if btn.isChecked():
                    btn.blockSignals(True)
                    btn.setChecked(False)
                    btn.blockSignals(False)
                btn.setText(off_txt)
                btn.setStyleSheet(off_style)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def deactivate_all_modifier_tools(self):
        """Automatically turns off all Alignment Modifier tools (called when switching tabs or closing)."""
        try:
            canvas = _get_iface().mapCanvas()
            if self.node_shifter_tool is not None:
                self.node_shifter_tool._hide_all_graphics_for_calc()
                if canvas and canvas.mapTool() == self.node_shifter_tool:
                    canvas.unsetMapTool(self.node_shifter_tool)
            if self.map_click_tool is not None:
                if canvas and canvas.mapTool() == self.map_click_tool:
                    canvas.unsetMapTool(self.map_click_tool)
            if self.alignment_modifier_tool is not None:
                self.alignment_modifier_tool.reset_state()
                if canvas and canvas.mapTool() == self.alignment_modifier_tool:
                    canvas.unsetMapTool(self.alignment_modifier_tool)
            self._sync_modifier_buttons_unchecked(except_mode=None)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _on_shortcut_undo(self):
        if self.node_shifter_tool is not None and getattr(self.node_shifter_tool, "_grab_state", None) is not None:
            self.node_shifter_tool._grab_state = None
            self.node_shifter_tool._press_screen_pos = None
            self.node_shifter_tool._hide_all_graphics_for_calc()
            self.log_info("Node / Bend shift cancelled.")
            return
        if self.alignment_modifier_tool is not None and (
            getattr(self.alignment_modifier_tool, "_recon_pipe", None) is not None or
            bool(getattr(self.alignment_modifier_tool, "_draw_pts_lyr", None))
        ):
            self.alignment_modifier_tool.reset_state()
            self.log_info("In-progress Alignment Modifier action cancelled.")
            return
        if self._shifter_undo_stack:
            self.undo_node_shift()

    def _on_shortcut_redo(self):
        if self.node_shifter_tool is not None and getattr(self.node_shifter_tool, "_grab_state", None) is not None:
            return
        if self._shifter_redo_stack:
            self.redo_node_shift()

    def toggle_map_click_tool(self, checked):
        canvas = _get_iface().mapCanvas()
        self.clear_highlight()
        if checked:
            if not self.check_tool_permission_with_alert("map_click_dia", force_refresh=False):
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            active_lyr = self.get_active_pipe_layer()
            if not active_lyr or not active_lyr.isValid():
                self.log_error("Please select a valid Pipe Alignment layer before enabling the Map Click Diameter Tool.")
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            self._sync_modifier_buttons_unchecked(except_mode="map_click")
            if self.node_shifter_tool:
                self.node_shifter_tool._hide_all_graphics_for_calc()
            if self.alignment_modifier_tool:
                self.alignment_modifier_tool.reset_state()
            tool = self._get_or_create_map_click_tool(canvas)
            canvas.setMapTool(tool)
            self.btn_map_tool.setText("Map Click Diameter Tool: ON")
            self.btn_map_tool.setStyleSheet("background-color: #ffeb3b; color: #b71c1c; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 2px solid #b71c1c; border-radius: 4px;")
            self.log_info("Map Click Diameter Tool ON: Click any pipe on the map to select a new diameter.")
        else:
            if self.map_click_tool and canvas.mapTool() == self.map_click_tool:
                canvas.unsetMapTool(self.map_click_tool)
            self.btn_map_tool.setText("Map Click Diameter Tool: OFF")
            self.btn_map_tool.setStyleSheet("background-color: #ffffff; color: #1b5e20; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #2e7d32; border-radius: 4px;")

    def toggle_node_shifter_tool(self, checked):
        canvas = _get_iface().mapCanvas()
        self.clear_highlight()
        if checked:
            if not self.check_tool_permission_with_alert("node_shifter", force_refresh=False):
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            active_lyr = self.get_active_pipe_layer()
            if not active_lyr or not active_lyr.isValid():
                self.log_error("Please select a valid Pipe Alignment layer before enabling the Node Shifter Tool.")
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            self._sync_modifier_buttons_unchecked(except_mode="node_shifter")
            if self.alignment_modifier_tool:
                self.alignment_modifier_tool.reset_state()
            tool = self._get_or_create_node_shifter_tool(canvas)
            canvas.setMapTool(tool)
            self.btn_node_shifter.setText("Node Shifter: ON")
            self.btn_node_shifter.setStyleSheet("background-color: #ffeb3b; color: #0d47a1; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 2px solid #0d47a1; border-radius: 4px;")
            self.log_info(
                "Node Shifter ON (Snapping Enabled): Click any Outlet/Junction node, bend vertex, or '+' segment midpoint to move/add vertex (Ctrl+Z Undo / Ctrl+Y Redo)."
            )
        else:
            if self.node_shifter_tool:
                self.node_shifter_tool._hide_all_graphics_for_calc()
                if canvas.mapTool() == self.node_shifter_tool:
                    canvas.unsetMapTool(self.node_shifter_tool)
            self.btn_node_shifter.setText("Node Shifter: OFF")
            self.btn_node_shifter.setStyleSheet("background-color: #ffffff; color: #0d47a1; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid #1565c0; border-radius: 4px;")

    def toggle_alignment_modifier_subtool(self, mode_str: str, checked: bool):
        canvas = _get_iface().mapCanvas()
        self.clear_highlight()
        mode_meta = {
            "add_valve": (self.btn_add_valve_tool, "🔧 Add Valve: ON", "🔧 Add Valve: OFF", "#880e4f", "#ad1457",
                          "Add Valve ON: Click anywhere on a pipe to place a Control Valve and recalculate."),
            "remove_valve": (self.btn_remove_valve_tool, "✖ Remove Valve: ON", "✖ Remove Valve: OFF", "#6a1b9a", "#8e24aa",
                             "Remove Valve ON: Click any pipe with a valve to remove it and recalculate."),
            "add_junction": (self.btn_add_junction_tool, "➕ Add Junction: ON", "➕ Add Junction: OFF", "#2e7d32", "#43a047",
                             "Add Junction ON: Click on any pipe interior segment to insert a junction and split the pipe into 2 uniquely labeled segments."),
            "remove_junction": (self.btn_remove_junction_tool, "➖ Remove Junction: ON", "➖ Remove Junction: OFF", "#e65100", "#fb8c00",
                                "Remove Junction ON: Click an extra junction with ONLY 2 connected pipes to merge them (junctions with >= 3 pipes are protected)."),
            "draw_pipe": (self.btn_draw_pipe_tool, "✏️ Draw Pipe: ON", "✏️ Draw Pipe: OFF", "#4527a0", "#5e35b1",
                          "Draw Pipe ON: Left-click start & bend points (with snapping), then Right-Click / Double-Click / press Enter to finish pipe."),
            "remove_pipe": (self.btn_remove_pipe_tool, "🗑️ Remove Pipe: ON", "🗑️ Remove Pipe: OFF", "#b71c1c", "#e53935",
                            "Remove Pipe ON: Click on any pipe to remove it, validate the modified network, and recalculate."),
        }
        btn, on_txt, off_txt, col_hex, bdr_hex, msg_info = mode_meta[mode_str]
        if checked:
            _am_perm = "valve_add" if mode_str == "add_valve" else ("valve_remove" if mode_str == "remove_valve" else "hydraulic_calc")
            if not self.check_tool_permission_with_alert(_am_perm, force_refresh=False):
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            active_lyr = self.get_active_pipe_layer()
            if not active_lyr or not active_lyr.isValid():
                self.log_error("Please select a valid Pipe Alignment layer first.")
                self._sync_modifier_buttons_unchecked(except_mode=None)
                return
            self._sync_modifier_buttons_unchecked(except_mode=mode_str)
            if self.node_shifter_tool:
                self.node_shifter_tool._hide_all_graphics_for_calc()
            tool = self._get_or_create_alignment_modifier_tool(canvas)
            tool.set_modifier_mode(mode_str)
            canvas.setMapTool(tool)
            btn.setText(on_txt)
            btn.setStyleSheet(f"background-color: #ffeb3b; color: {col_hex}; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 2px solid {col_hex}; border-radius: 4px;")
            self.log_info(msg_info)
        else:
            if self.alignment_modifier_tool and getattr(self.alignment_modifier_tool, "mode", None) == mode_str:
                self.alignment_modifier_tool.reset_state()
                if canvas.mapTool() == self.alignment_modifier_tool:
                    canvas.unsetMapTool(self.alignment_modifier_tool)
            btn.setText(off_txt)
            btn.setStyleSheet(f"background-color: #ffffff; color: {col_hex}; font-weight: bold; padding: 6px 6px; font-size: 11px; border: 1px solid {bdr_hex}; border-radius: 4px;")

    def _update_layer_pipe_geometry_and_attrs(
        self,
        target_lyr,
        fid_or_label_matches,
        new_pt_in_target_crs: QgsPointXY,
        kind: str,
        new_dem_elev=None,
        orig_pt_in_target_crs: QgsPointXY = None
    ):
        """
        Updates the polyline geometry, scaled 2D length ('Length (Scaled) (m)'), and (for terminal nodes)
        the start/stop ground elevation ('Start Elev (m)' / 'Stop Elev (m)') on `target_lyr`.
        Orientation-safe: if a pipe on `target_lyr` was drawn in reverse direction compared to `active_lyr`,
        detects which endpoint or segment corresponds to `orig_pt_in_target_crs` so the correct vertex is shifted.
        Returns the list of updated pipe records.
        """
        if not target_lyr or not target_lyr.isValid():
            return []

        proj = QgsProject.instance()
        xf_to_work = (
            QgsCoordinateTransform(target_lyr.crs(), self.work_crs, proj)
            if (target_lyr.crs().isValid() and self.work_crs.isValid() and target_lyr.crs() != self.work_crs)
            else None
        )
        is_multi = QgsWkbTypes.isMultiType(target_lyr.wkbType())
        f_names = target_lyr.fields().names()
        f_lbl = self.resolve_actual_field_name(target_lyr, "Label")
        user_lbl_col = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
        f_len = self.resolve_actual_field_name(target_lyr, "Length (Scaled) (m)")
        f_zs = self.resolve_actual_field_name(target_lyr, "Start Elev (m)")
        f_ze = self.resolve_actual_field_name(target_lyr, "Stop Elev (m)")
        user_zs_col = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
        user_ze_col = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""

        idx_len = target_lyr.fields().indexFromName(f_len) if f_len in f_names else -1
        idx_zs = target_lyr.fields().indexFromName(f_zs) if f_zs in f_names else -1
        idx_ze = target_lyr.fields().indexFromName(f_ze) if f_ze in f_names else -1
        idx_user_zs = target_lyr.fields().indexFromName(user_zs_col) if (user_zs_col and user_zs_col in f_names) else -1
        idx_user_ze = target_lyr.fields().indexFromName(user_ze_col) if (user_ze_col and user_ze_col in f_names) else -1

        was_editing = target_lyr.isEditable()
        if not was_editing:
            target_lyr.startEditing()

        updated_records = []
        same_lyr_fids = [int(m["fid"]) for m in fid_or_label_matches if m.get("same_layer", False) and m.get("fid") is not None]
        feat_iter = (
            target_lyr.getFeatures(QgsFeatureRequest().setFilterFids(same_lyr_fids))
            if (same_lyr_fids and len(same_lyr_fids) == len(fid_or_label_matches))
            else target_lyr.getFeatures()
        )
        self._is_updating_layers = True
        target_lyr.blockSignals(True)
        try:
            for feat in feat_iter:
                if not feat.hasGeometry() or feat.geometry().isEmpty():
                    continue
                fid = int(feat.id())
                p_lbl = ""
                if f_lbl in f_names:
                    p_lbl = self.safe_str(feat[f_lbl], "")
                if not p_lbl and user_lbl_col and user_lbl_col in f_names:
                    p_lbl = self.safe_str(feat[user_lbl_col], "")
                if not p_lbl:
                    p_lbl = f"P_{fid}"

                match_spec = None
                for m in fid_or_label_matches:
                    if (m.get("fid") == fid and m.get("same_layer", False)) or (
                        m.get("label") and p_lbl.strip().upper() == str(m["label"]).strip().upper()
                    ):
                        match_spec = m
                        break
                if match_spec is None:
                    continue

                geom = QgsGeometry(feat.geometry())
                if geom.isMultipart():
                    try:
                        merged = geom.mergeLines()
                        if merged and not merged.isEmpty():
                            geom = merged
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts = [QgsPointXY(v.x(), v.y()) for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                if len(verts) < 2:
                    continue

                actual_is_start = bool(match_spec.get("is_start", False))
                if match_spec.get("override_verts_target_crs") is not None:
                    verts = [QgsPointXY(pt.x(), pt.y()) for pt in match_spec["override_verts_target_crs"]]
                elif kind == "node":
                    if orig_pt_in_target_crs is not None:
                        d0 = math.hypot(verts[0].x() - orig_pt_in_target_crs.x(), verts[0].y() - orig_pt_in_target_crs.y())
                        d1 = math.hypot(verts[-1].x() - orig_pt_in_target_crs.x(), verts[-1].y() - orig_pt_in_target_crs.y())
                        actual_is_start = (d0 <= d1)
                    if actual_is_start:
                        verts[0] = QgsPointXY(new_pt_in_target_crs.x(), new_pt_in_target_crs.y())
                    else:
                        verts[-1] = QgsPointXY(new_pt_in_target_crs.x(), new_pt_in_target_crs.y())
                elif kind == "bend":
                    v_idx = int(match_spec.get("v_idx", 1))
                    if orig_pt_in_target_crs is not None and len(verts) > 2:
                        v_idx = min(
                            range(1, len(verts) - 1),
                            key=lambda idx: math.hypot(verts[idx].x() - orig_pt_in_target_crs.x(), verts[idx].y() - orig_pt_in_target_crs.y())
                        )
                    if 0 < v_idx < len(verts) - 1:
                        verts[v_idx] = QgsPointXY(new_pt_in_target_crs.x(), new_pt_in_target_crs.y())
                elif kind == "add_bend":
                    ins_after = int(match_spec.get("insert_after_idx", 0))
                    if orig_pt_in_target_crs is not None and len(verts) >= 2:
                        best_seg_i = ins_after
                        best_seg_d = float("inf")
                        for seg_i in range(len(verts) - 1):
                            d_seg, _, _, _ = _pt_seg_proj(
                                orig_pt_in_target_crs.x(), orig_pt_in_target_crs.y(),
                                verts[seg_i].x(), verts[seg_i].y(),
                                verts[seg_i + 1].x(), verts[seg_i + 1].y()
                            )
                            if d_seg < best_seg_d:
                                best_seg_d = d_seg
                                best_seg_i = seg_i
                        ins_after = best_seg_i
                    ins_pos = max(1, min(len(verts), ins_after + 1))
                    verts.insert(ins_pos, QgsPointXY(new_pt_in_target_crs.x(), new_pt_in_target_crs.y()))

                new_geom = QgsGeometry.fromPolylineXY(verts)
                if is_multi:
                    new_geom.convertToMultiType()
                target_lyr.changeGeometry(fid, new_geom)

                geom_work = QgsGeometry.fromPolylineXY(verts)
                if xf_to_work:
                    try:
                        geom_work.transform(xf_to_work)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                new_len_m = round(float(geom_work.length()), 3)
                verts_work = [[round(v.x(), 3), round(v.y(), 3)] for v in geom_work.vertices()]

                if idx_len >= 0:
                    target_lyr.changeAttributeValue(fid, idx_len, new_len_m)

                if kind == "node" and new_dem_elev is not None:
                    elev_val = round(float(new_dem_elev), 2)
                    if actual_is_start:
                        if idx_zs >= 0:
                            target_lyr.changeAttributeValue(fid, idx_zs, elev_val)
                        if idx_user_zs >= 0 and idx_user_zs != idx_zs:
                            target_lyr.changeAttributeValue(fid, idx_user_zs, elev_val)
                    else:
                        if idx_ze >= 0:
                            target_lyr.changeAttributeValue(fid, idx_ze, elev_val)
                        if idx_user_ze >= 0 and idx_user_ze != idx_ze:
                            target_lyr.changeAttributeValue(fid, idx_user_ze, elev_val)

                updated_records.append({
                    "fid": fid,
                    "label": p_lbl,
                    "new_length": new_len_m,
                    "verts_work": verts_work,
                    "verts_lyr": [QgsPointXY(pt.x(), pt.y()) for pt in verts],
                    "is_start": actual_is_start
                })
        finally:
            target_lyr.blockSignals(False)
            if not was_editing:
                if not target_lyr.commitChanges():
                    target_lyr.rollBack()
            self._is_updating_layers = False
        target_lyr.triggerRepaint()
        return updated_records

    # ==========================================================================
    # Regarding Copyright and Strict Warning - The cloud computation API, backend
    # algorithms, and user credentials are proprietary services. Sharing API
    # credentials, automated abuse, or unauthorized access to the cloud backend is
    # prohibited and may result in account suspension and legal action.
    # (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
    # ==========================================================================
    def _update_undo_redo_buttons(self):
        """Updates enabled state and tooltips of the Undo (Ctrl+Z) and Redo (Ctrl+Y) buttons."""
        try:
            if hasattr(self, "btn_undo_shift") and self.btn_undo_shift is not None:
                n_u = len(self._shifter_undo_stack)
                self.btn_undo_shift.setEnabled(n_u > 0)
                self.btn_undo_shift.setText(f"↩ Undo ({n_u})" if n_u > 0 else "↩ Undo")
                if n_u > 0:
                    self.btn_undo_shift.setToolTip(f"Undo: {self._shifter_undo_stack[-1].get('desc', 'last shift')} (Ctrl+Z)")
                else:
                    self.btn_undo_shift.setToolTip("Undo last Node / Bend Shift (Ctrl+Z)")
            if hasattr(self, "btn_redo_shift") and self.btn_redo_shift is not None:
                n_r = len(self._shifter_redo_stack)
                self.btn_redo_shift.setEnabled(n_r > 0)
                self.btn_redo_shift.setText(f"↪ Redo ({n_r})" if n_r > 0 else "↪ Redo")
                if n_r > 0:
                    self.btn_redo_shift.setToolTip(f"Redo: {self._shifter_redo_stack[-1].get('desc', 'last shift')} (Ctrl+Y)")
                else:
                    self.btn_redo_shift.setToolTip("Redo Node / Bend Shift (Ctrl+Y)")
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def keyPressEvent(self, event):
        try:
            mods = event.modifiers()
            key = event.key()
            if (mods & _QT_CTRL_MOD) and not (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z:
                event.accept()
                self.undo_node_shift()
                return
            if ((mods & _QT_CTRL_MOD) and key == _QT_KEY_Y) or ((mods & _QT_CTRL_MOD) and (mods & _QT_SHIFT_MOD) and key == _QT_KEY_Z):
                event.accept()
                self.redo_node_shift()
                return
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().keyPressEvent(event)

    def _capture_layer_pipe_snapshots(self, target_lyr, target_labels_upper: set) -> list:
        """Captures pure-Python geometry, length, elevation, and valve chainage snapshots for matching pipes on `target_lyr`."""
        if not target_lyr or not target_lyr.isValid() or not target_labels_upper:
            return []
        f_names = target_lyr.fields().names()
        f_lbl = self.resolve_actual_field_name(target_lyr, "Label")
        user_lbl_col = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
        f_len = self.resolve_actual_field_name(target_lyr, "Length (m)")
        if f_len not in f_names:
            f_len = self.resolve_actual_field_name(target_lyr, "Length (Scaled) (m)")
        f_zs = self.resolve_actual_field_name(target_lyr, "Start Elev (m)")
        f_ze = self.resolve_actual_field_name(target_lyr, "Stop Elev (m)")
        f_vc = self.resolve_actual_field_name(target_lyr, "Valve Chainage (m)")
        user_zs_col = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
        user_ze_col = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""

        snaps = []
        try:
            for feat in target_lyr.getFeatures():
                if not feat.hasGeometry() or feat.geometry().isEmpty():
                    continue
                fid = int(feat.id())
                p_lbl = self.safe_str(feat[f_lbl], "") if f_lbl in f_names else ""
                if not p_lbl and user_lbl_col and user_lbl_col in f_names:
                    p_lbl = self.safe_str(feat[user_lbl_col], "")
                if not p_lbl:
                    p_lbl = f"P_{fid}"
                if p_lbl.strip().upper() not in target_labels_upper:
                    continue
                geom = QgsGeometry(feat.geometry())
                try:
                    merged = geom.mergeLines()
                    if merged and not merged.isEmpty():
                        geom = merged
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts_lyr = [[float(v.x()), float(v.y())] for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                len_val = self.safe_float(feat[f_len], round(float(geom.length()), 3)) if f_len in f_names else round(float(geom.length()), 3)
                zs_val = self.safe_float(feat[f_zs], None) if f_zs in f_names else (self.safe_float(feat[user_zs_col], None) if (user_zs_col and user_zs_col in f_names) else None)
                ze_val = self.safe_float(feat[f_ze], None) if f_ze in f_names else (self.safe_float(feat[user_ze_col], None) if (user_ze_col and user_ze_col in f_names) else None)
                vc_val = self.safe_float(feat[f_vc], None) if f_vc in f_names else None
                snaps.append({
                    "fid": fid,
                    "label": p_lbl,
                    "verts_lyr": verts_lyr,
                    "length": len_val,
                    "zs": zs_val,
                    "ze": ze_val,
                    "vc": vc_val
                })
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return snaps

    def _restore_layer_pipe_snapshots(self, target_lyr, snaps: list):
        """Restores saved geometry, length, elevation, and valve chainage snapshots onto `target_lyr`."""
        if not target_lyr or not target_lyr.isValid() or not snaps:
            return
        is_multi = QgsWkbTypes.isMultiType(target_lyr.wkbType())
        f_names = target_lyr.fields().names()
        f_lbl = self.resolve_actual_field_name(target_lyr, "Label")
        user_lbl_col = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
        f_len = self.resolve_actual_field_name(target_lyr, "Length (m)")
        if f_len not in f_names:
            f_len = self.resolve_actual_field_name(target_lyr, "Length (Scaled) (m)")
        f_zs = self.resolve_actual_field_name(target_lyr, "Start Elev (m)")
        f_ze = self.resolve_actual_field_name(target_lyr, "Stop Elev (m)")
        f_vc = self.resolve_actual_field_name(target_lyr, "Valve Chainage (m)")
        user_zs_col = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
        user_ze_col = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""

        idx_len = target_lyr.fields().indexFromName(f_len) if f_len in f_names else -1
        idx_zs = target_lyr.fields().indexFromName(f_zs) if f_zs in f_names else -1
        idx_ze = target_lyr.fields().indexFromName(f_ze) if f_ze in f_names else -1
        idx_vc = target_lyr.fields().indexFromName(f_vc) if f_vc in f_names else -1
        idx_user_zs = target_lyr.fields().indexFromName(user_zs_col) if (user_zs_col and user_zs_col in f_names) else -1
        idx_user_ze = target_lyr.fields().indexFromName(user_ze_col) if (user_ze_col and user_ze_col in f_names) else -1

        snap_by_lbl = {str(s["label"]).strip().upper(): s for s in snaps}
        was_editing = target_lyr.isEditable()
        if not was_editing:
            target_lyr.startEditing()

        target_lyr.blockSignals(True)
        try:
            for feat in target_lyr.getFeatures():
                fid = int(feat.id())
                p_lbl = self.safe_str(feat[f_lbl], "") if f_lbl in f_names else ""
                if not p_lbl and user_lbl_col and user_lbl_col in f_names:
                    p_lbl = self.safe_str(feat[user_lbl_col], "")
                if not p_lbl:
                    p_lbl = f"P_{fid}"
                s = snap_by_lbl.get(p_lbl.strip().upper())
                if s is None:
                    continue
                pts = [QgsPointXY(float(v[0]), float(v[1])) for v in s["verts_lyr"]]
                if len(pts) >= 2:
                    g = QgsGeometry.fromPolylineXY(pts)
                    if is_multi:
                        g.convertToMultiType()
                    target_lyr.changeGeometry(fid, g)
                if idx_len >= 0 and s.get("length") is not None:
                    target_lyr.changeAttributeValue(fid, idx_len, float(s["length"]))
                if s.get("zs") is not None:
                    if idx_zs >= 0:
                        target_lyr.changeAttributeValue(fid, idx_zs, float(s["zs"]))
                    if idx_user_zs >= 0 and idx_user_zs != idx_zs:
                        target_lyr.changeAttributeValue(fid, idx_user_zs, float(s["zs"]))
                if s.get("ze") is not None:
                    if idx_ze >= 0:
                        target_lyr.changeAttributeValue(fid, idx_ze, float(s["ze"]))
                    if idx_user_ze >= 0 and idx_user_ze != idx_ze:
                        target_lyr.changeAttributeValue(fid, idx_user_ze, float(s["ze"]))
                if idx_vc >= 0 and "vc" in s:
                    target_lyr.changeAttributeValue(fid, idx_vc, NULL if s["vc"] is None else float(s["vc"]))
        finally:
            target_lyr.blockSignals(False)

        if not was_editing:
            if not target_lyr.commitChanges():
                target_lyr.rollBack()
        target_lyr.triggerRepaint()

    def _capture_full_layer_state(self, target_lyr) -> list:
        """Captures a complete feature snapshot (geometry vertices + all attribute values) of `target_lyr` for Undo/Redo."""
        if not target_lyr or not target_lyr.isValid():
            return []
        f_names = target_lyr.fields().names()
        state = []
        try:
            for feat in target_lyr.getFeatures():
                if not feat.hasGeometry() or feat.geometry().isEmpty():
                    continue
                geom = QgsGeometry(feat.geometry())
                if geom.isMultipart():
                    try:
                        merged = geom.mergeLines()
                        if merged and not merged.isEmpty():
                            geom = merged
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts = [[float(v.x()), float(v.y())] for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                if len(verts) < 2:
                    continue
                attrs = {}
                for fn in f_names:
                    val = feat[fn]
                    attrs[fn] = None if val == NULL else val
                state.append({
                    "fid": int(feat.id()),
                    "verts": verts,
                    "attrs": attrs
                })
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return state

    def _restore_full_layer_state(self, target_lyr, state: list):
        """Restores `target_lyr` to an exact full-feature snapshot (handling added, split, merged, or deleted pipes)."""
        if not target_lyr or not target_lyr.isValid() or state is None:
            return
        is_multi = QgsWkbTypes.isMultiType(target_lyr.wkbType())
        f_names = target_lyr.fields().names()
        existing_fids = [int(f.id()) for f in target_lyr.getFeatures()]
        state_fids = [int(s["fid"]) for s in state]

        was_ed = target_lyr.isEditable()
        if not was_ed:
            target_lyr.startEditing()
        target_lyr.blockSignals(True)
        try:
            if len(existing_fids) == len(state_fids) and set(existing_fids) == set(state_fids):
                for s in state:
                    fid = int(s["fid"])
                    pts = [QgsPointXY(float(v[0]), float(v[1])) for v in s["verts"]]
                    g = QgsGeometry.fromPolylineXY(pts)
                    if is_multi:
                        g.convertToMultiType()
                    target_lyr.changeGeometry(fid, g)
                    for fn, val in s.get("attrs", {}).items():
                        idx = target_lyr.fields().indexFromName(fn)
                        if idx >= 0:
                            target_lyr.changeAttributeValue(fid, idx, NULL if val is None else val)
            else:
                if existing_fids:
                    target_lyr.deleteFeatures(existing_fids)
                new_feats = []
                for s in state:
                    nf = QgsFeature(target_lyr.fields())
                    pts = [QgsPointXY(float(v[0]), float(v[1])) for v in s["verts"]]
                    g = QgsGeometry.fromPolylineXY(pts)
                    if is_multi:
                        g.convertToMultiType()
                    nf.setGeometry(g)
                    for fn, val in s.get("attrs", {}).items():
                        if fn in f_names and fn.lower() != "fid":
                            idx = target_lyr.fields().indexFromName(fn)
                            if idx >= 0:
                                nf.setAttribute(idx, NULL if val is None else val)
                    new_feats.append(nf)
                if new_feats:
                    target_lyr.addFeatures(new_feats)
        finally:
            target_lyr.blockSignals(False)
        if not was_ed:
            if not target_lyr.commitChanges():
                target_lyr.rollBack()
        target_lyr.updateExtents()
        target_lyr.triggerRepaint()

    def _record_full_modifier_undo_entry(
        self,
        desc_str: str,
        active_lyr,
        base_pipe_lyr,
        active_full_before: list,
        base_full_before: list,
        dia_ov_before: dict,
        geom_ov_before: dict,
        dynamic_recalc: bool = False,
        recalc_action_type: str = "hydraulic_calc",
        excel_pipes_before: str = None
    ):
        active_full_after = self._capture_full_layer_state(active_lyr)
        base_full_after = (
            self._capture_full_layer_state(base_pipe_lyr)
            if (base_pipe_lyr and base_pipe_lyr.isValid() and base_pipe_lyr.id() != active_lyr.id())
            else None
        )
        excel_pipes_after = self.txt_excel_pipes.toPlainText() if hasattr(self, "txt_excel_pipes") else None
        self._shifter_undo_stack.append({
            "kind": "full_layer_mod",
            "desc": desc_str,
            "dynamic_recalc": bool(dynamic_recalc),
            "recalc_action_type": str(recalc_action_type or "hydraulic_calc"),
            "active_lyr_id": active_lyr.id() if (active_lyr and active_lyr.isValid()) else "",
            "base_lyr_id": base_pipe_lyr.id() if (base_pipe_lyr and base_pipe_lyr.isValid()) else "",
            "active_full_before": active_full_before,
            "active_full_after": active_full_after,
            "base_full_before": base_full_before,
            "base_full_after": base_full_after,
            "dia_ov_before": dict(dia_ov_before or {}),
            "dia_ov_after": dict(self.map_click_dia_overrides),
            "excel_pipes_before": excel_pipes_before,
            "excel_pipes_after": excel_pipes_after,
            "geom_overrides_before": {k: dict(v, verts=[list(pt) for pt in v.get("verts", [])]) for k, v in (geom_ov_before or {}).items()},
            "geom_overrides_after": {k: dict(v, verts=[list(pt) for pt in v.get("verts", [])]) for k, v in self._shifter_geom_overrides.items()},
        })
        if len(self._shifter_undo_stack) > 80:
            self._shifter_undo_stack.pop(0)
        self._shifter_redo_stack.clear()
        self._update_undo_redo_buttons()

    def _apply_undo_or_redo_entry(self, entry: dict, is_undo: bool):
        self._is_updating_layers = True
        try:
            self._apply_undo_or_redo_entry_impl(entry, is_undo)
        finally:
            self._is_updating_layers = False

    def _apply_undo_or_redo_entry_impl(self, entry: dict, is_undo: bool):
        self.clear_highlight()
        proj = QgsProject.instance()
        active_lyr = proj.mapLayer(entry.get("active_lyr_id", "")) or self.get_active_pipe_layer()
        base_pipe_lyr = proj.mapLayer(entry.get("base_lyr_id", "")) or self.cmb_pipes.currentLayer()
        source_layer = proj.mapLayer(entry.get("source_lyr_id", "")) or self.cmb_sources.currentLayer()

        geom_ov_state = entry.get("geom_overrides_before") if is_undo else entry.get("geom_overrides_after")
        self._shifter_geom_overrides = {
            k: dict(v, verts=[list(pt) for pt in v.get("verts", [])])
            for k, v in (geom_ov_state or {}).items()
        }

        if entry.get("kind") == "full_layer_mod":
            dia_ov = entry.get("dia_ov_before") if is_undo else entry.get("dia_ov_after")
            if dia_ov is not None:
                self.map_click_dia_overrides = dict(dia_ov)
                self.custom_label_dia_map = dict(dia_ov)
            ex_txt = entry.get("excel_pipes_before") if is_undo else entry.get("excel_pipes_after")
            if ex_txt is not None and hasattr(self, "txt_excel_pipes"):
                self.txt_excel_pipes.setPlainText(ex_txt)
            act_state = entry.get("active_full_before") if is_undo else entry.get("active_full_after")
            base_state = entry.get("base_full_before") if is_undo else entry.get("base_full_after")
            if active_lyr and active_lyr.isValid() and act_state is not None:
                self._restore_full_layer_state(active_lyr, act_state)
            if base_pipe_lyr and base_pipe_lyr.isValid() and base_state is not None and (not active_lyr or base_pipe_lyr.id() != active_lyr.id()):
                self._restore_full_layer_state(base_pipe_lyr, base_state)
            self._cached_calc_state = None
            self._update_undo_redo_buttons()
            action_word = "Undid" if is_undo else "Redid"
            desc_txt = entry.get("desc", "Alignment Modifier Edit")
            if entry.get("dynamic_recalc", False):
                if active_lyr and active_lyr.isValid():
                    self.apply_flow_arrow_style(active_lyr)
                self.log_info(f"↩ {action_word} {desc_txt}. Syncing cloud hydraulics...")
                self._schedule_interactive_cloud_recalc(
                    action_type=entry.get("recalc_action_type", "valve_add"),
                    use_cached_network=False,
                    strict_gatekeeper=True,
                    modifier_action=f"{action_word} {desc_txt}",
                    delay_ms=250
                )
            else:
                self._enter_non_dynamic_edit_state(
                    active_lyr,
                    f"↩ {action_word} {desc_txt}. Click Re-Calculate Modified Network when ready."
                )
            return

        active_snaps = entry["active_before"] if is_undo else entry["active_after"]
        base_snaps = entry["base_before"] if is_undo else entry["base_after"]
        src_snaps = entry["sources_before"] if is_undo else entry["sources_after"]
        cached_pipes = entry["cached_pipes_before"] if is_undo else entry["cached_pipes_after"]
        cached_sources = entry["cached_sources_before"] if is_undo else entry["cached_sources_after"]

        if active_lyr and active_lyr.isValid():
            self._restore_layer_pipe_snapshots(active_lyr, active_snaps)
        if base_pipe_lyr and base_pipe_lyr.isValid() and (not active_lyr or base_pipe_lyr.id() != active_lyr.id()):
            self._restore_layer_pipe_snapshots(base_pipe_lyr, base_snaps)

        if source_layer and source_layer.isValid() and src_snaps:
            try:
                was_s_ed = source_layer.isEditable()
                if not was_s_ed:
                    source_layer.startEditing()
                is_s_multi = QgsWkbTypes.isMultiType(source_layer.wkbType())
                for ss in src_snaps:
                    sg = QgsGeometry.fromPointXY(QgsPointXY(float(ss["x"]), float(ss["y"])))
                    if is_s_multi:
                        sg.convertToMultiType()
                    source_layer.changeGeometry(int(ss["fid"]), sg)
                if not was_s_ed:
                    if not source_layer.commitChanges():
                        source_layer.rollBack()
                source_layer.triggerRepaint()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        if self._cached_calc_state is not None and cached_pipes is not None:
            self._cached_calc_state["healed_pipes_payload"] = [
                dict(hp, verts=[list(v) for v in hp.get("verts", [])]) for hp in cached_pipes
            ]
            if cached_sources is not None:
                self._cached_calc_state["sources_payload"] = [dict(sp) for sp in cached_sources]
            if entry.get("kind") == "node":
                self._cached_calc_state["needs_chak_rejoin"] = True
            else:
                total_len = sum(float(hp.get("length", 0.0)) for hp in self._cached_calc_state.get("healed_pipes_payload", []))
                if "join_res" in self._cached_calc_state:
                    self._cached_calc_state["join_res"]["total_length_m"] = round(total_len, 3)

        self._update_undo_redo_buttons()
        action_word = "Undid" if is_undo else "Redid"
        desc_txt = entry.get("desc", "Node/Bend Shift")
        self.log_info(f"↩ {action_word} {desc_txt}. Syncing cloud hydraulics & updating labels...")
        self._schedule_interactive_cloud_recalc(
            action_type=entry.get("recalc_action_type", "hydraulic_calc"),
            use_cached_network=(self._cached_calc_state is not None),
            strict_gatekeeper=True,
            modifier_action=f"{action_word} {desc_txt}"
        )

    def undo_node_shift(self):
        """Undoes the most recent Alignment Modifier / Node Shifter action (Ctrl+Z) and recalculates."""
        if not self._shifter_undo_stack:
            _get_iface().messageBar().pushMessage(LOG_TAG, "Nothing to undo in Alignment Modifier history.", level=_MSG_INFO, duration=2)
            return
        entry = self._shifter_undo_stack.pop()
        self._shifter_redo_stack.append(entry)
        self._apply_undo_or_redo_entry(entry, is_undo=True)

    def redo_node_shift(self):
        """Redoes the most recently undone Alignment Modifier / Node Shifter action (Ctrl+Y) and recalculates."""
        if not self._shifter_redo_stack:
            _get_iface().messageBar().pushMessage(LOG_TAG, "Nothing to redo in Alignment Modifier history.", level=_MSG_INFO, duration=2)
            return
        entry = self._shifter_redo_stack.pop()
        self._shifter_undo_stack.append(entry)
        self._apply_undo_or_redo_entry(entry, is_undo=False)

    def _schedule_interactive_cloud_recalc(
        self,
        action_type="map_click_dia",
        clicked_pipe_label=None,
        clicked_pipe_dia=None,
        use_cached_network=True,
        delay_ms=350,
        strict_gatekeeper=False,
        modifier_action=None
    ):
        """
        Debounces and coalesces interactive map edits (Node Shifter, Reconnect, Add/Remove Junction,
        Draw/Remove Pipe, Undo/Redo, Map Click Diameter Tool) into a single non-blocking QgsTask call.
        """
        prev_q = self._queued_calc_request or {}
        self._queued_calc_request = {
            "action_type": action_type or prev_q.get("action_type", "map_click_dia"),
            "clicked_pipe_label": clicked_pipe_label if clicked_pipe_label is not None else prev_q.get("clicked_pipe_label"),
            "clicked_pipe_dia": clicked_pipe_dia if clicked_pipe_dia is not None else prev_q.get("clicked_pipe_dia"),
            "use_cached_network": bool(use_cached_network),
            "strict_gatekeeper": bool(strict_gatekeeper or prev_q.get("strict_gatekeeper", False)),
            "modifier_action": modifier_action or prev_q.get("modifier_action")
        }
        if hasattr(self, "_interactive_recalc_timer") and self._interactive_recalc_timer is not None:
            self._interactive_recalc_timer.start(max(50, int(delay_ms)))
        elif not self.is_calculating:
            self._flush_queued_cloud_recalc()

    def _flush_queued_cloud_recalc(self):
        """Fires the coalesced Cloud Run calculation if no background task is currently in flight."""
        if self.is_calculating or self._queued_calc_request is None:
            return
        if getattr(self, "node_shifter_tool", None) is not None and getattr(self.node_shifter_tool, "_grab_state", None) is not None:
            if hasattr(self, "_interactive_recalc_timer") and self._interactive_recalc_timer is not None:
                self._interactive_recalc_timer.start(300)
            return
        req = self._queued_calc_request
        self._queued_calc_request = None
        self.start_async_calculation(
            action_type=req.get("action_type", "map_click_dia"),
            clicked_pipe_label=req.get("clicked_pipe_label"),
            clicked_pipe_dia=req.get("clicked_pipe_dia"),
            use_cached_network=req.get("use_cached_network", True),
            strict_gatekeeper=req.get("strict_gatekeeper", False),
            modifier_action=req.get("modifier_action")
        )

    def apply_shifted_node_or_bend_and_recalc(self, grab_info: dict, new_pt_lyr: QgsPointXY):
        if grab_info.get("kind") == "valve":
            self._slide_valve_on_pipe_and_recalc(int(grab_info["fid"]), grab_info.get("label", "Pipe"), new_pt_lyr)
            return
        # Guard against snapping a shifted node onto another existing network node (prevents zero-length pipes/loops)
        active_chk = self.get_active_pipe_layer()
        if grab_info.get("kind") == "node" and _is_qgis_obj_alive(active_chk):
            snap_guard = max(float(self.spn_node_snap.value()) if hasattr(self, "spn_node_snap") else 0.6, 0.5)
            orig_pt_chk = grab_info.get("orig_pt_lyr")
            for ft_c in active_chk.getFeatures():
                g_c = ft_c.geometry()
                if not g_c or g_c.isEmpty():
                    continue
                vs_c = [QgsPointXY(v.x(), v.y()) for v in g_c.vertices()]
                if len(vs_c) < 2:
                    continue
                for ep in (vs_c[0], vs_c[-1]):
                    if orig_pt_chk is not None and math.hypot(ep.x() - orig_pt_chk.x(), ep.y() - orig_pt_chk.y()) <= snap_guard:
                        continue
                    if math.hypot(ep.x() - new_pt_lyr.x(), ep.y() - new_pt_lyr.y()) <= snap_guard:
                        self.log_error("Can't snap to other Node. Choose an open location.", show_popup=True)
                        return
        # Record physical (x, y) of any valves on affected pipes before geometry update so chainage re-projects cleanly
        self._pre_shift_valve_pts = {}
        if _is_qgis_obj_alive(active_chk):
            f_vt = self.resolve_actual_field_name(active_chk, "Valve Type")
            f_vc = self.resolve_actual_field_name(active_chk, "Valve Chainage (m)")
            f_lbl = self.resolve_actual_field_name(active_chk, "Label")
            if f_vt in active_chk.fields().names() and f_vc in active_chk.fields().names():
                for ft_v in active_chk.getFeatures():
                    if self.safe_str(ft_v[f_vt], "").strip():
                        ch_old = self.safe_float(ft_v[f_vc], None)
                        if ch_old is not None and ft_v.geometry() and not ft_v.geometry().isEmpty():
                            vp_g = ft_v.geometry().interpolate(ch_old)
                            if vp_g and not vp_g.isEmpty():
                                lbl_k = self.safe_str(ft_v[f_lbl], f"P_{ft_v.id()}").strip().upper() if f_lbl in active_chk.fields().names() else str(ft_v.id())
                                self._pre_shift_valve_pts[lbl_k] = QgsGeometry(vp_g)
        """
        Applies a vertex shift (Terminal Node move, Intermediate Bend move, or '+' New Bend insertion)
        to the active & base pipe layers (and Source layer if a Source node was moved), records an Undo/Redo
        snapshot (Ctrl+Z / Ctrl+Y), samples DEM ground elevation if a Terminal Node moved, updates connected
        pipe lengths & cached network state, and schedules a debounced Cloud Run hydraulic recalculation.
        """
        if not self.check_tool_permission_with_alert("node_shifter", force_refresh=False):
            return

        active_lyr = grab_info.get("layer") or self.get_active_pipe_layer()
        if not active_lyr or not active_lyr.isValid():
            return

        kind = grab_info.get("kind", "node")
        orig_pt_lyr = grab_info.get("orig_pt_lyr") or new_pt_lyr
        proj = QgsProject.instance()
        base_pipe_lyr = self.cmb_pipes.currentLayer()
        dem_layer = self.cmb_dem.currentLayer()
        source_layer = self.cmb_sources.currentLayer()
        chak_layer = self.cmb_chaks.currentLayer()

        # Transform new_pt_lyr and orig_pt_lyr to work_crs
        pt_work = QgsPointXY(new_pt_lyr.x(), new_pt_lyr.y())
        orig_pt_work = QgsPointXY(orig_pt_lyr.x(), orig_pt_lyr.y())
        if active_lyr.crs().isValid() and self.work_crs.isValid() and active_lyr.crs() != self.work_crs:
            try:
                xf_act_to_work = QgsCoordinateTransform(active_lyr.crs(), self.work_crs, proj)
                pt_work = xf_act_to_work.transform(pt_work)
                orig_pt_work = xf_act_to_work.transform(orig_pt_work)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        new_dem_elev = None
        if kind == "node" and dem_layer and dem_layer.isValid():
            xf_work_to_dem = (
                QgsCoordinateTransform(self.work_crs, dem_layer.crs(), proj)
                if (self.work_crs.isValid() and dem_layer.crs().isValid() and self.work_crs != dem_layer.crs())
                else None
            )
            new_dem_elev = self.sample_dem_elevation(dem_layer, xf_work_to_dem, pt_work)

        if kind == "node":
            matches_active = [
                {
                    "fid": cp["fid"],
                    "label": cp["label"],
                    "is_start": cp["is_start"],
                    "same_layer": True
                }
                for cp in grab_info.get("connected_pipes", [])
            ]
        else:
            matches_active = [{
                "fid": grab_info.get("fid"),
                "label": grab_info.get("label"),
                "v_idx": grab_info.get("v_idx", 1),
                "insert_after_idx": grab_info.get("insert_after_idx", 0),
                "same_layer": True
            }]

        target_labels_upper = {str(m["label"]).strip().upper() for m in matches_active if m.get("label")}
        active_before = self._capture_layer_pipe_snapshots(active_lyr, target_labels_upper)
        base_before = (
            self._capture_layer_pipe_snapshots(base_pipe_lyr, target_labels_upper)
            if (base_pipe_lyr and base_pipe_lyr.isValid() and base_pipe_lyr.id() != active_lyr.id())
            else []
        )
        cached_pipes_before = (
            [dict(hp, verts=[list(v) for v in hp.get("verts", [])]) for hp in self._cached_calc_state.get("healed_pipes_payload", [])]
            if self._cached_calc_state is not None else None
        )
        cached_sources_before = (
            [dict(sp) for sp in self._cached_calc_state.get("sources_payload", [])]
            if self._cached_calc_state is not None else None
        )
        geom_overrides_before = {
            k: dict(v, verts=[list(pt) for pt in v.get("verts", [])])
            for k, v in self._shifter_geom_overrides.items()
        }

        updated_recs = self._update_layer_pipe_geometry_and_attrs(
            active_lyr, matches_active, new_pt_lyr, kind, new_dem_elev=new_dem_elev, orig_pt_in_target_crs=orig_pt_lyr
        )

        # If active_lyr is a generated '_Calculated' layer, also keep base_pipe_lyr in sync!
        if base_pipe_lyr and base_pipe_lyr.isValid() and base_pipe_lyr.id() != active_lyr.id():
            pt_base = QgsPointXY(new_pt_lyr.x(), new_pt_lyr.y())
            orig_base = QgsPointXY(orig_pt_lyr.x(), orig_pt_lyr.y())
            xf_act_to_base = (
                QgsCoordinateTransform(active_lyr.crs(), base_pipe_lyr.crs(), proj)
                if (active_lyr.crs().isValid() and base_pipe_lyr.crs().isValid() and active_lyr.crs() != base_pipe_lyr.crs())
                else None
            )
            if xf_act_to_base:
                try:
                    pt_base = xf_act_to_base.transform(pt_base)
                    orig_base = xf_act_to_base.transform(orig_base)
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            matches_base = [dict(m, same_layer=False) for m in matches_active]
            self._update_layer_pipe_geometry_and_attrs(
                base_pipe_lyr, matches_base, pt_base, kind, new_dem_elev=new_dem_elev, orig_pt_in_target_crs=orig_base
            )

        # If a terminal node was shifted and a Source Point in source_layer was snapped to it, shift the Source Point too
        snap_tol = max(float(self.spn_node_snap.value()), 0.60) if hasattr(self, "spn_node_snap") else 0.60
        sources_before = []
        sources_after = []
        if kind == "node" and source_layer and source_layer.isValid():
            try:
                xf_work_to_src = (
                    QgsCoordinateTransform(self.work_crs, source_layer.crs(), proj)
                    if (self.work_crs.isValid() and source_layer.crs().isValid() and self.work_crs != source_layer.crs())
                    else None
                )
                orig_src_pt = xf_work_to_src.transform(orig_pt_work) if xf_work_to_src else orig_pt_work
                new_src_pt = xf_work_to_src.transform(pt_work) if xf_work_to_src else pt_work
                src_tol = (snap_tol * 2.5 / 111320.0) if (source_layer.crs().isValid() and source_layer.crs().mapUnits() != _DIST_METERS) else (snap_tol * 2.5)
                matched_sfids = []
                for sf in source_layer.getFeatures():
                    if sf.hasGeometry() and not sf.geometry().isEmpty():
                        for sv in sf.geometry().vertices():
                            if math.hypot(sv.x() - orig_src_pt.x(), sv.y() - orig_src_pt.y()) <= src_tol:
                                matched_sfids.append(int(sf.id()))
                                sources_before.append({"fid": int(sf.id()), "x": float(sv.x()), "y": float(sv.y())})
                                sources_after.append({"fid": int(sf.id()), "x": float(new_src_pt.x()), "y": float(new_src_pt.y())})
                            break
                if matched_sfids:
                    was_s_edit = source_layer.isEditable()
                    if not was_s_edit:
                        source_layer.startEditing()
                    is_s_multi = QgsWkbTypes.isMultiType(source_layer.wkbType())
                    for sfid in matched_sfids:
                        sg = QgsGeometry.fromPointXY(QgsPointXY(new_src_pt.x(), new_src_pt.y()))
                        if is_s_multi:
                            sg.convertToMultiType()
                        source_layer.changeGeometry(sfid, sg)
                    if not was_s_edit:
                        if not source_layer.commitChanges():
                            source_layer.rollBack()
                    source_layer.triggerRepaint()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        # Record shifted geometries in _shifter_geom_overrides so full 'Calculate Hydraulics' runs also preserve them
        for r in updated_recs:
            lu = str(r["label"]).strip().upper()
            prev_ov = self._shifter_geom_overrides.get(lu, {})
            ov_entry = {
                "verts": [list(v) for v in r["verts_work"]],
                "length": float(r["new_length"]),
                "elev_start": prev_ov.get("elev_start"),
                "elev_end": prev_ov.get("elev_end")
            }
            if kind == "node" and new_dem_elev is not None:
                if r["is_start"]:
                    ov_entry["elev_start"] = round(float(new_dem_elev), 3)
                else:
                    ov_entry["elev_end"] = round(float(new_dem_elev), 3)
            self._shifter_geom_overrides[lu] = ov_entry

        # Update _cached_calc_state so both cached and non-cached runs have the exact updated geometry, length & elevation!
        if self._cached_calc_state is not None and updated_recs:
            rec_by_lbl = {str(r["label"]).strip().upper(): r for r in updated_recs}
            for hp in self._cached_calc_state.get("healed_pipes_payload", []):
                hp_lbl = str(hp.get("label", "")).strip().upper()
                hp_orig = str(hp.get("orig_label", "")).strip().upper()
                rec = rec_by_lbl.get(hp_lbl) or rec_by_lbl.get(hp_orig)
                if rec is not None:
                    hp["verts"] = [list(v) for v in rec["verts_work"]]
                    hp["length"] = float(rec["new_length"])
                    if kind == "node" and new_dem_elev is not None:
                        if rec["is_start"]:
                            hp["elev_start"] = round(float(new_dem_elev), 3)
                        else:
                            hp["elev_end"] = round(float(new_dem_elev), 3)
                elif kind == "node" and len(hp.get("verts", [])) >= 2:
                    d0 = math.hypot(hp["verts"][0][0] - orig_pt_work.x(), hp["verts"][0][1] - orig_pt_work.y())
                    d1 = math.hypot(hp["verts"][-1][0] - orig_pt_work.x(), hp["verts"][-1][1] - orig_pt_work.y())
                    if d0 <= snap_tol * 1.5 and d0 <= d1:
                        hp["verts"][0] = [round(pt_work.x(), 3), round(pt_work.y(), 3)]
                        hp["length"] = round(_poly_len_2d(hp["verts"]), 3)
                        if new_dem_elev is not None:
                            hp["elev_start"] = round(float(new_dem_elev), 3)
                    elif d1 <= snap_tol * 1.5:
                        hp["verts"][-1] = [round(pt_work.x(), 3), round(pt_work.y(), 3)]
                        hp["length"] = round(_poly_len_2d(hp["verts"]), 3)
                        if new_dem_elev is not None:
                            hp["elev_end"] = round(float(new_dem_elev), 3)

            if kind == "node":
                for sp in self._cached_calc_state.get("sources_payload", []):
                    if math.hypot(float(sp.get("x", 0.0)) - orig_pt_work.x(), float(sp.get("y", 0.0)) - orig_pt_work.y()) <= snap_tol * 2.5:
                        sp["x"] = round(pt_work.x(), 3)
                        sp["y"] = round(pt_work.y(), 3)

                self._cached_calc_state["needs_chak_rejoin"] = True
            else:
                total_len = sum(float(hp.get("length", 0.0)) for hp in self._cached_calc_state.get("healed_pipes_payload", []))
                if "join_res" in self._cached_calc_state:
                    self._cached_calc_state["join_res"]["total_length_m"] = round(total_len, 3)

        # Re-project any valves on shifted pipes BEFORE capturing post-shift undo snapshots so Redo preserves re-projected Valve Chainage (m)
        if getattr(self, "_pre_shift_valve_pts", None) and _is_qgis_obj_alive(active_lyr):
            f_vc_nm = self.resolve_actual_field_name(active_lyr, "Valve Chainage (m)")
            f_lb_nm = self.resolve_actual_field_name(active_lyr, "Label")
            if f_vc_nm in active_lyr.fields().names() and f_lb_nm in active_lyr.fields().names():
                i_vc = active_lyr.fields().indexFromName(f_vc_nm)
                i_lb = active_lyr.fields().indexFromName(f_lb_nm)
                was_ed_vc = active_lyr.isEditable()
                if not was_ed_vc:
                    active_lyr.startEditing()
                for ft_vc in active_lyr.getFeatures():
                    lk = self.safe_str(ft_vc[i_lb], f"P_{ft_vc.id()}").strip().upper()
                    vp_old = self._pre_shift_valve_pts.get(lk)
                    if vp_old is not None and ft_vc.geometry() and not ft_vc.geometry().isEmpty():
                        _, new_ch = _exact_polyline_chainage_2d(ft_vc.geometry(), vp_old.asPoint())
                        clamped_ch = round(max(0.0, min(ft_vc.geometry().length(), float(new_ch))), 2)
                        active_lyr.changeAttributeValue(ft_vc.id(), i_vc, clamped_ch)
                if not was_ed_vc and not active_lyr.commitChanges():
                    active_lyr.rollBack()
            self._pre_shift_valve_pts = {}

        active_after = self._capture_layer_pipe_snapshots(active_lyr, target_labels_upper)
        base_after = (
            self._capture_layer_pipe_snapshots(base_pipe_lyr, target_labels_upper)
            if (base_pipe_lyr and base_pipe_lyr.isValid() and base_pipe_lyr.id() != active_lyr.id())
            else []
        )
        cached_pipes_after = (
            [dict(hp, verts=[list(v) for v in hp.get("verts", [])]) for hp in self._cached_calc_state.get("healed_pipes_payload", [])]
            if self._cached_calc_state is not None else None
        )
        cached_sources_after = (
            [dict(sp) for sp in self._cached_calc_state.get("sources_payload", [])]
            if self._cached_calc_state is not None else None
        )
        geom_overrides_after = {
            k: dict(v, verts=[list(pt) for pt in v.get("verts", [])])
            for k, v in self._shifter_geom_overrides.items()
        }

        pipe_names = ", ".join(r["label"] for r in updated_recs) if updated_recs else grab_info.get("label", "Pipe")
        desc_str = f"Shift Node ({pipe_names})" if kind == "node" else (f"Add Bend ({pipe_names})" if kind == "add_bend" else f"Shift Bend ({pipe_names})")
        self._shifter_undo_stack.append({
            "kind": kind,
            "desc": desc_str,
            "active_lyr_id": active_lyr.id(),
            "base_lyr_id": base_pipe_lyr.id() if (base_pipe_lyr and base_pipe_lyr.isValid()) else "",
            "source_lyr_id": source_layer.id() if (source_layer and source_layer.isValid()) else "",
            "active_before": active_before,
            "active_after": active_after,
            "base_before": base_before,
            "base_after": base_after,
            "sources_before": sources_before,
            "sources_after": sources_after,
            "cached_pipes_before": cached_pipes_before,
            "cached_pipes_after": cached_pipes_after,
            "cached_sources_before": cached_sources_before,
            "cached_sources_after": cached_sources_after,
            "geom_overrides_before": geom_overrides_before,
            "geom_overrides_after": geom_overrides_after
        })
        if len(self._shifter_undo_stack) > 100:
            self._shifter_undo_stack.pop(0)
        self._shifter_redo_stack.clear()
        self._update_undo_redo_buttons()

        if kind == "node":
            elev_txt = f"{new_dem_elev:.2f} m" if new_dem_elev is not None else "unchanged (no DEM)"
            self.log_info(
                f"Shifted Node to ({pt_work.x():.2f}, {pt_work.y():.2f}) | New Elev Z = {elev_txt} | Updated: {pipe_names} (Ctrl+Z to Undo)."
            )
        else:
            act_verb = "Added bend on" if kind == "add_bend" else "Shifted bend on"
            new_l = updated_recs[0]["new_length"] if updated_recs else 0.0
            p_lbl = grab_info.get("label", "Pipe")
            self.log_info(f"{act_verb} Pipe {p_lbl} | New L = {new_l:.2f} m (Ctrl+Z to Undo).")

        self._schedule_interactive_cloud_recalc(
            action_type="node_shifter",
            use_cached_network=False,
            delay_ms=300,
            strict_gatekeeper=True,
            modifier_action="Node Shifter"
        )

    def _sync_pipe_dia_in_excel_paste_box(self, pipe_label: str, new_dia: float):
        """
        If `pipe_label` is present in `1. Paste Pipe Diameters from Excel` (`self.txt_excel_pipes`),
        updates that line's diameter in-place so the Excel paste box never overwrites a Map Click Diameter change!
        """
        raw_txt = self.txt_excel_pipes.toPlainText()
        if not raw_txt.strip():
            return
        target_up = pipe_label.strip().upper()
        new_lines = []
        changed = False
        for line in raw_txt.splitlines():
            s_line = line.strip()
            if not s_line or re.search(r"start\s*node|pipe\s*id|flow\s*\(lps\)", s_line, re.IGNORECASE):
                new_lines.append(line)
                continue
            cols = [c.strip() for c in (s_line.split("\t") if "\t" in s_line else re.split(r"\s{2,}|,", s_line)) if c.strip()]
            if len(cols) == 1:
                cols = s_line.split()
            if len(cols) >= 2:
                p_lbl = cols[2] if (len(cols) >= 6 and self.is_pure_float(cols[3]) and self.is_pure_float(cols[-1])) else cols[0]
                if p_lbl.strip().upper() == target_up:
                    if "\t" in line:
                        parts = line.split("\t")
                        parts[-1] = f"{new_dia:g}"
                        line = "\t".join(parts)
                    else:
                        line = re.sub(r"(\S+)\s*$", f"{new_dia:g}", line)
                    changed = True
            new_lines.append(line)
        if changed:
            self.txt_excel_pipes.setPlainText("\n".join(new_lines))

    def update_single_pipe_diameter_and_recalc(self, layer, fid, pipe_label, chosen_spec):
        if not self.check_tool_permission_with_alert("map_click_dia", force_refresh=False):
            return
        new_dia = float(chosen_spec["id"])
        lbl_up = pipe_label.strip().upper()
        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(layer)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (base_lyr and base_lyr.isValid() and base_lyr.id() != layer.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = dict(self._shifter_geom_overrides)
        excel_pipes_before = self.txt_excel_pipes.toPlainText() if hasattr(self, "txt_excel_pipes") else None

        self.map_click_dia_overrides[lbl_up] = new_dia
        self.custom_label_dia_map[lbl_up] = new_dia
        self._sync_pipe_dia_in_excel_paste_box(pipe_label, new_dia)
        self.chk_reset_dia.setChecked(False)
        user_dia_col = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
        _seen_ids = set()
        for t_lyr in (layer, base_lyr):
            if _is_qgis_obj_alive(t_lyr) and t_lyr.isValid() and t_lyr.id() not in _seen_ids:
                _seen_ids.add(t_lyr.id())
                try:
                    f_d = self.resolve_actual_field_name(t_lyr, "Dia. (mm)")
                    f_l = self.resolve_actual_field_name(t_lyr, "Label")
                    u_l = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
                    idx_d = t_lyr.fields().indexFromName(f_d)
                    idx_ud = t_lyr.fields().indexFromName(user_dia_col) if (user_dia_col and user_dia_col in t_lyr.fields().names()) else -1
                    if idx_d >= 0 or idx_ud >= 0:
                        was_ed = t_lyr.isEditable()
                        if not was_ed:
                            t_lyr.startEditing()
                        for ft in t_lyr.getFeatures():
                            flbl = self.safe_str(ft[f_l], "") if f_l in t_lyr.fields().names() else ""
                            if not flbl and u_l and u_l in t_lyr.fields().names():
                                flbl = self.safe_str(ft[u_l], "")
                            if (t_lyr == layer and int(ft.id()) == int(fid)) or (flbl.strip().upper() == lbl_up):
                                if idx_d >= 0:
                                    t_lyr.changeAttributeValue(int(ft.id()), idx_d, new_dia)
                                if idx_ud >= 0 and idx_ud != idx_d:
                                    t_lyr.changeAttributeValue(int(ft.id()), idx_ud, new_dia)
                        if not was_ed:
                            if not t_lyr.commitChanges():
                                t_lyr.rollBack()
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        self._record_full_modifier_undo_entry(
            f"Change Diameter ({pipe_label} -> {new_dia:g}mm)",
            layer, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before,
            dynamic_recalc=True, recalc_action_type="map_click_dia", excel_pipes_before=excel_pipes_before
        )
        self._schedule_interactive_cloud_recalc(
            action_type="map_click_dia",
            clicked_pipe_label=pipe_label,
            clicked_pipe_dia=new_dia,
            use_cached_network=True,
            delay_ms=250
        )

    def _generate_unique_pipe_labels(self, layer, base_prefix: str, count: int = 1) -> list:
        """Generates `count` unique pipe labels on `layer` that do not collide with any existing pipe label."""
        existing = set()
        if layer and layer.isValid():
            f_lbl = self.resolve_actual_field_name(layer, "Label")
            u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
            f_names = layer.fields().names()
            for ft in layer.getFeatures():
                l1 = self.safe_str(ft[f_lbl], "") if f_lbl in f_names else ""
                l2 = self.safe_str(ft[u_lbl], "") if (u_lbl and u_lbl in f_names) else ""
                if l1:
                    existing.add(l1.strip().upper())
                if l2:
                    existing.add(l2.strip().upper())
        out = []
        sub_n = 1
        while len(out) < count:
            cand = f"{base_prefix}_{sub_n}"
            if cand.upper() not in existing:
                existing.add(cand.upper())
                out.append(cand)
            sub_n += 1
        return out

    def _compute_scaled_length_m(self, layer, pts_lyr: list) -> float:
        if not pts_lyr or len(pts_lyr) < 2:
            return 0.0
        g = QgsGeometry.fromPolylineXY([QgsPointXY(p.x(), p.y()) for p in pts_lyr])
        if layer and layer.crs().isValid() and self.work_crs.isValid() and layer.crs() != self.work_crs:
            try:
                g.transform(QgsCoordinateTransform(layer.crs(), self.work_crs, QgsProject.instance()))
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return round(float(g.length()), 3)

    def _sample_dem_at_layer_point(self, layer, pt_lyr: QgsPointXY):
        dem_layer = self.cmb_dem.currentLayer() if hasattr(self, "cmb_dem") else None
        if not dem_layer or not dem_layer.isValid():
            return None
        xf = (
            QgsCoordinateTransform(layer.crs(), dem_layer.crs(), QgsProject.instance())
            if (layer and layer.crs().isValid() and dem_layer.crs().isValid() and layer.crs() != dem_layer.crs())
            else None
        )
        return self.sample_dem_elevation(dem_layer, xf, pt_lyr)

    def execute_add_junction_and_recalc(self, hit_info: dict):
        ch_chk = float(hit_info.get("chain_d", hit_info.get("chainage_m", 0.0)) or 0.0)
        tot_chk = float(hit_info.get("tot_len", hit_info.get("pipe", {}).get("length", 0.0)) or 0.0)
        self._split_saved_valves = []
        _al_sp = self.get_active_pipe_layer()
        _target_sp_fid = int(hit_info.get("pipe", {}).get("fid", hit_info.get("fid", -1)))
        if _is_qgis_obj_alive(_al_sp) and _target_sp_fid >= 0:
            _fvt = self.resolve_actual_field_name(_al_sp, "Valve Type")
            _fvs = self.resolve_actual_field_name(_al_sp, "Valve Setting (m)")
            _fvc = self.resolve_actual_field_name(_al_sp, "Valve Chainage (m)")
            if _fvt in _al_sp.fields().names() and _fvc in _al_sp.fields().names():
                _ft_sp = _al_sp.getFeature(_target_sp_fid)
                if _ft_sp.isValid() and self.safe_str(_ft_sp[_fvt], "").strip():
                    _vch = self.safe_float(_ft_sp[_fvc], 0.0)
                    _vpg = _ft_sp.geometry().interpolate(_vch)
                    if _vpg and not _vpg.isEmpty():
                        self._split_saved_valves.append({"vt": self.safe_str(_ft_sp[_fvt], ""), "vs": self.safe_float(_ft_sp[_fvs], 0.0) if _fvs in _al_sp.fields().names() else 0.0, "pt": _vpg.asPoint()})
        if tot_chk > 1.0 and (ch_chk < 0.5 or (tot_chk - ch_chk) < 0.5):
            self.log_error("Cannot add a junction within 0.5 m of an existing pipe endpoint.", show_popup=True)
            return
        """Splits a pipe at `hit_info['proj_pt_lyr']` into 2 uniquely labeled segments, samples DEM elevation, and recalculates."""
        active_lyr = self.get_active_pipe_layer()
        if not active_lyr or not active_lyr.isValid():
            return
        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = dict(self._shifter_geom_overrides)

        p = hit_info["pipe"]
        fid = p["fid"]
        orig_lbl = p["label"]
        seg_idx = hit_info["seg_idx"]
        split_pt = hit_info["proj_pt_lyr"]
        verts = p["verts"]

        verts_1 = list(verts[:seg_idx + 1])
        if math.hypot(verts_1[-1].x() - split_pt.x(), verts_1[-1].y() - split_pt.y()) > 1e-3:
            verts_1.append(QgsPointXY(split_pt.x(), split_pt.y()))
        verts_2 = [QgsPointXY(split_pt.x(), split_pt.y())]
        for v in verts[seg_idx + 1:]:
            if math.hypot(v.x() - verts_2[-1].x(), v.y() - verts_2[-1].y()) > 1e-3:
                verts_2.append(QgsPointXY(v.x(), v.y()))

        if len(verts_1) < 2 or len(verts_2) < 2:
            self.log_error("Add Junction: Clicked point is too close to an existing pipe endpoint to split.")
            return

        new_lbls = self._generate_unique_pipe_labels(active_lyr, orig_lbl, count=2)
        lbl_1, lbl_2 = new_lbls[0], new_lbls[1]

        def _split_pipe_on_target_layer(t_lyr, v1_in_act, v2_in_act):
            if not t_lyr or not t_lyr.isValid():
                return
            xf = (
                QgsCoordinateTransform(active_lyr.crs(), t_lyr.crs(), QgsProject.instance())
                if (active_lyr.crs().isValid() and t_lyr.crs().isValid() and active_lyr.crs() != t_lyr.crs())
                else None
            )
            pts1 = [xf.transform(pt) if xf else QgsPointXY(pt.x(), pt.y()) for pt in v1_in_act]
            pts2 = [xf.transform(pt) if xf else QgsPointXY(pt.x(), pt.y()) for pt in v2_in_act]
            j_pt_t = pts1[-1]

            f_names = t_lyr.fields().names()
            f_lbl = self.resolve_actual_field_name(t_lyr, "Label")
            u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
            f_len = self.resolve_actual_field_name(t_lyr, "Length (m)")
            f_zs = self.resolve_actual_field_name(t_lyr, "Start Elev (m)")
            f_ze = self.resolve_actual_field_name(t_lyr, "Stop Elev (m)")
            u_zs = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
            u_ze = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""
            f_dia = self.resolve_actual_field_name(t_lyr, "Dia. (mm)")
            u_dia = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""

            target_feat = None
            for ft in t_lyr.getFeatures():
                fl = self.safe_str(ft[f_lbl], "") if f_lbl in f_names else ""
                if not fl and u_lbl and u_lbl in f_names:
                    fl = self.safe_str(ft[u_lbl], "")
                if not fl:
                    fl = f"P_{int(ft.id())}"
                if (t_lyr.id() == active_lyr.id() and int(ft.id()) == int(fid)) or (fl.strip().upper() == orig_lbl.strip().upper()):
                    target_feat = ft
                    break
            if target_feat is None:
                return

            zs_orig = self.safe_float(target_feat[f_zs], None) if f_zs in f_names else (self.safe_float(target_feat[u_zs], 250.0) if (u_zs and u_zs in f_names) else 250.0)
            ze_orig = self.safe_float(target_feat[f_ze], None) if f_ze in f_names else (self.safe_float(target_feat[u_ze], 250.0) if (u_ze and u_ze in f_names) else 250.0)
            if zs_orig is None:
                zs_orig = 250.0
            if ze_orig is None:
                ze_orig = 250.0
            dia_orig = self.safe_float(target_feat[f_dia], None) if f_dia in f_names else (self.safe_float(target_feat[u_dia], None) if (u_dia and u_dia in f_names) else None)
            if orig_lbl.strip().upper() in self.map_click_dia_overrides:
                dia_orig = float(self.map_click_dia_overrides[orig_lbl.strip().upper()])

            len1 = self._compute_scaled_length_m(t_lyr, pts1)
            len2 = self._compute_scaled_length_m(t_lyr, pts2)
            dem_j = self._sample_dem_at_layer_point(t_lyr, j_pt_t)
            if dem_j is None:
                ratio = len1 / max(len1 + len2, 1e-6)
                dem_j = zs_orig + ratio * (ze_orig - zs_orig)
            zj = round(float(dem_j), 3)

            if dia_orig is not None and dia_orig > 10.0:
                self.map_click_dia_overrides[lbl_1.upper()] = float(dia_orig)
                self.map_click_dia_overrides[lbl_2.upper()] = float(dia_orig)
                self.custom_label_dia_map[lbl_1.upper()] = float(dia_orig)
                self.custom_label_dia_map[lbl_2.upper()] = float(dia_orig)

            is_multi = QgsWkbTypes.isMultiType(t_lyr.wkbType())
            g1 = QgsGeometry.fromPolylineXY(pts1)
            g2 = QgsGeometry.fromPolylineXY(pts2)
            if is_multi:
                g1.convertToMultiType()
                g2.convertToMultiType()

            was_ed = t_lyr.isEditable()
            if not was_ed:
                t_lyr.startEditing()
            t_fid = int(target_feat.id())
            t_lyr.changeGeometry(t_fid, g1)
            for col_n, val in ((f_lbl, lbl_1), (u_lbl, lbl_1), (f_len, len1), (f_ze, zj), (u_ze, zj)):
                if col_n and col_n in f_names:
                    idx_c = t_lyr.fields().indexFromName(col_n)
                    if idx_c >= 0:
                        t_lyr.changeAttributeValue(t_fid, idx_c, val)

            nf = QgsFeature(t_lyr.fields())
            nf.setGeometry(g2)
            for fn in f_names:
                if fn.lower() != "fid":
                    nf.setAttribute(fn, target_feat[fn])
            for col_n, val in ((f_lbl, lbl_2), (u_lbl, lbl_2), (f_len, len2), (f_zs, zj), (u_zs, zj), (f_ze, ze_orig), (u_ze, ze_orig)):
                if col_n and col_n in f_names:
                    idx_c = t_lyr.fields().indexFromName(col_n)
                    if idx_c >= 0:
                        nf.setAttribute(idx_c, val)
            t_lyr.addFeatures([nf])
            if not was_ed:
                if not t_lyr.commitChanges():
                    t_lyr.rollBack()
            t_lyr.triggerRepaint()

        _split_pipe_on_target_layer(active_lyr, verts_1, verts_2)
        if base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
            _split_pipe_on_target_layer(base_lyr, verts_1, verts_2)

        self._shifter_geom_overrides.pop(orig_lbl.strip().upper(), None)
        self._cached_calc_state = None
        if getattr(self, "_split_saved_valves", None):
            self._transfer_valve_to_matching_pipes(active_lyr, self._split_saved_valves, [lbl_1, lbl_2])
            if _is_qgis_obj_alive(base_lyr) and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
                self._transfer_valve_to_matching_pipes(base_lyr, self._split_saved_valves, [lbl_1, lbl_2])
            self._split_saved_valves = []
        self._record_full_modifier_undo_entry(
            f"Add Junction ({orig_lbl} -> {lbl_1}, {lbl_2})",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before
        )
        self._enter_non_dynamic_edit_state(active_lyr, f"Split {orig_lbl} into {lbl_1} & {lbl_2}. Click Re-Calculate Modified Network when ready.")

    def execute_remove_junction_and_recalc(self, j_info: dict):
        self._merge_saved_valves = []
        _al_mg = self.get_active_pipe_layer()
        if _is_qgis_obj_alive(_al_mg):
            _fvt = self.resolve_actual_field_name(_al_mg, "Valve Type")
            _fvs = self.resolve_actual_field_name(_al_mg, "Valve Setting (m)")
            _fvc = self.resolve_actual_field_name(_al_mg, "Valve Chainage (m)")
            if _fvt in _al_mg.fields().names() and _fvc in _al_mg.fields().names():
                _conn_items = j_info.get("connected") or j_info.get("pipes") or []
                for _mp in _conn_items:
                    _mp_fid = int((_mp.get("pipe") or _mp).get("fid", -1))
                    if _mp_fid < 0:
                        continue
                    _ft_m = _al_mg.getFeature(_mp_fid)
                    if _ft_m.isValid() and self.safe_str(_ft_m[_fvt], "").strip():
                        _vch = self.safe_float(_ft_m[_fvc], 0.0)
                        _vpg = _ft_m.geometry().interpolate(_vch)
                        if _vpg and not _vpg.isEmpty():
                            self._merge_saved_valves.append({"vt": self.safe_str(_ft_m[_fvt], ""), "vs": self.safe_float(_ft_m[_fvs], 0.0) if _fvs in _al_mg.fields().names() else 0.0, "pt": _vpg.asPoint()})
        """
        Merges 2 pipes meeting at an extra junction into a single continuous pipe using the larger diameter.
        Blocks deleting junctions with >= 3 connected pipes (or 1 pipe / Source node).
        """
        conn = j_info.get("connected", [])
        n_conn = len(conn)
        if n_conn >= 3:
            self.log_error(
                f"Cannot delete this junction: {n_conn} pipes are connected at this junction. "
                f"Users are not allowed to delete junctions with 3 or more connected pipes (only extra 2-pipe junctions can be removed)."
            )
            return
        if n_conn != 2:
            self.log_error(
                f"Cannot delete this node: {n_conn} pipe(s) connected. Only extra junctions with exactly 2 connected pipes can be merged."
            )
            return

        active_lyr = self.get_active_pipe_layer()
        if not active_lyr or not active_lyr.isValid():
            return

        # Also block if a Source point is located at this junction
        j_pt_lyr = j_info["node_pt_lyr"]
        src_lyr = self.cmb_sources.currentLayer() if hasattr(self, "cmb_sources") else None
        if src_lyr and src_lyr.isValid():
            try:
                xf_s = (
                    QgsCoordinateTransform(src_lyr.crs(), active_lyr.crs(), QgsProject.instance())
                    if (src_lyr.crs().isValid() and active_lyr.crs().isValid() and src_lyr.crs() != active_lyr.crs())
                    else None
                )
                for sf in src_lyr.getFeatures():
                    if sf.hasGeometry() and not sf.geometry().isEmpty():
                        for sv in sf.geometry().vertices():
                            spt = QgsPointXY(sv.x(), sv.y())
                            if xf_s:
                                spt = xf_s.transform(spt)
                            if math.hypot(spt.x() - j_pt_lyr.x(), spt.y() - j_pt_lyr.y()) <= max(j_info.get("weld_r", 1.0) * 2.0, 2.0):
                                self.log_error("Cannot delete the primary Source node junction.")
                                return
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = dict(self._shifter_geom_overrides)

        c1, c2 = conn[0], conn[1]
        p1, p2 = c1["pipe"], c2["pipe"]
        # Orient p1 so it ends at the junction, and p2 so it starts at the junction
        if not c1["is_start"] and c2["is_start"]:
            up_p, dn_p = p1, p2
            up_verts = list(p1["verts"])
            dn_verts = list(p2["verts"])
        elif c1["is_start"] and not c2["is_start"]:
            up_p, dn_p = p2, p1
            up_verts = list(p2["verts"])
            dn_verts = list(p1["verts"])
        elif not c1["is_start"] and not c2["is_start"]:
            up_p, dn_p = p1, p2
            up_verts = list(p1["verts"])
            dn_verts = list(reversed(p2["verts"]))
        else:
            up_p, dn_p = p1, p2
            up_verts = list(reversed(p1["verts"]))
            dn_verts = list(p2["verts"])

        merged_verts = list(up_verts)
        for v in dn_verts[1:]:
            if math.hypot(v.x() - merged_verts[-1].x(), v.y() - merged_verts[-1].y()) > 1e-3:
                merged_verts.append(QgsPointXY(v.x(), v.y()))

        keep_lbl = up_p["label"]
        drop_lbl = dn_p["label"]
        default_d = float(self.spn_default_dia.value()) if hasattr(self, "spn_default_dia") else 200.0

        def _get_pipe_dia(lyr, p_dict):
            lu = p_dict["label"].strip().upper()
            if lu in self.map_click_dia_overrides:
                return float(self.map_click_dia_overrides[lu])
            if lu in self.custom_label_dia_map:
                return float(self.custom_label_dia_map[lu])
            f_d = self.resolve_actual_field_name(lyr, "Dia. (mm)")
            u_d = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
            f_names = lyr.fields().names()
            ft = p_dict.get("feat")
            if ft is not None:
                v_d = self.safe_float(ft[f_d], None) if f_d in f_names else (self.safe_float(ft[u_d], None) if (u_d and u_d in f_names) else None)
                if v_d is not None and v_d > 10.0:
                    return float(v_d)
            return default_d

        dia1 = _get_pipe_dia(active_lyr, up_p)
        dia2 = _get_pipe_dia(active_lyr, dn_p)
        max_dia = max(dia1, dia2)
        self.map_click_dia_overrides[keep_lbl.strip().upper()] = max_dia
        self.custom_label_dia_map[keep_lbl.strip().upper()] = max_dia
        self._sync_pipe_dia_in_excel_paste_box(keep_lbl, max_dia)
        self.map_click_dia_overrides.pop(drop_lbl.strip().upper(), None)

        def _merge_on_target_layer(t_lyr, m_verts_act):
            if not t_lyr or not t_lyr.isValid():
                return
            xf = (
                QgsCoordinateTransform(active_lyr.crs(), t_lyr.crs(), QgsProject.instance())
                if (active_lyr.crs().isValid() and t_lyr.crs().isValid() and active_lyr.crs() != t_lyr.crs())
                else None
            )
            pts_t = [xf.transform(pt) if xf else QgsPointXY(pt.x(), pt.y()) for pt in m_verts_act]
            f_names = t_lyr.fields().names()
            f_lbl = self.resolve_actual_field_name(t_lyr, "Label")
            u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
            f_len = self.resolve_actual_field_name(t_lyr, "Length (m)")
            f_dia = self.resolve_actual_field_name(t_lyr, "Dia. (mm)")
            u_dia = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
            f_zs = self.resolve_actual_field_name(t_lyr, "Start Elev (m)")
            f_ze = self.resolve_actual_field_name(t_lyr, "Stop Elev (m)")
            u_zs = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
            u_ze = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""

            keep_fid = None
            drop_fid = None
            keep_feat = None
            drop_feat = None
            for ft in t_lyr.getFeatures():
                fl = self.safe_str(ft[f_lbl], "") if f_lbl in f_names else ""
                if not fl and u_lbl and u_lbl in f_names:
                    fl = self.safe_str(ft[u_lbl], "")
                if not fl:
                    fl = f"P_{int(ft.id())}"
                if (t_lyr.id() == active_lyr.id() and int(ft.id()) == int(up_p["fid"])) or (fl.strip().upper() == keep_lbl.strip().upper()):
                    keep_fid = int(ft.id())
                    keep_feat = ft
                elif (t_lyr.id() == active_lyr.id() and int(ft.id()) == int(dn_p["fid"])) or (fl.strip().upper() == drop_lbl.strip().upper()):
                    drop_fid = int(ft.id())
                    drop_feat = ft

            if keep_fid is None:
                return
            new_len = self._compute_scaled_length_m(t_lyr, pts_t)
            zs_dem = self._sample_dem_at_layer_point(t_lyr, pts_t[0])
            ze_dem = self._sample_dem_at_layer_point(t_lyr, pts_t[-1])
            if zs_dem is None and keep_feat is not None:
                zs_dem = self.safe_float(keep_feat[f_zs], None) if f_zs in f_names else (self.safe_float(keep_feat[u_zs], None) if (u_zs and u_zs in f_names) else None)
            if ze_dem is None and drop_feat is not None:
                ze_dem = self.safe_float(drop_feat[f_ze], None) if f_ze in f_names else (self.safe_float(drop_feat[u_ze], None) if (u_ze and u_ze in f_names) else None)

            is_multi = QgsWkbTypes.isMultiType(t_lyr.wkbType())
            g_m = QgsGeometry.fromPolylineXY(pts_t)
            if is_multi:
                g_m.convertToMultiType()

            was_ed = t_lyr.isEditable()
            if not was_ed:
                t_lyr.startEditing()
            t_lyr.changeGeometry(keep_fid, g_m)
            for col_n, val in ((f_len, new_len), (f_dia, max_dia), (u_dia, max_dia)):
                if col_n and col_n in f_names:
                    idx_c = t_lyr.fields().indexFromName(col_n)
                    if idx_c >= 0:
                        t_lyr.changeAttributeValue(keep_fid, idx_c, val)
            if zs_dem is not None:
                for col_n in (f_zs, u_zs):
                    if col_n and col_n in f_names:
                        idx_c = t_lyr.fields().indexFromName(col_n)
                        if idx_c >= 0:
                            t_lyr.changeAttributeValue(keep_fid, idx_c, round(float(zs_dem), 3))
            if ze_dem is not None:
                for col_n in (f_ze, u_ze):
                    if col_n and col_n in f_names:
                        idx_c = t_lyr.fields().indexFromName(col_n)
                        if idx_c >= 0:
                            t_lyr.changeAttributeValue(keep_fid, idx_c, round(float(ze_dem), 3))
            if drop_fid is not None:
                t_lyr.deleteFeature(drop_fid)
            if not was_ed:
                if not t_lyr.commitChanges():
                    t_lyr.rollBack()
            t_lyr.triggerRepaint()

        _merge_on_target_layer(active_lyr, merged_verts)
        if base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
            _merge_on_target_layer(base_lyr, merged_verts)

        self._shifter_geom_overrides.pop(keep_lbl.strip().upper(), None)
        self._shifter_geom_overrides.pop(drop_lbl.strip().upper(), None)
        self._cached_calc_state = None
        if getattr(self, "_merge_saved_valves", None):
            self._transfer_valve_to_matching_pipes(active_lyr, self._merge_saved_valves, [keep_lbl])
            if _is_qgis_obj_alive(base_lyr) and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
                self._transfer_valve_to_matching_pipes(base_lyr, self._merge_saved_valves, [keep_lbl])
            self._merge_saved_valves = []
        self._record_full_modifier_undo_entry(
            f"Remove Junction (Merged {keep_lbl} & {drop_lbl} -> {keep_lbl}, Dia={max_dia:g}mm)",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before
        )
        self._enter_non_dynamic_edit_state(active_lyr, f"Merged into {keep_lbl} (Dia={max_dia:g}mm). Click Re-Calculate Modified Network when ready.")

    def execute_draw_pipe_and_recalc(self, pts_lyr: list):
        """Adds a newly drawn pipe with default diameter, validates the network, and calculates & labels."""
        if not pts_lyr or len(pts_lyr) < 2:
            return
        active_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(active_lyr) or not active_lyr.isValid():
            return
        g_chk = QgsGeometry.fromPolylineXY(pts_lyr)
        drawn_len_m = self._compute_scaled_length_m(active_lyr, pts_lyr)
        end_dist_m = self._compute_scaled_length_m(active_lyr, [pts_lyr[0], pts_lyr[-1]])
        if not g_chk or g_chk.isEmpty() or drawn_len_m < 0.5:
            self.log_error("Drawn pipe is too short (< 0.5 m) or zero-length. Cancelled.", show_popup=True)
            return
        if end_dist_m < 0.25:
            self.log_error("Cannot draw a self-loop pipe with identical Start and Stop nodes.", show_popup=True)
            return
        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = dict(self._shifter_geom_overrides)

        new_lbl = self._generate_unique_pipe_labels(active_lyr, "P", count=1)[0]
        def_dia = float(self.get_min_catalog_dia()) if hasattr(self, "spn_default_dia") else 200.0
        self.map_click_dia_overrides[new_lbl.upper()] = def_dia
        self.custom_label_dia_map[new_lbl.upper()] = def_dia

        def _add_drawn_pipe_to_layer(t_lyr, pts_act):
            if not t_lyr or not t_lyr.isValid():
                return
            xf = (
                QgsCoordinateTransform(active_lyr.crs(), t_lyr.crs(), QgsProject.instance())
                if (active_lyr.crs().isValid() and t_lyr.crs().isValid() and active_lyr.crs() != t_lyr.crs())
                else None
            )
            pts_t = [xf.transform(pt) if xf else QgsPointXY(pt.x(), pt.y()) for pt in pts_act]
            len_m = self._compute_scaled_length_m(t_lyr, pts_t)
            zs_dem = self._sample_dem_at_layer_point(t_lyr, pts_t[0])
            ze_dem = self._sample_dem_at_layer_point(t_lyr, pts_t[-1])
            zs_val = round(float(zs_dem), 3) if zs_dem is not None else 250.0
            ze_val = round(float(ze_dem), 3) if ze_dem is not None else 250.0

            f_names = t_lyr.fields().names()
            f_lbl = self.resolve_actual_field_name(t_lyr, "Label")
            u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
            f_len = self.resolve_actual_field_name(t_lyr, "Length (m)")
            f_dia = self.resolve_actual_field_name(t_lyr, "Dia. (mm)")
            u_dia = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
            f_zs = self.resolve_actual_field_name(t_lyr, "Start Elev (m)")
            f_ze = self.resolve_actual_field_name(t_lyr, "Stop Elev (m)")
            u_zs = self.cmb_elev_start.currentField() if hasattr(self, "cmb_elev_start") else ""
            u_ze = self.cmb_elev_end.currentField() if hasattr(self, "cmb_elev_end") else ""

            is_multi = QgsWkbTypes.isMultiType(t_lyr.wkbType())
            g_new = QgsGeometry.fromPolylineXY(pts_t)
            if is_multi:
                g_new.convertToMultiType()

            was_ed = t_lyr.isEditable()
            if not was_ed:
                t_lyr.startEditing()
            nf = QgsFeature(t_lyr.fields())
            nf.setGeometry(g_new)
            for col_n, val in (
                (f_lbl, new_lbl), (u_lbl, new_lbl),
                (f_len, len_m),
                (f_dia, def_dia), (u_dia, def_dia),
                (f_zs, zs_val), (u_zs, zs_val),
                (f_ze, ze_val), (u_ze, ze_val)
            ):
                if col_n and col_n in f_names:
                    idx_c = t_lyr.fields().indexFromName(col_n)
                    if idx_c >= 0:
                        nf.setAttribute(idx_c, val)
            t_lyr.addFeatures([nf])
            if not was_ed:
                if not t_lyr.commitChanges():
                    t_lyr.rollBack()
            t_lyr.updateExtents()
            t_lyr.triggerRepaint()

        _add_drawn_pipe_to_layer(active_lyr, pts_lyr)
        if base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
            _add_drawn_pipe_to_layer(base_lyr, pts_lyr)

        self._cached_calc_state = None
        self._record_full_modifier_undo_entry(
            f"Draw Pipe ({new_lbl}, Dia={def_dia:g}mm)",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before
        )
        self.log_info(f"✏️ Added new Pipe {new_lbl} (Default Dia = {def_dia:g} mm). Validating alignment & calculating...")
        self._enter_non_dynamic_edit_state(active_lyr, f"Added Pipe {new_lbl} (Dia={def_dia:g}mm). Click Re-Calculate Modified Network when ready.")

    def execute_remove_pipe_and_recalc(self, pipe_info: dict):
        """Removes the clicked pipe from the network, validates alignment, and recalculates & labels."""
        active_lyr = self.get_active_pipe_layer()
        if not active_lyr or not active_lyr.isValid():
            return
        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = dict(self._shifter_geom_overrides)

        p_lbl = pipe_info["label"]
        p_fid = int(pipe_info["fid"])

        def _delete_pipe_on_layer(t_lyr):
            if not t_lyr or not t_lyr.isValid():
                return
            f_names = t_lyr.fields().names()
            f_lbl = self.resolve_actual_field_name(t_lyr, "Label")
            u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
            del_fids = []
            for ft in t_lyr.getFeatures():
                fl = self.safe_str(ft[f_lbl], "") if f_lbl in f_names else ""
                if not fl and u_lbl and u_lbl in f_names:
                    fl = self.safe_str(ft[u_lbl], "")
                if not fl:
                    fl = f"P_{int(ft.id())}"
                if (t_lyr.id() == active_lyr.id() and int(ft.id()) == p_fid) or (fl.strip().upper() == p_lbl.strip().upper()):
                    del_fids.append(int(ft.id()))
            if del_fids:
                was_ed = t_lyr.isEditable()
                if not was_ed:
                    t_lyr.startEditing()
                t_lyr.deleteFeatures(del_fids)
                if not was_ed:
                    if not t_lyr.commitChanges():
                        t_lyr.rollBack()
                t_lyr.updateExtents()
                t_lyr.triggerRepaint()

        _delete_pipe_on_layer(active_lyr)
        if base_lyr and base_lyr.isValid() and base_lyr.id() != active_lyr.id():
            _delete_pipe_on_layer(base_lyr)

        self._shifter_geom_overrides.pop(p_lbl.strip().upper(), None)
        self._cached_calc_state = None
        self._record_full_modifier_undo_entry(
            f"Remove Pipe ({p_lbl})",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before
        )
        self.log_info(f"🗑️ Removed Pipe {p_lbl}. Validating modified network & calculating...")
        self._enter_non_dynamic_edit_state(active_lyr, f"Removed Pipe {p_lbl}. Click Re-Calculate Modified Network when ready.")

    def _clear_calculated_attributes_and_labels_on_invalid_network(self, target_lyr):
        """
        Requirement (Tab 9): If a modified network fails alignment validation, calculation must NOT
        be performed, and all labels along with all calculated hydraulic attributes of the calculated
        layer must be removed/cleared.
        """
        if not _is_qgis_obj_alive(target_lyr) or not target_lyr.isValid():
            return
        try:
            target_lyr.setLabelsEnabled(False)
            setattr(target_lyr, "_pdn_lbl_sig", None)
            setattr(target_lyr, "_pdn_sym_sig", None)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        calc_attr_Logical_names = (
            "Start Node",
            "Stop Node",
            "Flow (L/s)",
            "Headloss (m)",
            "HGL (Start) (m)",
            "HGL (Stop) (m)",
            "Pressure (Start) (m)",
            "Pressure (Stop) (m)",
            "Velocity (m/s)",
            "Headloss Gradient (m/km)",
            "Chak Name",
            "Chak Area (Ha)",
            "Demand (L/s)",
            "Node_Type",
            "Node_Stat",
            "Vel_Stat",
            "Valve Loss (m)",
        )
        f_names = target_lyr.fields().names()
        clear_indices = set()
        for cname in calc_attr_Logical_names:
            actual = self.resolve_actual_field_name(target_lyr, cname)
            if actual in f_names:
                idx = target_lyr.fields().indexFromName(actual)
                if idx >= 0:
                    clear_indices.add(idx)

        if clear_indices:
            was_ed = target_lyr.isEditable()
            if not was_ed:
                target_lyr.startEditing()
            target_lyr.blockSignals(True)
            try:
                for ft in target_lyr.getFeatures():
                    fid = int(ft.id())
                    for idx_c in clear_indices:
                        target_lyr.changeAttributeValue(fid, idx_c, NULL)
            finally:
                target_lyr.blockSignals(False)
            if not was_ed:
                if not target_lyr.commitChanges():
                    target_lyr.rollBack()

        # Also clear 3D HGL_Profile_Line so stale HGL profiles are not shown for an invalid network
        try:
            for lyr in QgsProject.instance().mapLayers().values():
                if lyr and lyr.isValid() and lyr.name() == "HGL_Profile_Line":
                    pr_h = lyr.dataProvider()
                    if pr_h:
                        if not pr_h.truncate():
                            pr_h.deleteFeatures(lyr.allFeatureIds())
                        lyr.updateExtents()
                        lyr.triggerRepaint()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        self.apply_flow_arrow_style(target_lyr)
        _get_iface().mapCanvas().refresh()

    def copy_table_to_excel(self):
        """Copies the current active pipe layer's attribute table to clipboard, strictly excluding hidden columns."""
        lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(lyr) or not lyr.isValid():
            _get_iface().messageBar().pushMessage(LOG_TAG, "No active Pipe layer found. Run 'Calculate Hydraulics' first.", level=_MSG_WARN, duration=4)
            return

        fields = lyr.fields()
        f_names = fields.names()
        vis_cols = []
        try:
            cfg = lyr.attributeTableConfig()
            cfg_cols = cfg.columns() if cfg is not None else []
            if cfg_cols:
                for col in cfg_cols:
                    if not col.hidden and col.name in f_names:
                        idx = fields.indexFromName(col.name)
                        if idx >= 0:
                            vis_cols.append((idx, col.name))
        except Exception:
            vis_cols = []

        if not vis_cols:
            hidden_set = self._get_hidden_attribute_column_names(lyr)
            for idx, fn in enumerate(f_names):
                if fn.lower() not in hidden_set:
                    vis_cols.append((idx, fn))

        if not vis_cols:
            _get_iface().messageBar().pushMessage(LOG_TAG, "No visible columns found in the active attribute table.", level=_MSG_WARN, duration=4)
            return

        lines = ["\t".join(col_nm for _, col_nm in vis_cols)]
        row_cnt = 0
        for ft in lyr.getFeatures():
            row_vals = []
            for idx, _ in vis_cols:
                val = ft.attribute(idx)
                if val is None or val == NULL:
                    row_vals.append("")
                elif isinstance(val, float):
                    row_vals.append(f"{val:.3f}".rstrip("0").rstrip(".") if "." in f"{val:.3f}" else str(val))
                else:
                    row_vals.append(str(val).replace("\t", " ").replace("\n", " "))
            lines.append("\t".join(row_vals))
            row_cnt += 1

        if row_cnt == 0:
            _get_iface().messageBar().pushMessage(LOG_TAG, "Active Pipe layer has 0 features to copy.", level=_MSG_WARN, duration=4)
            return
        QApplication.clipboard().setText("\n".join(lines))
        _get_iface().messageBar().pushMessage(
            LOG_TAG,
            f"Copied {row_cnt} rows x {len(vis_cols)} visible columns to clipboard (hidden columns excluded)!",
            level=_MSG_SUCCESS,
            duration=4
        )

    def _get_cached_boq_catalog(self) -> list:
        """Returns the server-parsed BOQ catalog (or reads tab-delimited columns from txt_boq before first cloud run)."""
        if getattr(self, "_last_server_boq_list", None):
            return list(self._last_server_boq_list)
        default_cr = float(self.spn_default_cr.value()) if hasattr(self, "spn_default_cr") else 1.0
        items = {}
        for raw_line in self.txt_boq.toPlainText().strip().splitlines():
            parts = [c.strip() for c in raw_line.split("\t") if c.strip()]
            if len(parts) >= 2 and self.is_pure_float(parts[1]):
                id_v = float(parts[1].replace(",", ""))
                cr_v = float(parts[2].replace(",", "")) if (len(parts) >= 3 and self.is_pure_float(parts[2])) else default_cr
                items[round(id_v, 2)] = {"name": parts[0], "id": id_v, "cr": cr_v}
        res = list(items.values())
        res.sort(key=lambda x: x["id"])
        return res

    def paste_diameters_from_excel(self):
        """
        Strictly uses whatever the user manually pasted into Box 1 (Pipe Diameters) and/or
        Box 2 (Chak Field Areas) without ever reading or overwriting from the system clipboard.
        """
        if self.is_calculating:
            return
        box_txt = self.txt_excel_pipes.toPlainText().strip()
        chak_txt = self.txt_chaks.toPlainText().strip() if hasattr(self, "txt_chaks") else ""
        if not box_txt and not chak_txt:
            self.show_subwindow(self.PAGE_EXCEL_PASTE)
            self.txt_excel_pipes.setFocus()
            _get_iface().messageBar().pushMessage(
                LOG_TAG,
                "Paste your Pipe Diameters into Box 1 and/or Chak Areas into Box 2, then click 'Calculate with Excel Paste'.",
                level=_MSG_INFO,
                duration=5
            )
            self.log_info("Paste your Pipe Diameters (Box 1) and/or Chak Areas (Box 2), then click 'Calculate with Excel Paste'.")
            return
        if box_txt:
            self.chk_reset_dia.setChecked(False)
        self.start_async_calculation(action_type="hydraulic_calc")

    def on_pipe_layer_changed(self, layer):
        if self.last_calculated_pipe_layer is not None and layer is not None and _is_qgis_obj_alive(self.last_calculated_pipe_layer):
            if self.last_calculated_pipe_layer.id() != layer.id():
                self.last_calculated_pipe_layer = None
                self.last_calculated_outlet_layer = None
                self.last_calculated_junction_layer = None
        _new_lyr_id = layer.id() if (layer is not None and _is_qgis_obj_alive(layer)) else None
        _prev_lyr_id = getattr(self, "_last_selected_pipe_layer_id", None)
        if _prev_lyr_id and _new_lyr_id and _prev_lyr_id != _new_lyr_id:
            self.map_click_dia_overrides.clear()
            self.custom_label_dia_map.clear()
        self._last_selected_pipe_layer_id = _new_lyr_id
        self._cached_calc_state = None
        self._shifter_geom_overrides.clear()
        self._shifter_undo_stack.clear()
        self._shifter_redo_stack.clear()
        self._update_undo_redo_buttons()
        self.cmb_pipe_id.setLayer(layer)
        self.cmb_pipe_dia_field.setLayer(layer)
        self.cmb_elev_start.setLayer(layer)
        self.cmb_elev_start.setField("")
        self.cmb_elev_end.setLayer(layer)
        self.cmb_elev_end.setField("")
        if layer:
            f_dia_col = self.resolve_actual_field_name(layer, "Dia. (mm)")
            if f_dia_col in layer.fields().names():
                self.cmb_pipe_dia_field.setField(f_dia_col)
            if hasattr(self, "cmb_pro_pipes") and self.cmb_pro_pipes and not self.cmb_pro_pipes.currentLayer():
                self.cmb_pro_pipes.setLayer(layer)
            if hasattr(self, "cmb_free_pipes") and self.cmb_free_pipes and not self.cmb_free_pipes.currentLayer():
                self.cmb_free_pipes.setLayer(layer)

    def on_chak_layer_changed(self, layer):
        self._cached_calc_state = None
        self.cmb_chak_id.setLayer(layer)
        self.cmb_chak_area.setLayer(layer)

    def on_valve_layer_changed(self, layer):
        self._cached_calc_state = None
        self.cmb_valve_type.setLayer(layer)
        self.cmb_valve_setting.setLayer(layer)

    def sample_dem_elevation(self, dem_layer, xform_to_dem, pt_xy):
        if not dem_layer or not dem_layer.isValid():
            return None
        try:
            dem_pt = xform_to_dem.transform(pt_xy) if xform_to_dem else pt_xy
            val, ok = dem_layer.dataProvider().sample(dem_pt, 1)
            if ok and val is not None and not math.isnan(val) and val > -1000.0:
                return float(val)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return None

    def setup_diameter_dropdown_widget(self, layer, boq_list, extra_dias=None):
        f_dia_col = self.resolve_actual_field_name(layer, "Diameter (mm)")
        idx = layer.fields().indexFromName(f_dia_col)
        if idx == -1:
            return
        all_dias = {round(float(b["id"]), 2): float(b["id"]) for b in boq_list}
        if extra_dias:
            for d in extra_dias:
                if d is not None and d > 0:
                    all_dias[round(float(d), 2)] = float(d)
        dia_sig = tuple(sorted(all_dias.keys()))
        if getattr(layer, "_pdn_dia_widget_sig", None) == dia_sig:
            return
        value_map_list = [{f"{val:g}": val} for _, val in sorted(all_dias.items())]
        layer.setEditorWidgetSetup(idx, QgsEditorWidgetSetup("ValueMap", {"map": value_map_list}))
        try:
            setattr(layer, "_pdn_dia_widget_sig", dia_sig)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def make_line_symbol(self, line_color, width_mm, arrow_color, show_arrow=True, end_marker_color=None, end_marker_size=2.8, start_marker_color=None):
        sym = QgsSymbol.defaultSymbol(_WKB_LINE_GEOM)
        line_layer = QgsSimpleLineSymbolLayer()
        line_layer.setColor(line_color)
        line_layer.setWidth(width_mm)
        line_layer.setWidthUnit(_RENDER_MM)
        sym.changeSymbolLayer(0, line_layer)
        if show_arrow:
            sub_sym = QgsSymbol.defaultSymbol(_WKB_POINT_GEOM)
            arrow = QgsSimpleMarkerSymbolLayer()
            arrow.setShape(_enum(QgsSimpleMarkerSymbolLayer, "Shape", "Triangle"))
            arrow.setSize(2.6)
            arrow.setColor(arrow_color)
            arrow.setStrokeColor(QColor(255, 255, 255))
            arrow.setAngle(90.0)
            sub_sym.changeSymbolLayer(0, arrow)
            marker_line = QgsMarkerLineSymbolLayer(True)
            _set_marker_line_placement(marker_line, "center")
            marker_line.setSubSymbol(sub_sym)
            sym.appendSymbolLayer(marker_line)
        if start_marker_color is not None:
            sub_s = QgsSymbol.defaultSymbol(_WKB_POINT_GEOM)
            m_s = QgsSimpleMarkerSymbolLayer()
            m_s.setShape(_enum(QgsSimpleMarkerSymbolLayer, "Shape", "Circle"))
            m_s.setSize(3.2)
            m_s.setColor(start_marker_color)
            m_s.setStrokeColor(QColor(255, 255, 255))
            sub_s.changeSymbolLayer(0, m_s)
            ml_s = QgsMarkerLineSymbolLayer(False)
            _set_marker_line_placement(ml_s, "first")
            ml_s.setSubSymbol(sub_s)
            sym.appendSymbolLayer(ml_s)
        if end_marker_color is not None:
            sub_e = QgsSymbol.defaultSymbol(_WKB_POINT_GEOM)
            m_e = QgsSimpleMarkerSymbolLayer()
            m_e.setShape(_enum(QgsSimpleMarkerSymbolLayer, "Shape", "Circle"))
            m_e.setSize(end_marker_size)
            m_e.setColor(end_marker_color)
            m_e.setStrokeColor(QColor(255, 255, 255))
            sub_e.changeSymbolLayer(0, m_e)
            ml_e = QgsMarkerLineSymbolLayer(False)
            _set_marker_line_placement(ml_e, "last")
            ml_e.setSubSymbol(sub_e)
            sym.appendSymbolLayer(ml_e)
        return sym

    def resolve_actual_field_name(self, layer, full_name):
        """
        Resolves field names safely across both the new Tab 9 compact attribute names
        ('Length (m)', 'Dia. (mm)', 'Pipe Spec.', 'HGL (Start) (m)', 'HGL (Stop) (m)',
         'Pressure (Start) (m)', 'Pressure (Stop) (m)', 'Cr', 'Demand (L/s)'), legacy field names,
        and 10-character truncated Shapefiles.
        """
        if not layer or not layer.isValid():
            return full_name
        f_names = layer.fields().names()
        if full_name in f_names:
            return full_name

        alias_candidates = {
            "Length (m)": ("Length (m)", "Length (Scaled) (m)", "Length (Sc", "Length"),
            "Length (Scaled) (m)": ("Length (m)", "Length (Scaled) (m)", "Length (Sc", "Length"),
            "Dia. (mm)": ("Dia. (mm)", "Diameter (mm)", "Diameter (", "Dia_mm"),
            "Diameter (mm)": ("Dia. (mm)", "Diameter (mm)", "Diameter (", "Dia_mm"),
            "Pipe Spec.": ("Pipe Spec.", "Pipe Specification", "Pipe Speci"),
            "Pipe Specification": ("Pipe Spec.", "Pipe Specification", "Pipe Speci"),
            "HGL (Start) (m)": ("HGL (Start) (m)", "Hydraulic Grade (Start) (m)", "HGL_Start", "HGL (Start"),
            "Hydraulic Grade (Start) (m)": ("HGL (Start) (m)", "Hydraulic Grade (Start) (m)", "HGL_Start", "HGL (Start"),
            "HGL (Stop) (m)": ("HGL (Stop) (m)", "Hydraulic Grade (Stop) (m)", "HGL_Stop_m", "HGL (Stop)"),
            "Hydraulic Grade (Stop) (m)": ("HGL (Stop) (m)", "Hydraulic Grade (Stop) (m)", "HGL_Stop_m", "HGL (Stop)"),
            "Press. (Start) (m)": ("Press. (Start) (m)", "Pressure (Start) (m)", "Pressure (Start) (m H2O)", "Press_Strt"),
            "Pressure (Start) (m)": ("Press. (Start) (m)", "Pressure (Start) (m)", "Pressure (Start) (m H2O)", "Press_Strt"),
            "Pressure (Start) (m H2O)": ("Press. (Start) (m)", "Pressure (Start) (m)", "Pressure (Start) (m H2O)", "Press_Strt"),
            "Press. (Stop) (m)": ("Press. (Stop) (m)", "Pressure (Stop) (m)", "Pressure (Stop) (m H2O)", "Press_Stop"),
            "Pressure (Stop) (m)": ("Press. (Stop) (m)", "Pressure (Stop) (m)", "Pressure (Stop) (m H2O)", "Press_Stop"),
            "Pressure (Stop) (m H2O)": ("Press. (Stop) (m)", "Pressure (Stop) (m)", "Pressure (Stop) (m H2O)", "Press_Stop"),
            "HL_Grd.(m/km)": ("HL_Grd.(m/km)", "Headloss Gradient (m/km)", "HL_Grad_km", "Headloss G"),
            "Headloss Gradient (m/km)": ("HL_Grd.(m/km)", "Headloss Gradient (m/km)", "HL_Grad_km", "Headloss G"),
            "Valve_Info": ("Valve_Info", "Valve Info"),
            "Cr": ("Cr", "Modified Hazen-Williams Cr", "Modified H", "Roughness Cr"),
            "Roughness Cr": ("Cr", "Modified Hazen-Williams Cr", "Modified H", "Roughness Cr"),
            "Modified Hazen-Williams Cr": ("Cr", "Modified Hazen-Williams Cr", "Modified H", "Roughness Cr"),
            "Demand (L/s)": ("Demand (L/s)", "Outlet Demand (L/s)", "Outlet Dem", "Demand (L/"),
            "Outlet Demand (L/s)": ("Demand (L/s)", "Outlet Demand (L/s)", "Outlet Dem", "Demand (L/"),
            "Stop Node Type": ("Node_Type", "Stop Node Type", "Stop_Node_T", "Stop Node ", "Stop_Node1"),
            "Node_Type": ("Node_Type", "Stop Node Type", "Stop_Node_T", "Stop Node "),
            "Node Status": ("Node_Stat", "Node Status", "Node_Statu", "Node Statu"),
            "Node_Stat": ("Node_Stat", "Node Status", "Node_Statu", "Node Statu"),
            "Vel Status": ("Vel_Stat", "Vel Status", "Vel_Status", "Vel Stat"),
            "Vel_Stat": ("Vel_Stat", "Vel Status", "Vel_Status", "Vel Stat"),
        }
        if full_name in alias_candidates:
            for cand in alias_candidates[full_name]:
                if cand in f_names:
                    return cand
            for fn in f_names:
                fn_low = fn.lower().strip()
                if full_name in ("Stop Node Type", "Node_Type"):
                    if fn_low != "stop node" and (fn_low.startswith("node_type") or fn_low.startswith("stop node ") or fn_low.startswith("stop_node_")):
                        return fn
                elif full_name in ("Node Status", "Node_Stat"):
                    if fn_low.startswith("node_stat") or fn_low.startswith("node stat"):
                        return fn
                elif full_name in ("Vel Status", "Vel_Stat"):
                    if fn_low.startswith("vel_stat") or fn_low.startswith("vel stat"):
                        return fn

        low_target = full_name.lower()
        if "hydraulic grade" in low_target or "hgl (" in low_target or low_target in ("hgl_start_m", "hgl_stop_m"):
            hyd_fields = [fn for fn in f_names if fn.lower().startswith("hgl") or fn.lower().startswith("hydr")]
            if hyd_fields:
                if "start" in low_target:
                    return hyd_fields[0]
                return hyd_fields[1] if len(hyd_fields) >= 2 else hyd_fields[0]
        if "pressure (" in low_target or low_target in ("press_start", "press_stop"):
            pres_fields = [fn for fn in f_names if fn.lower().startswith("pres")]
            if pres_fields:
                if "start" in low_target:
                    return pres_fields[0]
                return pres_fields[1] if len(pres_fields) >= 2 else pres_fields[0]
        if "headloss" in low_target or low_target == "hl_grad_km":
            hl_fields = [fn for fn in f_names if fn.lower().startswith("head") or fn.lower().startswith("hl_grad")]
            if hl_fields:
                if "gradient" not in low_target and low_target != "hl_grad_km":
                    return hl_fields[0]
                return hl_fields[1] if len(hl_fields) >= 2 else hl_fields[0]

        for plen in (10, 9, 8, 7):
            pref = full_name[:plen].lower()
            for fn in f_names:
                if full_name in ("Stop Node Type", "Node_Type") and fn.lower().strip() == "stop node":
                    continue
                if fn.lower().startswith(pref):
                    return fn
        return full_name

    # ==========================================================================
    # Regarding Copyright and Strict Warning - The cloud computation API, backend
    # algorithms, and user credentials are proprietary services. Sharing API
    # credentials, automated abuse, or unauthorized access to the cloud backend is
    # prohibited and may result in account suspension and legal action.
    # (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
    # ==========================================================================
    def apply_unified_single_layer_symbology(self, layer):
        """
        Styles the single Pipeline Vector Layer using:
          1. Three clean base styles: 'Pipe', 'Junction', and 'Outlet'
          2. Dynamic collapsible rule groups on the SAME layer ('Velocity Violations' and 'Pressure Violations')
             added ONLY when matching violations exist on the layer, with all violations marked in thick red!
        """
        if not layer or not layer.isValid():
            return
        f_ntype = self.resolve_actual_field_name(layer, "Node_Type")
        f_nstat = self.resolve_actual_field_name(layer, "Node_Stat")
        f_vstat = self.resolve_actual_field_name(layer, "Vel_Stat")
        f_vel = self.resolve_actual_field_name(layer, "Velocity (m/s)")
        f_flw = self.resolve_actual_field_name(layer, "Flow (L/s)")
        f_pre = self.resolve_actual_field_name(layer, "Pressure (Stop) (m H2O)")
        f_names = layer.fields().names()

        min_v_lim = self.spn_min_vel.value()
        max_v_lim = self.spn_max_vel.value()
        min_jp_lim = self.spn_min_junc_press.value()
        max_jp_lim = self.spn_max_junc_press.value()
        min_op_lim = self.spn_min_outlet_press.value()
        max_op_lim = self.spn_max_outlet_press.value()

        # Scan features to see which violation types actually exist on the layer
        cnt_low_vel = 0
        cnt_high_vel = 0
        cnt_outlet_p_viol = 0
        cnt_junc_p_viol = 0

        for feat in layer.getFeatures():
            ntype_val = self.safe_str(feat[f_ntype], "Junction") if f_ntype in f_names else "Junction"
            nstat_val = self.safe_str(feat[f_nstat], "") if f_nstat in f_names else ""
            vstat_val = self.safe_str(feat[f_vstat], "") if f_vstat in f_names else ""
            flw_val = self.safe_float(feat[f_flw], 0.0) if f_flw in f_names else 0.0
            vel_val = self.safe_float(feat[f_vel], 0.0) if f_vel in f_names else 0.0
            pre_val = self.safe_float(feat[f_pre], None) if f_pre in f_names else None

            if vstat_val == "LOW_VELOCITY" or (not vstat_val and flw_val > 1e-6 and vel_val < min_v_lim):
                cnt_low_vel += 1
            elif vstat_val == "HIGH_VELOCITY" or (not vstat_val and flw_val > 1e-6 and vel_val > max_v_lim):
                cnt_high_vel += 1

            is_p_viol = nstat_val in ("LOW_PRESSURE", "HIGH_PRESSURE")
            if not nstat_val and pre_val is not None and flw_val > 1e-6:
                low_l = min_op_lim if ntype_val == "Outlet" else min_jp_lim
                high_l = max_op_lim if ntype_val == "Outlet" else max_jp_lim
                is_p_viol = (pre_val < low_l) or (pre_val > high_l)

            if is_p_viol:
                if ntype_val == "Outlet":
                    cnt_outlet_p_viol += 1
                else:
                    cnt_junc_p_viol += 1

        f_vt_sym = self.resolve_actual_field_name(layer, "Valve Type")
        f_vc_sym = self.resolve_actual_field_name(layer, "Valve Chainage (m)")
        has_v_sym = (f_vt_sym in f_names and f_vc_sym in f_names)
        scale_vis_sym = bool(self.chk_scale_vis.isChecked()) if hasattr(self, "chk_scale_vis") else False
        min_scale_sym = round(float(self.spn_label_scale.value()), 1) if hasattr(self, "spn_label_scale") else 15000.0
        sym_sig = (
            cnt_low_vel, cnt_high_vel, cnt_outlet_p_viol, cnt_junc_p_viol,
            round(float(min_v_lim), 3), round(float(max_v_lim), 3),
            round(float(min_jp_lim), 3), round(float(max_jp_lim), 3),
            round(float(min_op_lim), 3), round(float(max_op_lim), 3),
            f_ntype, f_nstat, f_vstat, has_v_sym, scale_vis_sym, min_scale_sym, "#000dff"
        )
        if getattr(layer, "_pdn_sym_sig", None) == sym_sig and isinstance(layer.renderer(), QgsRuleBasedRenderer):
            layer.triggerRepaint()
            return

        root_rule = QgsRuleBasedRenderer.Rule(None)

        # --- 1. BASE STYLES (Pipe in #000dff; Scale-Dependent Junction, Outlet & Control Valve Point Symbols) ---
        sym_pipe = self.make_line_symbol(QColor("#000dff"), 0.82, QColor("#000dff"), show_arrow=True, end_marker_color=None)
        r_pipe = QgsRuleBasedRenderer.Rule(sym_pipe)
        r_pipe.setLabel("Pipe")
        if f_vstat in f_names and f_nstat in f_names:
            r_pipe.setFilterExpression(f"""("{f_vstat}" = 'OK' OR "{f_vstat}" IS NULL) AND ("{f_nstat}" = 'OK' OR "{f_nstat}" = 'ZERO_FLOW' OR "{f_nstat}" IS NULL)""")
        root_rule.appendChild(r_pipe)

        sym_junc = self.make_line_symbol(QColor(31, 120, 180, 0), 0.0, QColor(13, 71, 161), show_arrow=False, end_marker_color=QColor(255, 140, 0), end_marker_size=2.6)
        r_junc = QgsRuleBasedRenderer.Rule(sym_junc)
        r_junc.setLabel("Junction")
        r_junc.setFilterExpression(f"""("{f_ntype}" = 'Junction') AND ("{f_nstat}" = 'OK' OR "{f_nstat}" = 'ZERO_FLOW' OR "{f_nstat}" IS NULL)""")
        self._apply_node_scale_visibility(r_junc)
        root_rule.appendChild(r_junc)

        sym_outlet = self.make_line_symbol(QColor(31, 120, 180, 0), 0.0, QColor(13, 71, 161), show_arrow=False, end_marker_color=QColor(0, 170, 70), end_marker_size=3.1)
        r_outlet = QgsRuleBasedRenderer.Rule(sym_outlet)
        r_outlet.setLabel("Outlet")
        r_outlet.setFilterExpression(f"""("{f_ntype}" = 'Outlet') AND ("{f_nstat}" = 'OK' OR "{f_nstat}" = 'ZERO_FLOW' OR "{f_nstat}" IS NULL)""")
        self._apply_node_scale_visibility(r_outlet)
        root_rule.appendChild(r_outlet)

        if has_v_sym:
            v_sym_rule = self._build_valve_point_symbol(layer)
            if v_sym_rule is not None:
                r_valve = QgsRuleBasedRenderer.Rule(v_sym_rule)
                r_valve.setLabel("Control Valve")
                r_valve.setFilterExpression(f"""("{f_vt_sym}" IS NOT NULL AND trim(to_string("{f_vt_sym}")) != '')""")
                self._apply_node_scale_visibility(r_valve)
                root_rule.appendChild(r_valve)

        # --- 2. GROUPED VELOCITY VIOLATION STYLES (THICK RED — ONLY IF PRESENT) ---
        if (cnt_low_vel + cnt_high_vel) > 0:
            grp_vel = QgsRuleBasedRenderer.Rule(None)
            grp_vel.setLabel(f"Velocity Violations ({cnt_low_vel + cnt_high_vel})")
            if cnt_low_vel > 0:
                sym_lv = self.make_line_symbol(QColor(211, 47, 47), 1.35, QColor(183, 28, 28), show_arrow=True, end_marker_color=None)
                r_lv = QgsRuleBasedRenderer.Rule(sym_lv)
                r_lv.setLabel(f"Low Velocity < {min_v_lim:.2f} m/s ({cnt_low_vel})")
                if f_vstat in f_names:
                    r_lv.setFilterExpression(f"""("{f_vstat}" = 'LOW_VELOCITY')""")
                else:
                    r_lv.setFilterExpression(f"""("{f_flw}" > 0 AND "{f_vel}" < {min_v_lim})""")
                grp_vel.appendChild(r_lv)
            if cnt_high_vel > 0:
                sym_hv = self.make_line_symbol(QColor(183, 28, 28), 1.45, QColor(127, 0, 0), show_arrow=True, end_marker_color=None)
                r_hv = QgsRuleBasedRenderer.Rule(sym_hv)
                r_hv.setLabel(f"High Velocity > {max_v_lim:.2f} m/s ({cnt_high_vel})")
                if f_vstat in f_names:
                    r_hv.setFilterExpression(f"""("{f_vstat}" = 'HIGH_VELOCITY')""")
                else:
                    r_hv.setFilterExpression(f"""("{f_flw}" > 0 AND "{f_vel}" > {max_v_lim})""")
                grp_vel.appendChild(r_hv)
            root_rule.appendChild(grp_vel)

        # --- 3. GROUPED PRESSURE VIOLATION STYLES (RED PIPE ALWAYS VISIBLE; RED NODE MARKERS SCALE-DEPENDENT) ---
        if (cnt_outlet_p_viol + cnt_junc_p_viol) > 0:
            grp_press = QgsRuleBasedRenderer.Rule(None)
            grp_press.setLabel(f"Pressure Violations ({cnt_outlet_p_viol + cnt_junc_p_viol})")
            if cnt_outlet_p_viol > 0:
                op_filter = f"""("{f_ntype}" = 'Outlet') AND ("{f_nstat}" = 'LOW_PRESSURE' OR "{f_nstat}" = 'HIGH_PRESSURE')"""
                sym_op_line = self.make_line_symbol(QColor(211, 47, 47), 1.30, QColor(183, 28, 28), show_arrow=True, end_marker_color=None)
                r_op = QgsRuleBasedRenderer.Rule(sym_op_line)
                r_op.setLabel(f"Outlet Pressure Violation ({cnt_outlet_p_viol})")
                r_op.setFilterExpression(op_filter)
                grp_press.appendChild(r_op)
                sym_op_nd = self.make_line_symbol(QColor(0, 0, 0, 0), 0.0, QColor(183, 28, 28), show_arrow=False, end_marker_color=QColor(227, 26, 28), end_marker_size=3.8)
                r_op_nd = QgsRuleBasedRenderer.Rule(sym_op_nd)
                r_op_nd.setLabel("Outlet Violation Marker")
                r_op_nd.setFilterExpression(op_filter)
                self._apply_node_scale_visibility(r_op_nd)
                grp_press.appendChild(r_op_nd)
            if cnt_junc_p_viol > 0:
                jp_filter = f"""("{f_ntype}" = 'Junction') AND ("{f_nstat}" = 'LOW_PRESSURE' OR "{f_nstat}" = 'HIGH_PRESSURE')"""
                sym_jp_line = self.make_line_symbol(QColor(198, 40, 40), 1.25, QColor(183, 28, 28), show_arrow=True, end_marker_color=None)
                r_jp = QgsRuleBasedRenderer.Rule(sym_jp_line)
                r_jp.setLabel(f"Junction Pressure Violation ({cnt_junc_p_viol})")
                r_jp.setFilterExpression(jp_filter)
                grp_press.appendChild(r_jp)
                sym_jp_nd = self.make_line_symbol(QColor(0, 0, 0, 0), 0.0, QColor(183, 28, 28), show_arrow=False, end_marker_color=QColor(211, 47, 47), end_marker_size=3.4)
                r_jp_nd = QgsRuleBasedRenderer.Rule(sym_jp_nd)
                r_jp_nd.setLabel("Junction Violation Marker")
                r_jp_nd.setFilterExpression(jp_filter)
                self._apply_node_scale_visibility(r_jp_nd)
                grp_press.appendChild(r_jp_nd)
            root_rule.appendChild(grp_press)

        layer.setRenderer(QgsRuleBasedRenderer(root_rule))
        try:
            setattr(layer, "_pdn_sym_sig", sym_sig)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        layer.triggerRepaint()

    def evaluate_limits_and_apply_styles_locally(self):
        """
        100% Local Hydraulic Limits Evaluator, Style Updater & Label Refresher (Zero Cloud Requests!).
        Reads the active calculated pipe layer, re-checks Junction Pressure Range, Outlet Pressure Range,
        and Pipe Velocity Range, updates Node_Stat & Vel_Stat attributes on the layer, applies grouped
        thick-red violation styles & labels, and opens the Interactive Issue Finder in the Left QDockWidget.
        """
        self.save_current_settings()
        layer = self.get_active_pipe_layer()
        if not layer or not layer.isValid():
            self.log_error("No active pipe layer found. Please select or calculate a pipe network first.")
            return

        f_names = layer.fields().names()
        f_lbl = self.resolve_actual_field_name(layer, "Label")
        f_stop = self.resolve_actual_field_name(layer, "Stop Node")
        f_flw = self.resolve_actual_field_name(layer, "Flow (L/s)")
        f_vel = self.resolve_actual_field_name(layer, "Velocity (m/s)")
        f_pre = self.resolve_actual_field_name(layer, "Pressure (Stop) (m H2O)")
        f_chak = self.resolve_actual_field_name(layer, "Chak Name")
        f_area = self.resolve_actual_field_name(layer, "Chak Area (Ha)")
        f_ntype = self.resolve_actual_field_name(layer, "Node_Type")
        f_nstat = self.resolve_actual_field_name(layer, "Node_Stat")
        f_vstat = self.resolve_actual_field_name(layer, "Vel_Stat")

        if f_vel not in f_names or f_pre not in f_names:
            self.log_error("Selected pipe layer does not contain calculated Velocity/Pressure fields yet. Click 'Calculate Hydraulics' first.")
            return

        has_any_valid_calc = any(
            (ft[f_vel] != NULL and ft[f_pre] != NULL)
            for ft in layer.getFeatures()
        )
        if not has_any_valid_calc:
            self.log_error("Network has no valid hydraulic results (or was cleared due to an Alignment Validation error). Please fix alignment issues and click 'Calculate Hydraulics' first.")
            return

        min_v_lim = self.spn_min_vel.value()
        max_v_lim = self.spn_max_vel.value()
        min_jp_lim = self.spn_min_junc_press.value()
        max_jp_lim = self.spn_max_junc_press.value()
        min_op_lim = self.spn_min_outlet_press.value()
        max_op_lim = self.spn_max_outlet_press.value()

        proj = QgsProject.instance()
        xf_to_work = QgsCoordinateTransform(layer.crs(), self.work_crs, proj) if (layer.crs().isValid() and layer.crs() != self.work_crs) else None

        missing_stat_fields = []
        if f_ntype not in f_names:
            missing_stat_fields.append(_make_qgs_field("Node_Type", "string", 20))
        if f_nstat not in f_names:
            missing_stat_fields.append(_make_qgs_field("Node_Stat", "string", 20))
        if f_vstat not in f_names:
            missing_stat_fields.append(_make_qgs_field("Vel_Stat", "string", 20))

        was_editing = layer.isEditable()
        if missing_stat_fields:
            if was_editing:
                layer.commitChanges()
                was_editing = False
            if layer.dataProvider() and (layer.dataProvider().capabilities() & _enum(QgsVectorDataProvider, "Capability", "AddAttributes")):
                layer.dataProvider().addAttributes(missing_stat_fields)
                layer.updateFields()
            else:
                layer.startEditing()
                was_editing = True
                for mf in missing_stat_fields:
                    layer.addAttribute(mf)
                layer.updateFields()

        if not layer.isEditable():
            layer.startEditing()

        f_names = layer.fields().names()
        f_ntype = self.resolve_actual_field_name(layer, "Node_Type")
        f_nstat = self.resolve_actual_field_name(layer, "Node_Stat")
        f_vstat = self.resolve_actual_field_name(layer, "Vel_Stat")
        idx_ntype = layer.fields().indexFromName(f_ntype)
        idx_nstat = layer.fields().indexFromName(f_nstat)
        idx_vstat = layer.fields().indexFromName(f_vstat)

        violations = []
        active_vels = []
        junc_press = []
        outlet_press = []
        all_press = []

        layer.blockSignals(True)
        try:
            for feat in layer.getFeatures():
                fid = int(feat.id())
                p_lbl = self.safe_str(feat[f_lbl], f"P_{fid}") if f_lbl in f_names else f"P_{fid}"
                stop_id = self.safe_str(feat[f_stop], f"J_{fid}") if f_stop in f_names else f"J_{fid}"
                flw_val = self.safe_float(feat[f_flw], 0.0) if f_flw in f_names else 0.0
                vel_val = self.safe_float(feat[f_vel], 0.0) if f_vel in f_names else 0.0
                pre_val = self.safe_float(feat[f_pre], 0.0) if f_pre in f_names else 0.0
                chak_str = self.safe_str(feat[f_chak], "") if f_chak in f_names else ""
                area_val = self.safe_float(feat[f_area], 0.0) if f_area in f_names else 0.0
                cur_ntype = self.safe_str(feat[f_ntype], "") if f_ntype in f_names else ""

                is_outlet = (cur_ntype == "Outlet") or bool(chak_str) or (area_val > 0.0)
                ntype_str = "Outlet" if is_outlet else "Junction"

                # Evaluate Velocity Status
                if flw_val <= 1e-6:
                    vstat_str = "OK"
                elif vel_val < min_v_lim:
                    vstat_str = "LOW_VELOCITY"
                elif vel_val > max_v_lim:
                    vstat_str = "HIGH_VELOCITY"
                else:
                    vstat_str = "OK"

                # Evaluate Pressure Status at Stop Node
                low_lim = min_op_lim if is_outlet else min_jp_lim
                high_lim = max_op_lim if is_outlet else max_jp_lim
                if flw_val <= 1e-6:
                    nstat_str = "ZERO_FLOW"
                elif pre_val < low_lim:
                    nstat_str = "LOW_PRESSURE"
                elif pre_val > high_lim:
                    nstat_str = "HIGH_PRESSURE"
                else:
                    nstat_str = "OK"

                if idx_ntype >= 0:
                    layer.changeAttributeValue(fid, idx_ntype, ntype_str)
                if idx_nstat >= 0:
                    layer.changeAttributeValue(fid, idx_nstat, nstat_str)
                if idx_vstat >= 0:
                    layer.changeAttributeValue(fid, idx_vstat, vstat_str)

                geom = QgsGeometry(feat.geometry()) if feat.hasGeometry() else QgsGeometry()
                if xf_to_work and not geom.isEmpty():
                    try:
                        geom.transform(xf_to_work)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                verts_2d = [[round(v.x(), 3), round(v.y(), 3)] for v in geom.vertices()] if not geom.isEmpty() else [[0.0, 0.0], [1.0, 1.0]]
                end_pt = verts_2d[-1] if verts_2d else [0.0, 0.0]

                if flw_val > 1e-6:
                    active_vels.append((vel_val, p_lbl, fid))
                    if vstat_str == "LOW_VELOCITY":
                        violations.append({
                            "category": "LOW_VELOCITY", "fid": fid, "label": p_lbl,
                            "geom_type": "LineString", "coords": verts_2d, "color": "#c62828",
                            "text": f"⚠️ [LOW VELOCITY] Pipe {p_lbl} (FID {fid}): V = {vel_val:.2f} m/s < Min {min_v_lim:.2f} m/s"
                        })
                    elif vstat_str == "HIGH_VELOCITY":
                        violations.append({
                            "category": "HIGH_VELOCITY", "fid": fid, "label": p_lbl,
                            "geom_type": "LineString", "coords": verts_2d, "color": "#c62828",
                            "text": f"❌ [HIGH VELOCITY] Pipe {p_lbl} (FID {fid}): V = {vel_val:.2f} m/s > Max {max_v_lim:.2f} m/s"
                        })

                    all_press.append((pre_val, stop_id))
                    if is_outlet:
                        outlet_press.append((pre_val, stop_id))
                    else:
                        junc_press.append((pre_val, stop_id))

                    if nstat_str == "LOW_PRESSURE":
                        violations.append({
                            "category": "LOW_PRESSURE", "fid": fid, "label": stop_id,
                            "geom_type": "Point", "coords": end_pt, "color": "#c62828",
                            "text": f"❌ [LOW {ntype_str.upper()} PRESSURE] {ntype_str} {stop_id} (Pipe {p_lbl}): P = {pre_val:.2f} m < Min {low_lim:.2f} m"
                        })
                    elif nstat_str == "HIGH_PRESSURE":
                        violations.append({
                            "category": "HIGH_PRESSURE", "fid": fid, "label": stop_id,
                            "geom_type": "Point", "coords": end_pt, "color": "#c62828",
                            "text": f"⚠️ [HIGH {ntype_str.upper()} PRESSURE] {ntype_str} {stop_id} (Pipe {p_lbl}): P = {pre_val:.2f} m > Max {high_lim:.2f} m"
                        })
        finally:
            layer.blockSignals(False)

        if not was_editing:
            layer.commitChanges()

        self.apply_unified_single_layer_symbology(layer)
        self.apply_unified_single_layer_labels(layer)
        self._refresh_open_elevation_profile_canvases()
        _get_iface().mapCanvas().refresh()

        self.lst_notifications.clear()
        self.show_subwindow(self.PAGE_HYDRAULIC_ISSUES)

        min_vr = min(active_vels, key=lambda x: x[0]) if active_vels else (0.0, "N/A", None)
        max_vr = max(active_vels, key=lambda x: x[0]) if active_vels else (0.0, "N/A", None)
        min_jpr = min(junc_press, key=lambda x: x[0]) if junc_press else (0.0, "N/A")
        max_jpr = max(junc_press, key=lambda x: x[0]) if junc_press else (0.0, "N/A")
        min_opr = min(outlet_press, key=lambda x: x[0]) if outlet_press else (0.0, "N/A")
        max_opr = max(outlet_press, key=lambda x: x[0]) if outlet_press else (0.0, "N/A")

        v_cnt = len(violations)
        summary_banner = (
            f"📊 Vel: {min_vr[0]:.2f}..{max_vr[0]:.2f} m/s ({min_vr[1]} / {max_vr[1]})  |  "
            f"Junc P: {min_jpr[0]:.2f}..{max_jpr[0]:.2f} m  |  "
            f"Outlet P: {min_opr[0]:.2f}..{max_opr[0]:.2f} m  |  "
            f"Violations: {v_cnt}"
        )
        self.lbl_hyd_summary.setText(summary_banner)
        self.lbl_hyd_summary.setStyleSheet("font-weight: bold; color: #b71c1c; font-size: 11px;" if v_cnt > 0 else "font-weight: bold; color: #1b5e20; font-size: 11px;")

        for viol in violations:
            geom_w = self.build_highlight_geom_from_dict(viol)
            self.add_notification_item(self.lst_notifications, viol["text"], geom_w, viol.get("fid"), viol.get("color", "#c62828"))

        if v_cnt == 0:
            ok_item = QListWidgetItem("✅ All active pipes, junctions, and outlets are within the configured Velocity and Pressure limits!")
            ok_item.setForeground(QColor("#2e7d32"))
            self.lst_notifications.addItem(ok_item)

        self._schedule_auto_save()
        self.log_info(f"✅ Local limits check, styles & labels applied ({v_cnt} violations found — Auto-Saved).")

    def build_pipe_label_expression(self, layer=None):
        lyr = layer or self.get_active_pipe_layer()
        f_lbl = self.resolve_actual_field_name(lyr, "Label")
        f_len = self.resolve_actual_field_name(lyr, "Length (Scaled) (m)")
        f_flw = self.resolve_actual_field_name(lyr, "Flow (L/s)")
        f_dia = self.resolve_actual_field_name(lyr, "Diameter (mm)")
        f_vel = self.resolve_actual_field_name(lyr, "Velocity (m/s)")
        f_hl  = self.resolve_actual_field_name(lyr, "Headloss (m)")

        parts = []
        if self.chk_pl_name.isChecked(): parts.append(f"\"{f_lbl}\"")
        if self.chk_pl_len.isChecked(): parts.append(f"concat('L = ', round(\"{f_len}\", 1), 'm')")
        if self.chk_pl_flow.isChecked(): parts.append(f"concat('Q = ', round(\"{f_flw}\", 1))")
        if self.chk_pl_dia.isChecked(): parts.append(f"concat('D = ', round(\"{f_dia}\", 0))")
        if self.chk_pl_vel.isChecked(): parts.append(f"concat('V = ', round(\"{f_vel}\", 2))")
        if self.chk_pl_hl.isChecked(): parts.append(f"concat('HL = ', round(\"{f_hl}\", 3), 'm')")
        return ("concat(" + ", ' | ', ".join(parts) + ")") if parts else ""

    def build_outlet_end_label_expression(self, layer=None):
        """
        Builds the vertical multi-line Outlet label expression on the unified Pipeline Layer:
          Chak_23
          14.16 Ha
          Q = 8
          HGL = 256.82m
          P = -0.50m
        """
        lyr = layer or self.get_active_pipe_layer()
        f_stop = self.resolve_actual_field_name(lyr, "Stop Node")
        f_chak = self.resolve_actual_field_name(lyr, "Chak Name")
        f_area = self.resolve_actual_field_name(lyr, "Chak Area (Ha)")
        f_demd = self.resolve_actual_field_name(lyr, "Outlet Demand (L/s)")
        f_ze   = self.resolve_actual_field_name(lyr, "Stop Elev (m)")
        f_hgle = self.resolve_actual_field_name(lyr, "Hydraulic Grade (Stop) (m)")
        f_pre  = self.resolve_actual_field_name(lyr, "Pressure (Stop) (m H2O)")

        parts = []
        if self.chk_ol_name.isChecked():
            parts.append(f"coalesce(nullif(\"{f_chak}\", ''), \"{f_stop}\")")
        if self.chk_ol_area.isChecked():
            parts.append(f"concat(round(\"{f_area}\", 2), ' Ha')")
        if self.chk_ol_flow.isChecked():
            parts.append(f"concat('Q = ', round(\"{f_demd}\", 2))")
        if self.chk_ol_elev.isChecked():
            parts.append(f"concat('Z = ', round(\"{f_ze}\", 2), 'm')")
        if self.chk_ol_hgl.isChecked():
            parts.append(f"concat('HGL = ', round(\"{f_hgle}\", 2), 'm')")
        if self.chk_ol_press.isChecked():
            parts.append(f"concat('P = ', round(\"{f_pre}\", 2), 'm')")
        return ("concat(" + ", '\n', ".join(parts) + ")") if parts else ""

    def build_junction_end_label_expression(self, layer=None):
        """Builds the vertical multi-line Junction label expression on the unified Pipeline Layer."""
        if not self.chk_jl_show.isChecked():
            return ""
        lyr = layer or self.get_active_pipe_layer()
        f_stop = self.resolve_actual_field_name(lyr, "Stop Node")
        f_ze   = self.resolve_actual_field_name(lyr, "Stop Elev (m)")
        f_hgle = self.resolve_actual_field_name(lyr, "Hydraulic Grade (Stop) (m)")
        f_pre  = self.resolve_actual_field_name(lyr, "Pressure (Stop) (m H2O)")

        parts = []
        if self.chk_ol_name.isChecked():
            parts.append(f"\"{f_stop}\"")
        if self.chk_ol_elev.isChecked():
            parts.append(f"concat('Z = ', round(\"{f_ze}\", 2), 'm')")
        if self.chk_ol_hgl.isChecked():
            parts.append(f"concat('HGL = ', round(\"{f_hgle}\", 2), 'm')")
        if self.chk_ol_press.isChecked():
            parts.append(f"concat('P = ', round(\"{f_pre}\", 2), 'm')")
        return ("concat(" + ", '\n', ".join(parts) + ")") if parts else ""

    def _build_pal_settings(self, expr_str, font_size_pt, color_q, is_end_point=False, quad_below=False):
        pal = QgsPalLayerSettings()
        pal.isExpression = True
        pal.fieldName = expr_str
        if is_end_point:
            pal.geometryGeneratorEnabled = True
            pal.geometryGenerator = "end_point($geometry)"
            pal.geometryGeneratorType = _WKB_POINT_GEOM
            if hasattr(QgsPalLayerSettings, "MultiCenter"):
                pal.multilineAlign = _enum(QgsPalLayerSettings, "MultiLineAlign", "MultiCenter")
            pal.placement = _enum(QgsPalLayerSettings, "Placement", "OffsetFromPoint") or _enum(QgsPalLayerSettings, "Placement", "AroundPoint")
            if hasattr(QgsPalLayerSettings, "OffsetFromPoint"):
                pal.quadOffset = _enum(QgsPalLayerSettings, "QuadrantPosition", "QuadrantBelowRight") if quad_below else _enum(QgsPalLayerSettings, "QuadrantPosition", "QuadrantAboveRight")
                pal.xOffset = 1.6
                pal.yOffset = 1.0 if quad_below else -1.0
        else:
            pal.placement = _enum(QgsPalLayerSettings, "Placement", "Parallel") or _enum(QgsPalLayerSettings, "Placement", "Line")
            if hasattr(QgsPalLayerSettings, "AboveLine"):
                pal.linePlacementFlags = QgsPalLayerSettings.AboveLine
            pal.dist = 1.2
        pal.scaleVisibility = self.chk_scale_vis.isChecked()
        if pal.scaleVisibility:
            pal.minimumScale = float(self.spn_label_scale.value())
            pal.maximumScale = 0.0
        fmt = QgsTextFormat()
        fnt = QFont("Segoe UI", int(round(font_size_pt)))
        fnt.setBold(True)
        fmt.setFont(fnt)
        fmt.setSize(float(font_size_pt))
        fmt.setColor(color_q)
        buf = QgsTextBufferSettings()
        buf.setEnabled(True)
        buf.setSize(1.0)
        buf.setColor(QColor(255, 255, 255))
        fmt.setBuffer(buf)
        pal.setFormat(fmt)
        return pal

    def apply_unified_single_layer_labels(self, layer):
        """
        Applies multi-rule labeling on the single Pipeline Vector Layer:
          - Rule 1: Pipe Body Center Label (Q / V / D / L)
          - Rule 2: Outlet End-Vertex Label via end_point($geometry)
          - Rule 3: Junction End-Vertex Label via end_point($geometry)
        """
        if not layer or not layer.isValid():
            return
        f_ntype = self.resolve_actual_field_name(layer, "Node_Type")
        pipe_expr = self.build_pipe_label_expression(layer)
        outlet_expr = self.build_outlet_end_label_expression(layer)
        junc_expr = self.build_junction_end_label_expression(layer)

        f_names_sig = set(layer.fields().names())
        f_vt_lbl_sig = self.resolve_actual_field_name(layer, "Valve Type")
        f_vc_lbl_sig = self.resolve_actual_field_name(layer, "Valve Chainage (m)")
        f_vs_lbl_sig = self.resolve_actual_field_name(layer, "Valve Setting (m)")
        f_vl_lbl_sig = self.resolve_actual_field_name(layer, "Valve Loss (m)")
        f_sn_l_sig = self.resolve_actual_field_name(layer, "Start Node")
        has_valve_lbl_cols = (f_vt_lbl_sig in f_names_sig and f_vc_lbl_sig in f_names_sig)
        lbl_sig = (
            pipe_expr, outlet_expr, junc_expr, f_ntype, f_vt_lbl_sig, f_sn_l_sig,
            has_valve_lbl_cols, (f_vs_lbl_sig in f_names_sig), (f_vl_lbl_sig in f_names_sig),
            bool(self.chk_vl_details.isChecked()) if hasattr(self, "chk_vl_details") else False,
            round(float(self.spn_pipe_font.value()), 2),
            round(float(self.spn_outlet_font.value()), 2),
            bool(self.chk_scale_vis.isChecked()),
            round(float(self.spn_label_scale.value()), 1)
        )
        if not pipe_expr and not outlet_expr and not junc_expr:
            layer.setLabelsEnabled(False)
            try:
                setattr(layer, "_pdn_lbl_sig", lbl_sig)
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            layer.triggerRepaint()
            return

        if getattr(layer, "_pdn_lbl_sig", None) == lbl_sig and layer.labelsEnabled():
            layer.triggerRepaint()
            return

        f_flw_lbl = self.resolve_actual_field_name(layer, "Flow (L/s)")
        has_flow_col = (f_flw_lbl in layer.fields().names())
        active_flow_filter = f'coalesce("{f_flw_lbl}", 0) > 0.0001' if has_flow_col else ""

        root_lbl_rule = QgsRuleBasedLabeling.Rule(None)
        if pipe_expr:
            pal_p = self._build_pal_settings(pipe_expr, self.spn_pipe_font.value(), QColor("#000dff"), is_end_point=False)
            r_p = QgsRuleBasedLabeling.Rule(pal_p)
            r_p.setDescription("Pipe Body Label")
            if active_flow_filter:
                r_p.setFilterExpression(active_flow_filter)
            root_lbl_rule.appendChild(r_p)

        if outlet_expr:
            pal_o = self._build_pal_settings(outlet_expr, self.spn_outlet_font.value(), QColor(0, 100, 45), is_end_point=True, quad_below=False)
            r_o = QgsRuleBasedLabeling.Rule(pal_o)
            r_o.setDescription("Outlet End-Vertex Label")
            r_o.setFilterExpression(
                f'"{f_ntype}" = \'Outlet\' AND {active_flow_filter}' if active_flow_filter else f'"{f_ntype}" = \'Outlet\''
            )
            root_lbl_rule.appendChild(r_o)

        if junc_expr:
            pal_j = self._build_pal_settings(junc_expr, max(self.spn_outlet_font.value() - 0.5, 5.0), QColor(140, 65, 5), is_end_point=True, quad_below=True)
            r_j = QgsRuleBasedLabeling.Rule(pal_j)
            r_j.setDescription("Junction End-Vertex Label")
            r_j.setFilterExpression(
                f'"{f_ntype}" = \'Junction\' AND {active_flow_filter}' if active_flow_filter else f'"{f_ntype}" = \'Junction\''
            )
            root_lbl_rule.appendChild(r_j)

        # Rule 3b: Source Node Label (Start Node + Start HGL) via start_point($geometry)
        f_sn_l = self.resolve_actual_field_name(layer, "Start Node")
        f_hs_l = self.resolve_actual_field_name(layer, "HGL (Start) (m)")
        if f_sn_l in layer.fields().names() and f_hs_l in layer.fields().names():
            src_expr = f"concat(\"{f_sn_l}\", '\nHGL = ', round(\"{f_hs_l}\", 3), 'm')"
            pal_src = self._build_pal_settings(src_expr, max(self.spn_outlet_font.value(), 7.0), QColor(13, 71, 161), is_end_point=True, quad_below=False)
            pal_src.geometryGenerator = "start_point($geometry)"
            r_src = QgsRuleBasedLabeling.Rule(pal_src)
            r_src.setDescription("Source Node Label")
            r_src.setFilterExpression(f"upper(\"{f_sn_l}\") LIKE 'SRC%'")
            root_lbl_rule.appendChild(r_src)

        # Rule 4: Exact-location Valve Details label via line_interpolate_point($geometry, "Valve Chainage (m)")
        f_vt_lbl = self.resolve_actual_field_name(layer, "Valve Type")
        f_vs_lbl = self.resolve_actual_field_name(layer, "Valve Setting (m)")
        f_vc_lbl = self.resolve_actual_field_name(layer, "Valve Chainage (m)")
        f_vl_lbl = self.resolve_actual_field_name(layer, "Valve Loss (m)")
        f_names_l = layer.fields().names()
        if (
            getattr(self, "chk_vl_details", None) is not None and self.chk_vl_details.isChecked()
            and f_vt_lbl in f_names_l and f_vc_lbl in f_names_l
        ):
            vs_ref = f'coalesce("{f_vs_lbl}", 0)' if f_vs_lbl in f_names_l else "0"
            vl_ref = f'coalesce("{f_vl_lbl}", 0)' if f_vl_lbl in f_names_l else "0"
            v_expr = (
                f"CASE "
                f"WHEN upper(trim(to_string(\"{f_vt_lbl}\"))) IN ('OPEN','CLOSED','ISOLATION') THEN upper(trim(to_string(\"{f_vt_lbl}\"))) "
                f"WHEN {vl_ref} > 0 THEN concat(upper(trim(to_string(\"{f_vt_lbl}\"))), '\nSet = ', round({vs_ref}, 1), 'm\ndH = ', round({vl_ref}, 3), 'm') "
                f"ELSE concat(upper(trim(to_string(\"{f_vt_lbl}\"))), '\nSet = ', round({vs_ref}, 1), 'm') END"
            )
            pal_v = self._build_pal_settings(v_expr, max(self.spn_outlet_font.value(), 7.0), QColor(173, 20, 87), is_end_point=True, quad_below=False)
            pal_v.priority = 10
            pal_v.displayAll = True
            with contextlib.suppress(Exception):
                ps_v = pal_v.placementSettings()
                if hasattr(Qgis, "LabelOverlapHandling") and hasattr(ps_v, "setOverlapHandling"):
                    ps_v.setOverlapHandling(Qgis.LabelOverlapHandling.AllowOverlapIfRequired)
                    pal_v.setPlacementSettings(ps_v)
            ch_expr = f'coalesce("{f_vc_lbl}", length($geometry)/2.0)'
            pal_v.geometryGenerator = (
                f"coalesce("
                f"line_interpolate_point(line_merge($geometry), {ch_expr}), "
                f"line_interpolate_point(geometry_n($geometry, 1), {ch_expr}), "
                f"centroid($geometry))"
            )
            r_v = QgsRuleBasedLabeling.Rule(pal_v)
            r_v.setDescription("Valve Location Label")
            r_v.setFilterExpression(f"\"{f_vt_lbl}\" IS NOT NULL AND trim(to_string(\"{f_vt_lbl}\")) != ''")
            root_lbl_rule.appendChild(r_v)

        layer.setLabeling(QgsRuleBasedLabeling(root_lbl_rule))
        layer.setLabelsEnabled(True)
        try:
            setattr(layer, "_pdn_lbl_sig", lbl_sig)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        layer.triggerRepaint()

    def _refresh_open_elevation_profile_canvases(self):
        """Triggers live redraw on any open QGIS Elevation Profile dock canvases."""
        try:
            main_win = _get_iface().mainWindow()
            if main_win is not None:
                for w in main_win.findChildren(QWidget):
                    cls_name = w.metaObject().className() if hasattr(w, "metaObject") and w.metaObject() else ""
                    if "ElevationProfile" in cls_name or "ProfileCanvas" in cls_name:
                        if hasattr(w, "refresh"):
                            try:
                                w.refresh()
                            except Exception as _ex:
                                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                        w.update()
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def refresh_active_labels_only(self):
        p_lyr = self.get_active_pipe_layer()
        if p_lyr and p_lyr.isValid():
            self.apply_unified_single_layer_labels(p_lyr)
            self.apply_unified_single_layer_symbology(p_lyr)
        _get_iface().mapCanvas().refresh()
        self._schedule_auto_save()
        self.log_info("Applied unified Pipe, Junction, and Outlet labels & styles (Auto-Saved).")

    def add_layer_to_group(self, project, group_node, layer, visible=True):
        project.addMapLayer(layer, False)
        node = group_node.addLayer(layer)
        if node is not None:
            node.setItemVisibilityChecked(visible)

    def _get_autosave_dir(self) -> str:
        """
        Returns a permanent folder on disk next to the current QGIS project or input pipe layer
        (falling back to ~/Documents/PDN_AutoSave) so generated layers and project backups are never lost.
        """
        candidates = []
        try:
            proj_file = QgsProject.instance().fileName()
            if proj_file:
                p_dir = os.path.dirname(os.path.abspath(proj_file))
                if os.path.isdir(p_dir):
                    candidates.append(os.path.join(p_dir, "PDN_AutoSave"))
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        try:
            for lyr in (self.cmb_pipes.currentLayer(), self.cmb_chaks.currentLayer(), self.cmb_sources.currentLayer()):
                if lyr and lyr.isValid() and lyr.providerType() != "memory":
                    raw_src = lyr.source().split("|")[0].strip()
                    if raw_src and os.path.exists(raw_src):
                        l_dir = os.path.dirname(os.path.abspath(raw_src))
                        if os.path.isdir(l_dir):
                            candidates.append(os.path.join(l_dir, "PDN_AutoSave"))
                            break
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        candidates.append(os.path.join(os.path.expanduser("~"), "Documents", "PDN_AutoSave"))
        candidates.append(os.path.join(tempfile.gettempdir(), "PDN_AutoSave"))

        for folder in candidates:
            try:
                os.makedirs(folder, exist_ok=True)
                return folder
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                continue
        return tempfile.gettempdir()

    def _create_or_load_permanent_gpkg_layer(self, layer_name: str, geom_type_str: str, crs_obj, fields_list: list):
        """
        Creates a permanent GeoPackage (.gpkg) layer on disk in `PDN_AutoSave` so QGIS never treats
        generated layers as volatile 'Temporary Scratch Layers'. Falls back to memory layer only if disk is unwritable.
        """
        mem_lyr = QgsVectorLayer(f"{geom_type_str}?crs={crs_obj.authid()}", layer_name, "memory")
        pr_m = mem_lyr.dataProvider()
        pr_m.addAttributes(fields_list)
        mem_lyr.updateFields()

        try:
            safe_fname = re.sub(r'[<>:"/\\|?*]+', "_", layer_name).strip() or "PDN_Layer"
            gpkg_path = os.path.join(self._get_autosave_dir(), f"{safe_fname}.gpkg")
            tc = QgsProject.instance().transformContext()
            if hasattr(QgsVectorFileWriter, "SaveVectorOptions") and hasattr(QgsVectorFileWriter, "writeAsVectorFormatV3"):
                opts = QgsVectorFileWriter.SaveVectorOptions()
                opts.driverName = "GPKG"
                opts.layerName = safe_fname
                opts.fileEncoding = "UTF-8"
                opts.actionOnExistingFile = _enum(QgsVectorFileWriter, "ActionOnExistingFile", "CreateOrOverwriteFile")
                err, _, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(mem_lyr, gpkg_path, tc, opts)
            else:
                err, _ = QgsVectorFileWriter.writeAsVectorFormat(
                    mem_lyr, gpkg_path, "UTF-8", crs_obj, "GPKG"
                )
            if err == _enum(QgsVectorFileWriter, "WriterError", "NoError") and os.path.exists(gpkg_path):
                uri = f"{gpkg_path}|layername={safe_fname}"
                disk_lyr = QgsVectorLayer(uri, layer_name, "ogr")
                if disk_lyr and disk_lyr.isValid():
                    pr_d = disk_lyr.dataProvider()
                    existing_names = set(disk_lyr.fields().names())
                    missing = [f for f in fields_list if f.name() not in existing_names]
                    if missing:
                        pr_d.addAttributes(missing)
                        disk_lyr.updateFields()
                    pr_d.truncate()
                    return disk_lyr
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        return mem_lyr

    def _is_canvas_interaction_busy(self) -> bool:
        """Returns True if the user is actively grabbing a vertex, has a popup menu open, or a cloud task is queued/running."""
        if self.is_calculating or self._queued_calc_request is not None or self._is_updating_layers:
            return True
        if getattr(self, "node_shifter_tool", None) is not None and getattr(self.node_shifter_tool, "_grab_state", None) is not None:
            return True
        if getattr(self, "map_click_tool", None) is not None and getattr(self.map_click_tool, "_busy_popup", False):
            return True
        return False

    def _schedule_auto_save(self):
        """
        Schedules a 5s idle style flush and a 15s idle QGIS Project (.qgz) save
        so interactive Node Shifter / Map Click edits never pause the UI while guaranteeing zero lost work.
        """
        try:
            if hasattr(self, "_autosave_timer") and self._autosave_timer is not None:
                self._autosave_timer.start(5000)
            if hasattr(self, "_project_save_timer") and self._project_save_timer is not None:
                self._project_save_timer.start(15000)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _perform_auto_save_to_disk(self, force_flush: bool = False):
        """
        Non-blocking idle layer & style flush:
          1. Commits any open edit buffers on active/base layers.
          2. Saves sidecar .qml style & '=' labels (both in PDN_AutoSave and next to any disk .gpkg/.shp file)
             and exports any 'memory' layer to .gpkg without calling deprecated database style APIs or
             overwriting the active project's locked _attachments.zip file.
        """
        if not force_flush and self._is_canvas_interaction_busy():
            if hasattr(self, "_autosave_timer") and self._autosave_timer is not None:
                self._autosave_timer.start(5000)
            return
        try:
            proj = QgsProject.instance()
            autosave_dir = self._get_autosave_dir()
            tc = proj.transformContext()
            calc_lyr = self.last_calculated_pipe_layer if _is_qgis_obj_alive(self.last_calculated_pipe_layer) else None
            base_lyr = self.cmb_pipes.currentLayer() if (hasattr(self, "cmb_pipes") and _is_qgis_obj_alive(self.cmb_pipes.currentLayer())) else None

            for lyr in list(proj.mapLayers().values()):
                if not _is_qgis_obj_alive(lyr) or not isinstance(lyr, QgsVectorLayer):
                    continue
                if lyr.isEditable():
                    try:
                        lyr.commitChanges()
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                if lyr in (calc_lyr, base_lyr) or lyr.name() in ("HGL_Profile_Line", "Problem_Chaks"):
                    safe_name = re.sub(r'[<>:"/\\|?*]+', "_", lyr.name()).strip() or "Layer"
                    qml_path = os.path.join(autosave_dir, f"{safe_name}.qml")
                    try:
                        lyr.saveNamedStyle(qml_path)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    if lyr.providerType() == "ogr":
                        raw_src = lyr.source().split("|")[0].strip()
                        if raw_src and os.path.exists(raw_src):
                            sidecar_qml = os.path.splitext(raw_src)[0] + ".qml"
                            try:
                                lyr.saveNamedStyle(sidecar_qml)
                            except Exception as _ex:
                                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    elif lyr.providerType() == "memory":
                        gpkg_backup = os.path.join(autosave_dir, f"{safe_name}.gpkg")
                        try:
                            if hasattr(QgsVectorFileWriter, "SaveVectorOptions") and hasattr(QgsVectorFileWriter, "writeAsVectorFormatV3"):
                                opts = QgsVectorFileWriter.SaveVectorOptions()
                                opts.driverName = "GPKG"
                                opts.layerName = safe_name
                                opts.fileEncoding = "UTF-8"
                                opts.actionOnExistingFile = _enum(QgsVectorFileWriter, "ActionOnExistingFile", "CreateOrOverwriteFile")
                                QgsVectorFileWriter.writeAsVectorFormatV3(lyr, gpkg_backup, tc, opts)
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _perform_project_file_save(self, force_flush: bool = False):
        """
        Ensures all GeoPackage/Shapefile edits and sidecar .qml styles are flushed to disk.
        Only writes a fallback project file if the current QGIS project has never been saved to disk yet,
        preventing Windows file-lock warnings ('Unable to save zip file ..._attachments.zip') and
        preventing 'Project Has Changed on Disk' dialogs when the user presses Ctrl+S.
        """
        if not force_flush:
            if self._is_canvas_interaction_busy():
                if hasattr(self, "_project_save_timer") and self._project_save_timer is not None:
                    self._project_save_timer.start(15000)
                return
            if (hasattr(self, "btn_node_shifter") and self.btn_node_shifter.isChecked()) or (hasattr(self, "btn_map_tool") and self.btn_map_tool.isChecked()):
                if hasattr(self, "_project_save_timer") and self._project_save_timer is not None:
                    self._project_save_timer.start(15000)
                return
        try:
            self._perform_auto_save_to_disk(force_flush=force_flush)
            proj = QgsProject.instance()
            proj_path = proj.fileName()
            if not proj_path:
                autosave_dir = self._get_autosave_dir()
                base_lyr = self.cmb_pipes.currentLayer() if hasattr(self, "cmb_pipes") else None
                b_name = re.sub(r'[<>:"/\\|?*]+', "_", base_lyr.name()).strip() if _is_qgis_obj_alive(base_lyr) else "PDN_Network"
                proj_path = os.path.join(autosave_dir, f"{b_name}_AutoSaved_Project.qgs")
                proj.write(proj_path)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _get_project_settings_key(self) -> str:
        """Returns a stable QSettings key unique to the active QGIS project file path, or '' if unsaved."""
        try:
            proj = QgsProject.instance()
            fname = (proj.fileName() or "").strip() if proj is not None else ""
            if not fname:
                return ""
            norm_path = os.path.normcase(os.path.abspath(fname))
            digest = hashlib.sha256(norm_path.encode("utf-8", errors="ignore")).hexdigest()[:16]
            return f"PDN_Cloud_Project/{digest}/state_json"
        except Exception:
            return ""

    def _collect_project_state_dict(self) -> dict:
        """Collects all project-specific inputs, layer/field mappings, valves, Excel paste boxes, and overrides."""
        return {
            "modify_in_place": bool(self.rad_modify.isChecked()),
            "default_dia": float(self.spn_default_dia.value()),
            "pipe_layer": self.cmb_pipes.currentLayer().name() if self.cmb_pipes.currentLayer() else "",
            "source_layer": self.cmb_sources.currentLayer().name() if self.cmb_sources.currentLayer() else "",
            "chak_layer": self.cmb_chaks.currentLayer().name() if self.cmb_chaks.currentLayer() else "",
            "dem_layer": self.cmb_dem.currentLayer().name() if self.cmb_dem.currentLayer() else "",
            "valve_layer": self.cmb_valves.currentLayer().name() if self.cmb_valves.currentLayer() else "",
            "pipe_id": self.cmb_pipe_id.currentField() or "",
            "pipe_dia_f": self.cmb_pipe_dia_field.currentField() or "",
            "elev_s": self.cmb_elev_start.currentField() or "",
            "elev_e": self.cmb_elev_end.currentField() or "",
            "src_hgl": self.cmb_source_hgl.currentField() or "",
            "chak_id": self.cmb_chak_id.currentField() or "",
            "chak_area": self.cmb_chak_area.currentField() or "",
            "valve_type_f": self.cmb_valve_type.currentField() or "",
            "valve_set_f": self.cmb_valve_setting.currentField() or "",
            "duty": self.txt_duty.text().strip(),
            "round_7_8": bool(self.chk_round_7_8.isChecked()),
            "minor_pct": float(self.spn_minor_loss.value()),
            "def_cr": float(self.spn_default_cr.value()),
            "min_junc_press": float(self.spn_min_junc_press.value()),
            "max_junc_press": float(self.spn_max_junc_press.value()),
            "min_outlet_press": float(self.spn_min_outlet_press.value()),
            "max_outlet_press": float(self.spn_max_outlet_press.value()),
            "min_vel": float(self.spn_min_vel.value()),
            "max_vel": float(self.spn_max_vel.value()),
            "scale_vis": bool(self.chk_scale_vis.isChecked()),
            "label_scale": float(self.spn_label_scale.value()),
            "pipe_font": float(self.spn_pipe_font.value()),
            "outlet_font": float(self.spn_outlet_font.value()),
            "txt_excel_pipes": self.txt_excel_pipes.toPlainText(),
            "txt_chaks": self.txt_chaks.toPlainText(),
            "txt_valves": self.txt_valves.toPlainText() if _is_qgis_obj_alive(getattr(self, "txt_valves", None)) else "",
            "txt_boq": self.txt_boq.toPlainText(),
            "pro_snap": float(self.spn_pro_snap.value()),
            "pro_dangle": float(self.spn_pro_dangle.value()),
            "free_snap": float(self.spn_free_snap.value()),
            "free_dangle": float(self.spn_free_dangle.value()),
            "ignore_x_crossing": bool(self._should_ignore_x_crossings()),
            "map_click_dia_overrides": dict(self.map_click_dia_overrides),
        }

    def _apply_project_defaults(self, silent: bool = True):
        """Resets all project-specific UI inputs, valves, Excel paste boxes, and caches without touching user login."""
        self.custom_label_dia_map.clear()
        self.map_click_dia_overrides.clear()
        self._shifter_geom_overrides.clear()
        self._shifter_undo_stack.clear()
        self._shifter_redo_stack.clear()
        self._update_undo_redo_buttons()
        self._cached_calc_state = None
        self.last_calculated_pipe_layer = None
        self.last_calculated_outlet_layer = None
        self.last_calculated_junction_layer = None

        self.rad_modify.setChecked(False)
        self.rad_new_layer.setChecked(True)
        self.spn_default_dia.setValue(200.0)
        for cmb in (
            self.cmb_pipes, self.cmb_sources, self.cmb_chaks, self.cmb_dem, self.cmb_valves,
            self.cmb_pro_pipes, self.cmb_pro_sources, self.cmb_free_pipes, self.cmb_free_sources
        ):
            with contextlib.suppress(Exception):
                cmb.setLayer(None)
        for fcmb in (
            self.cmb_pipe_id, self.cmb_pipe_dia_field, self.cmb_elev_start, self.cmb_elev_end,
            self.cmb_source_hgl, self.cmb_chak_id, self.cmb_chak_area,
            self.cmb_valve_type, self.cmb_valve_setting
        ):
            with contextlib.suppress(Exception):
                fcmb.setField("")

        self.txt_duty.setText("0.52")
        self.chk_round_7_8.setChecked(False)
        self.spn_minor_loss.setValue(10.0)
        self.spn_default_cr.setValue(1.0)
        self.spn_pro_snap.setValue(0.60)
        self.spn_pro_dangle.setValue(2.50)
        self.spn_free_snap.setValue(0.60)
        self.spn_free_dangle.setValue(2.50)
        self.spn_min_junc_press.setValue(-0.50)
        self.spn_max_junc_press.setValue(7.00)
        self.spn_min_outlet_press.setValue(0.60)
        self.spn_max_outlet_press.setValue(8.00)
        self.spn_min_vel.setValue(0.60)
        self.spn_max_vel.setValue(1.50)
        self.chk_scale_vis.setChecked(True)
        self.spn_label_scale.setValue(10000)
        self.spn_pipe_font.setValue(8.0)
        self.spn_outlet_font.setValue(8.0)
        if hasattr(self, "chk_free_ignore_x"):
            self.chk_free_ignore_x.setChecked(False)
        if hasattr(self, "chk_pro_ignore_x"):
            self.chk_pro_ignore_x.setChecked(False)

        self.txt_excel_pipes.setPlainText("")
        self.txt_chaks.setPlainText("")
        if _is_qgis_obj_alive(getattr(self, "txt_valves", None)):
            self.txt_valves.setPlainText("")
        if getattr(self, "_default_boq_text", ""):
            self.txt_boq.setPlainText(self._default_boq_text)

        if not silent:
            _get_iface().messageBar().pushMessage(
                LOG_TAG, "Project-specific inputs and valves reset to defaults.", level=_MSG_INFO, duration=3
            )

    def save_current_settings(self):
        # 1. Global settings: only login credentials stay shared across all QGIS projects
        s = self.settings
        p = self.SETTINGS_PREFIX
        s.setValue(p + "user_id", self.txt_user_id.text().strip())
        s.setValue(p + "api_key", self.txt_api_key.text().strip())

        # 2. Project-specific settings: embed in active QGIS project (.qgz/.qgs) + per-file QSettings mirror
        try:
            proj_data = self._collect_project_state_dict()
            state_json = json.dumps(proj_data)
            proj = QgsProject.instance()
            if proj is not None:
                proj.writeEntry("PDN_Hydraulic_Cloud", "project_state_json", state_json)
            proj_key = self._get_project_settings_key()
            if proj_key:
                s.setValue(proj_key, state_json)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def load_saved_settings(self):
        # 1. Load global login credentials
        s = self.settings
        p = self.SETTINGS_PREFIX
        p_leg = getattr(self, "LEGACY_SETTINGS_PREFIX", "PDN_Advance_Cloud_Client_v3/")
        uid_saved = s.value(p + "user_id") or s.value(p_leg + "user_id")
        key_saved = s.value(p + "api_key") or s.value(p_leg + "api_key")
        if uid_saved:
            self.txt_user_id.setText(str(uid_saved))
        if key_saved:
            self.txt_api_key.setText(str(key_saved))

        # 2. Always reset project-specific inputs & valves first so old project data never leaks
        self._apply_project_defaults(silent=True)

        # 3. Read project-specific state: prefer embedded .qgz/.qgs entry, then per-file QSettings mirror
        raw_state = ""
        try:
            proj = QgsProject.instance()
            if proj is not None:
                val, ok = proj.readEntry("PDN_Hydraulic_Cloud", "project_state_json", "")
                if ok and val:
                    raw_state = str(val)
        except Exception:
            raw_state = ""

        if not raw_state:
            proj_key = self._get_project_settings_key()
            if proj_key:
                mirror_val = s.value(proj_key, "")
                if mirror_val:
                    raw_state = str(mirror_val)

        if not raw_state:
            return  # New / unconfigured project file -> stays cleanly reset to defaults

        try:
            d = json.loads(raw_state)
            if not isinstance(d, dict):
                return
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            return

        def set_lyr(cmb, name):
            if not name:
                return
            for lyr in QgsProject.instance().mapLayers().values():
                if lyr.name() == name:
                    cmb.setLayer(lyr)
                    break

        if "modify_in_place" in d:
            is_mod = bool(d["modify_in_place"])
            self.rad_modify.setChecked(is_mod)
            self.rad_new_layer.setChecked(not is_mod)
        if d.get("default_dia") is not None:
            self.spn_default_dia.setValue(float(d["default_dia"]))

        pipe_lyr_name = str(d.get("pipe_layer") or "")
        src_lyr_name = str(d.get("source_layer") or "")
        chak_lyr_name = str(d.get("chak_layer") or "")
        dem_lyr_name = str(d.get("dem_layer") or "")
        valve_lyr_name = str(d.get("valve_layer") or "")

        set_lyr(self.cmb_pipes, pipe_lyr_name)
        set_lyr(self.cmb_sources, src_lyr_name)
        set_lyr(self.cmb_chaks, chak_lyr_name)
        set_lyr(self.cmb_dem, dem_lyr_name)
        set_lyr(self.cmb_valves, valve_lyr_name)
        set_lyr(self.cmb_pro_pipes, pipe_lyr_name)
        set_lyr(self.cmb_pro_sources, src_lyr_name)
        set_lyr(self.cmb_free_pipes, pipe_lyr_name)
        set_lyr(self.cmb_free_sources, src_lyr_name)

        if d.get("pipe_id"): self.cmb_pipe_id.setField(str(d["pipe_id"]))
        if d.get("pipe_dia_f"): self.cmb_pipe_dia_field.setField(str(d["pipe_dia_f"]))
        if d.get("elev_s"): self.cmb_elev_start.setField(str(d["elev_s"]))
        if d.get("elev_e"): self.cmb_elev_end.setField(str(d["elev_e"]))
        if d.get("src_hgl"): self.cmb_source_hgl.setField(str(d["src_hgl"]))
        if d.get("chak_id"): self.cmb_chak_id.setField(str(d["chak_id"]))
        if d.get("chak_area"): self.cmb_chak_area.setField(str(d["chak_area"]))
        if d.get("valve_type_f"): self.cmb_valve_type.setField(str(d["valve_type_f"]))
        if d.get("valve_set_f"): self.cmb_valve_setting.setField(str(d["valve_set_f"]))
        if d.get("duty"): self.txt_duty.setText(str(d["duty"]))
        if "round_7_8" in d: self.chk_round_7_8.setChecked(bool(d["round_7_8"]))
        if d.get("minor_pct") is not None: self.spn_minor_loss.setValue(float(d["minor_pct"]))
        if d.get("def_cr") is not None: self.spn_default_cr.setValue(float(d["def_cr"]))
        if d.get("min_junc_press") is not None: self.spn_min_junc_press.setValue(float(d["min_junc_press"]))
        if d.get("max_junc_press") is not None: self.spn_max_junc_press.setValue(float(d["max_junc_press"]))
        if d.get("min_outlet_press") is not None: self.spn_min_outlet_press.setValue(float(d["min_outlet_press"]))
        if d.get("max_outlet_press") is not None: self.spn_max_outlet_press.setValue(float(d["max_outlet_press"]))
        if d.get("min_vel") is not None: self.spn_min_vel.setValue(float(d["min_vel"]))
        if d.get("max_vel") is not None: self.spn_max_vel.setValue(float(d["max_vel"]))
        if "scale_vis" in d: self.chk_scale_vis.setChecked(bool(d["scale_vis"]))
        if d.get("label_scale") is not None: self.spn_label_scale.setValue(float(d["label_scale"]))
        if d.get("pipe_font") is not None: self.spn_pipe_font.setValue(float(d["pipe_font"]))
        if d.get("outlet_font") is not None: self.spn_outlet_font.setValue(float(d["outlet_font"]))
        if d.get("txt_excel_pipes") is not None: self.txt_excel_pipes.setPlainText(str(d["txt_excel_pipes"]))
        if d.get("txt_chaks") is not None: self.txt_chaks.setPlainText(str(d["txt_chaks"]))
        if d.get("txt_valves") is not None and _is_qgis_obj_alive(getattr(self, "txt_valves", None)):
            self.txt_valves.setPlainText(str(d["txt_valves"]))
        if d.get("txt_boq"): self.txt_boq.setPlainText(str(d["txt_boq"]))
        if d.get("pro_snap") is not None: self.spn_pro_snap.setValue(float(d["pro_snap"]))
        if d.get("pro_dangle") is not None: self.spn_pro_dangle.setValue(float(d["pro_dangle"]))
        if d.get("free_snap") is not None: self.spn_free_snap.setValue(float(d["free_snap"]))
        if d.get("free_dangle") is not None: self.spn_free_dangle.setValue(float(d["free_dangle"]))
        if "ignore_x_crossing" in d:
            _ign_x = bool(d["ignore_x_crossing"])
            if hasattr(self, "chk_free_ignore_x"): self.chk_free_ignore_x.setChecked(_ign_x)
            if hasattr(self, "chk_pro_ignore_x"): self.chk_pro_ignore_x.setChecked(_ign_x)
        try:
            loaded_ov = d.get("map_click_dia_overrides")
            if isinstance(loaded_ov, dict):
                self.map_click_dia_overrides = {str(k).strip().upper(): float(v) for k, v in loaded_ov.items()}
                self.custom_label_dia_map.update(self.map_click_dia_overrides)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def reset_defaults(self):
        try:
            proj = QgsProject.instance()
            if proj is not None:
                proj.removeEntry("PDN_Hydraulic_Cloud", "project_state_json")
            proj_key = self._get_project_settings_key()
            if proj_key:
                self.settings.remove(proj_key)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        self._apply_project_defaults(silent=False)

    def toggle_customize_top_panel(self):
        """Arranges QGIS top toolbars into the clean 2-row PDN layout on click, or restores previous toolbars."""
        ifc = _get_iface()
        main_win = ifc.mainWindow() if ifc is not None else None
        if main_win is None:
            return
        all_tbs = [tb for tb in main_win.findChildren(QToolBar) if _is_qgis_obj_alive(tb)]
        is_apply = bool(self.btn_customize_top_panel.isChecked())

        if is_apply:
            # Snapshot user's current toolbar visibility once so it can be cleanly restored
            if self._saved_qgis_toolbar_visibility is None:
                self._saved_qgis_toolbar_visibility = {
                    (tb.objectName() or tb.windowTitle()): tb.isVisible() for tb in all_tbs
                }

            row1_specs = [
                ("mSelectionToolBar", ("selection toolbar", "selection")),
                ("mDigitizeToolBar", ("digitizing toolbar", "digitizing")),
                ("mAdvancedDigitizeToolBar", ("advanced digitizing toolbar", "advanced digitizing")),
            ]
            row2_specs = [
                ("mSnappingToolBar", ("snapping toolbar", "snapping")),
                ("mAttributesToolBar", ("attributes toolbar", "attributes")),
            ]

            def _find_tb(obj_name, title_keys):
                for tb in all_tbs:
                    if (tb.objectName() or "") == obj_name:
                        return tb
                for tb in all_tbs:
                    t = (tb.windowTitle() or "").strip().lower()
                    if any(t == k for k in title_keys):
                        return tb
                return None

            row1_tbs = [tb for obj_n, tks in row1_specs if (tb := _find_tb(obj_n, tks)) is not None]
            row2_tbs = [tb for obj_n, tks in row2_specs if (tb := _find_tb(obj_n, tks)) is not None]
            keep_ids = {id(tb) for tb in (row1_tbs + row2_tbs)}

            # Hide all other toolbars
            for tb in all_tbs:
                if id(tb) not in keep_ids:
                    with contextlib.suppress(Exception):
                        tb.hide()

            # Arrange Row 1 then break then Row 2 at top toolbar area
            for tb in row1_tbs:
                with contextlib.suppress(Exception):
                    main_win.removeToolBarBreak(tb)
                    main_win.addToolBar(_QT_TOP_TOOLBAR, tb)
                    tb.show()
            if row1_tbs and row2_tbs:
                with contextlib.suppress(Exception):
                    main_win.addToolBarBreak(_QT_TOP_TOOLBAR)
            for tb in row2_tbs:
                with contextlib.suppress(Exception):
                    main_win.addToolBar(_QT_TOP_TOOLBAR, tb)
                    tb.show()

            self.btn_customize_top_panel.setText("Restore Top Panel")
            ifc.messageBar().pushMessage(
                LOG_TAG,
                "Top panel customized (Row 1: Selection, Digitizing, Advanced Digitizing | Row 2: Snapping, Attributes).",
                level=_MSG_INFO,
                duration=3,
            )
        else:
            saved = self._saved_qgis_toolbar_visibility or {}
            for tb in all_tbs:
                key = tb.objectName() or tb.windowTitle()
                if key in saved:
                    with contextlib.suppress(Exception):
                        tb.setVisible(bool(saved[key]))
            self._saved_qgis_toolbar_visibility = None
            self.btn_customize_top_panel.setText("Customize Top Panel")
            ifc.messageBar().pushMessage(
                LOG_TAG, "Previous QGIS toolbars restored.", level=_MSG_INFO, duration=3
            )

    # ==========================================================================
    # LOCAL SPATIAL JOIN (QgsSpatialIndex) & DEMAND STAMPING
    # ==========================================================================
    def perform_local_spatial_join_and_stamp(
        self,
        pipe_layer,
        pipes_payload,
        sources_payload,
        chak_layer,
        xform_chak,
        snap_tol,
        duty_lps_ha=0.52,
        round_7_8=True,
        pasted_areas=None
    ):
        """Matches pipe endpoints to Chak polygons locally via QgsSpatialIndex; all hydraulic computation runs in the cloud."""
        spatial_idx = QgsSpatialIndex()
        chak_records = {}
        chak_geom_cache = {}
        chak_f_names = chak_layer.fields().names() if (chak_layer and chak_layer.isValid()) else []
        f_cid = self.cmb_chak_id.currentField() if hasattr(self, "cmb_chak_id") else ""
        f_carea = self.cmb_chak_area.currentField() if hasattr(self, "cmb_chak_area") else ""

        total_area_ha = 0.0
        chaks_meta = []
        if chak_layer and chak_layer.isValid():
            for c_feat in chak_layer.getFeatures():
                c_geom = QgsGeometry(c_feat.geometry())
                if not c_geom or c_geom.isEmpty():
                    continue
                if xform_chak:
                    try:
                        c_geom.transform(xform_chak)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                try:
                    if QgsWkbTypes.isCurvedType(c_geom.wkbType()):
                        c_geom = QgsGeometry(c_geom.constGet().segmentize())
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

                cid_int = int(c_feat.id())
                chak_geom_cache[cid_int] = QgsGeometry(c_geom)
                c_name = self.safe_str(c_feat[f_cid], f"Chak_{cid_int}") if (f_cid and f_cid in chak_f_names) else f"Chak_{cid_int}"
                gis_ha = c_geom.area() / 10000.0
                attr_ha = self.safe_float(c_feat[f_carea], gis_ha) if (f_carea and f_carea in chak_f_names) else gis_ha
                area_ha = float(attr_ha if (attr_ha and attr_ha > 0) else gis_ha)
                total_area_ha += area_ha

                idx_feat = QgsFeature(cid_int)
                idx_feat.setGeometry(c_geom)
                spatial_idx.addFeature(idx_feat)
                chak_records[cid_int] = {
                    "cid": cid_int,
                    "name": c_name,
                    "area_ha": round(area_ha, 4),
                    "geom": c_geom
                }
                chaks_meta.append({
                    "cid": cid_int,
                    "name": c_name,
                    "rings": [],
                    "area_ha": round(area_ha, 4)
                })

        def _match_point_to_chak(pt_xy_list):
            if not chak_records or not pt_xy_list:
                return None
            px, py = float(pt_xy_list[0]), float(pt_xy_list[1])
            pt_geom = QgsGeometry.fromPointXY(QgsPointXY(px, py))
            for cid in spatial_idx.intersects(QgsRectangle(px, py, px, py)):
                if chak_records[cid]["geom"].contains(pt_geom):
                    return chak_records[cid]
            s_box = QgsRectangle(px - snap_tol, py - snap_tol, px + snap_tol, py + snap_tol)
            best_c = None
            best_d = snap_tol
            for cid in spatial_idx.intersects(s_box):
                d = chak_records[cid]["geom"].distance(pt_geom)
                if d <= best_d:
                    best_d = d
                    best_c = chak_records[cid]
            return best_c

        for p in pipes_payload:
            p["local_demand_lps"] = 0.0
            p["chak_area_ha"] = 0.0
            p["chak_name"] = None
            pts = p.get("verts") or []
            if len(pts) >= 2:
                sc = _match_point_to_chak(pts[0])
                ec = _match_point_to_chak(pts[-1])
                p["start_chak_cid"] = sc["cid"] if sc else None
                p["start_chak_name"] = sc["name"] if sc else None
                p["start_chak_area_ha"] = sc["area_ha"] if sc else None
                p["end_chak_cid"] = ec["cid"] if ec else None
                p["end_chak_name"] = ec["name"] if ec else None
                p["end_chak_area_ha"] = ec["area_ha"] if ec else None
                p["length"] = round(_poly_len_2d(pts), 3)

        total_length_m = sum(float(p.get("length", 0.0)) for p in pipes_payload)
        return {
            "total_area_ha": round(total_area_ha, 4),
            "pipe_count": len(pipes_payload),
            "total_length_m": round(total_length_m, 3),
            "local_problem_chaks": None,
            "compat_chaks": chaks_meta,
            "chak_geom_cache": chak_geom_cache
        }

    # ==========================================================================
    # ALIGNMENT VALIDATION WORKFLOW (NO 'FREE' OR 'PRO' WORDS IN UI)
    # ==========================================================================
    def start_async_alignment(self, mode="pro_split"):
        if not self._ensure_user_agreement_accepted():
            return
        if self.is_calculating:
            return
        self.clear_highlight()
        self.save_current_settings()

        is_split_mode = (mode == "pro_split")
        req_action = "pro_alignment" if is_split_mode else "free_alignment"
        if not self.check_tool_permission_with_alert(req_action, force_refresh=False):
            return

        pipe_layer = self.cmb_pro_pipes.currentLayer() if is_split_mode else self.cmb_free_pipes.currentLayer()
        src_layer = self.cmb_pro_sources.currentLayer() if is_split_mode else self.cmb_free_sources.currentLayer()
        snap_tol = self.spn_pro_snap.value() if is_split_mode else self.spn_free_snap.value()
        dangle_tol = self.spn_pro_dangle.value() if is_split_mode else self.spn_free_dangle.value()
        target_list = self.lst_pro_issues if is_split_mode else self.lst_free_issues
        target_list.clear()

        if not self._run_preflight_input_guardrails(pipe_layer, src_layer, None, "Alignment Validation"):
            return

        user_id = self.txt_user_id.text().strip()
        api_key = self.txt_api_key.text().strip()

        proj = QgsProject.instance()
        if is_split_mode and not (pipe_layer.dataProvider().capabilities() & _enum(QgsVectorDataProvider, "Capability", "ChangeGeometries")):
            pipe_layer = pipe_layer.materialize(QgsFeatureRequest())
            pipe_layer.setName(f"{self.cmb_pro_pipes.currentLayer().name()}_Editable")
            proj.addMapLayer(pipe_layer)
            self.cmb_pro_pipes.setLayer(pipe_layer)

        work_crs = pipe_layer.crs()
        if work_crs.mapUnits() != _DIST_METERS:
            work_crs = proj.crs() if proj.crs().mapUnits() == _DIST_METERS else QgsCoordinateReferenceSystem("EPSG:32643")
        self.work_crs = work_crs

        xf_to_work = QgsCoordinateTransform(pipe_layer.crs(), work_crs, proj) if pipe_layer.crs() != work_crs else None
        xf_to_lyr = QgsCoordinateTransform(work_crs, pipe_layer.crs(), proj) if pipe_layer.crs() != work_crs else None
        xf_src = QgsCoordinateTransform(src_layer.crs(), work_crs, proj) if src_layer.crs() != work_crs else None

        f_names = pipe_layer.fields().names()
        f_lbl = self.cmb_pipe_id.currentField() or self.resolve_actual_field_name(pipe_layer, "Label")

        pipes_payload = []
        for f in pipe_layer.getFeatures():
            if not f.geometry() or f.geometry().isEmpty():
                continue
            gw = QgsGeometry(f.geometry())
            try:
                merged_gw = gw.mergeLines()
                if merged_gw and not merged_gw.isEmpty():
                    gw = merged_gw
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            if xf_to_work:
                try:
                    gw.transform(xf_to_work)
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            pts = [[round(v.x(), 3), round(v.y(), 3)] for v in gw.vertices()]
            if len(pts) >= 2:
                f_calc_lbl = self.resolve_actual_field_name(pipe_layer, "Label")
                lbl = ""
                if f_calc_lbl in f_names:
                    lbl = self.safe_str(f[f_calc_lbl], "")
                if not lbl and f_lbl in f_names:
                    lbl = self.safe_str(f[f_lbl], "")
                if not lbl:
                    lbl = f"P_{f.id()}"
                pipes_payload.append({
                    "fid": int(f.id()),
                    "label": lbl,
                    "verts": pts,
                    "length": round(gw.length(), 3)
                })

        sources_payload = []
        for sf in src_layer.getFeatures():
            if sf.geometry() and not sf.geometry().isEmpty():
                sg = QgsGeometry(sf.geometry())
                if xf_src:
                    try:
                        sg.transform(xf_src)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                for v in sg.vertices():
                    sources_payload.append({"fid": int(sf.id()), "x": round(v.x(), 3), "y": round(v.y(), 3), "hgl": 258.0})
                    break

        if not pipes_payload or not sources_payload:
            self.log_error("No valid pipe or source geometries found.")
            return

        payload_dict = {
            "mode": mode,
            "snap_tol": snap_tol,
            "dangle_tol": dangle_tol,
            "pipes": pipes_payload,
            "sources": sources_payload
        }

        self._pending_context = {
            "task_kind": "alignment",
            "mode": mode,
            "pipe_layer_id": pipe_layer.id(),
            "work_crs": work_crs,
            "xf_to_lyr": xf_to_lyr
        }

        self.is_calculating = True
        self.set_action_buttons_enabled(False)
        clean_msg = "Running Alignment Validation (Split Pipes)..." if is_split_mode else "Running Alignment Validation..."
        self.log_info(clean_msg)

        self.active_task = HydraulicCloudTask(
            clean_msg,
            "/api/v1/validate-alignment",
            user_id,
            api_key,
            payload_dict,
            self.on_alignment_task_success,
            self.on_cloud_calculation_error,
            device_id=self.device_id,
            action_type=req_action
        )
        self._register_background_task(self.active_task)

    def on_alignment_task_success(self, resp):
        self.is_calculating = False
        self.update_quota_badge_from_response(resp)
        self.set_action_buttons_enabled(True)
        ctx = self._pending_context
        self._pending_context = None
        if not ctx:
            return

        mode = ctx["mode"]
        is_split_mode = (mode == "pro_split")
        pipe_layer = QgsProject.instance().mapLayer(ctx["pipe_layer_id"])
        xf_to_lyr = ctx["xf_to_lyr"]
        target_list = self.lst_pro_issues if is_split_mode else self.lst_free_issues
        target_lbl = self.lbl_pro_summary if is_split_mode else self.lbl_free_summary
        target_list.clear()

        self._cached_calc_state = None
        if pipe_layer and pipe_layer.isValid():
            self.last_calculated_pipe_layer = pipe_layer
            healed_pipes = resp.get("healed_pipes", [])
            is_multi = QgsWkbTypes.isMultiType(pipe_layer.wkbType())
            orig_feats = {f.id(): f for f in pipe_layer.getFeatures()}
            f_vt_al = self.resolve_actual_field_name(pipe_layer, "Valve Type")
            f_vs_al = self.resolve_actual_field_name(pipe_layer, "Valve Setting (m)")
            f_vc_al = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
            p_fnames_al = pipe_layer.fields().names()
            split_parent_fids = {hp["fid"] for hp in healed_pipes if hp.get("is_split_child", False)}
            saved_split_valves = []
            split_child_labels = []
            if is_split_mode and split_parent_fids and f_vt_al in p_fnames_al and f_vc_al in p_fnames_al:
                for sp_fid in split_parent_fids:
                    of_v = orig_feats.get(sp_fid)
                    if of_v and of_v.hasGeometry() and not of_v.geometry().isEmpty():
                        vt_v = self.safe_str(of_v[f_vt_al], "").strip().upper()
                        if vt_v:
                            vs_v = self.safe_float(of_v[f_vs_al], 0.0) if f_vs_al in p_fnames_al else 0.0
                            vc_v = self.safe_float(of_v[f_vc_al], None)
                            gl_v = of_v.geometry().length()
                            ch_v = max(0.0, min(gl_v, float(vc_v))) if vc_v is not None else (0.5 * gl_v)
                            pt_v = of_v.geometry().interpolate(ch_v)
                            if pt_v and not pt_v.isEmpty():
                                saved_split_valves.append({"vt": vt_v, "vs": vs_v, "pt": pt_v.asPoint()})
                for hp_c in healed_pipes:
                    if hp_c["fid"] in split_parent_fids and hp_c.get("label"):
                        split_child_labels.append(hp_c["label"])

            if not pipe_layer.isEditable():
                pipe_layer.startEditing()

            f_lbl_name = self.cmb_pipe_id.currentField() or self.resolve_actual_field_name(pipe_layer, "Label")
            lbl_idx = pipe_layer.fields().indexFromName(f_lbl_name) if f_lbl_name else -1
            f_len_name = self.resolve_actual_field_name(pipe_layer, "Length (m)")
            if f_len_name not in p_fnames_al:
                f_len_name = self.resolve_actual_field_name(pipe_layer, "Length (Scaled) (m)")
            len_idx = pipe_layer.fields().indexFromName(f_len_name)
            f_zs_name = self.cmb_elev_start.currentField() or self.resolve_actual_field_name(pipe_layer, "Start Elev (m)")
            f_ze_name = self.cmb_elev_end.currentField() or self.resolve_actual_field_name(pipe_layer, "Stop Elev (m)")
            zs_idx = pipe_layer.fields().indexFromName(f_zs_name) if f_zs_name else -1
            ze_idx = pipe_layer.fields().indexFromName(f_ze_name) if f_ze_name else -1

            new_features = []
            for hp in healed_pipes:
                pts_xy = [QgsPointXY(v[0], v[1]) for v in hp["verts"]]
                g = QgsGeometry.fromPolylineXY(pts_xy)
                if xf_to_lyr:
                    try:
                        g.transform(xf_to_lyr)
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                if is_multi:
                    g.convertToMultiType()

                if not hp.get("is_split_child", False):
                    if is_split_mode or hp.get("reversed_fixed", False):
                        pipe_layer.changeGeometry(hp["fid"], g)
                        if len_idx >= 0 and hp.get("length") is not None:
                            pipe_layer.changeAttributeValue(hp["fid"], len_idx, round(float(hp["length"]), 2))
                    if hp.get("reversed_fixed", False) and zs_idx >= 0 and ze_idx >= 0:
                        orig_f = orig_feats.get(hp["fid"])
                        if orig_f is not None:
                            old_zs, old_ze = orig_f[zs_idx], orig_f[ze_idx]
                            pipe_layer.changeAttributeValue(hp["fid"], zs_idx, old_ze)
                            pipe_layer.changeAttributeValue(hp["fid"], ze_idx, old_zs)
                            f_vc_nm = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
                            vc_idx = pipe_layer.fields().indexFromName(f_vc_nm) if f_vc_nm in pipe_layer.fields().names() else -1
                            if vc_idx >= 0 and hp.get("length") is not None:
                                old_vc = self.safe_float(orig_f[vc_idx], None)
                                if old_vc is not None:
                                    pipe_layer.changeAttributeValue(hp["fid"], vc_idx, round(max(0.0, float(hp["length"]) - old_vc), 2))
                    if is_split_mode:
                        if zs_idx >= 0 and hp.get("elev_start") is not None:
                            pipe_layer.changeAttributeValue(hp["fid"], zs_idx, round(float(hp["elev_start"]), 3))
                        if ze_idx >= 0 and hp.get("elev_end") is not None:
                            pipe_layer.changeAttributeValue(hp["fid"], ze_idx, round(float(hp["elev_end"]), 3))
                    if is_split_mode and lbl_idx >= 0 and hp.get("label"):
                        pipe_layer.changeAttributeValue(hp["fid"], lbl_idx, hp["label"])
                else:
                    orig_f = orig_feats.get(hp["fid"])
                    nf = QgsFeature(pipe_layer.fields())
                    if orig_f:
                        _pf_names = pipe_layer.fields().names()
                        for _fi, _fn in enumerate(_pf_names):
                            if _fn.lower() != "fid":
                                nf.setAttribute(_fi, orig_f[_fi])
                    if lbl_idx >= 0 and hp.get("label"):
                        nf.setAttribute(lbl_idx, hp["label"])
                    if len_idx >= 0 and hp.get("length") is not None:
                        nf.setAttribute(len_idx, round(float(hp["length"]), 2))
                    if zs_idx >= 0 and hp.get("elev_start") is not None:
                        nf.setAttribute(zs_idx, round(float(hp["elev_start"]), 3))
                    if ze_idx >= 0 and hp.get("elev_end") is not None:
                        nf.setAttribute(ze_idx, round(float(hp["elev_end"]), 3))
                    nf.setGeometry(g)
                    new_features.append(nf)

            if new_features:
                pipe_layer.addFeatures(new_features)
            if not pipe_layer.commitChanges():
                pipe_layer.rollBack()
                self.log_error("Failed to commit split/healed alignment edits to the Pipe layer.")
            if saved_split_valves and split_child_labels:
                self._transfer_valve_to_matching_pipes(pipe_layer, saved_split_valves, split_child_labels)
            self.apply_flow_arrow_style(pipe_layer)

        issues = resp.get("issues", [])
        if self._should_ignore_x_crossings():
            issues = [iss for iss in issues if not self._is_x_crossing_issue(iss)]
        for iss in issues:
            geom_w = self.build_highlight_geom_from_dict(iss)
            self.add_notification_item(target_list, iss["text"], geom_w, iss.get("fid"), iss.get("color", "#c62828"))

        split_cnt = resp.get("split_count", 0)
        flip_cnt = resp.get("flipped_count", 0)
        fatal_cnt = resp.get("fatal_count", 0)
        if is_split_mode:
            summary_txt = f"Done! Split: {split_cnt} | Flipped: {flip_cnt} | Critical Issues: {fatal_cnt} | Total Logs: {len(issues)}"
            if len(issues) == 0:
                ok_it = QListWidgetItem("✅ 0 Issues Found! All junctions split & pipes oriented downstream.")
                ok_it.setForeground(QColor("#2e7d32"))
                target_list.addItem(ok_it)
            self.show_subwindow(self.PAGE_ALIGN_SPLIT_ISSUES)
        else:
            if len(issues) == 0:
                summary_txt = "✅ 0 Issues Found! All pipes are connected & oriented downstream."
                ok_it = QListWidgetItem(summary_txt)
                ok_it.setForeground(QColor("#2e7d32"))
                target_list.addItem(ok_it)
            else:
                summary_txt = f"⚠️ Found {len(issues)} items ({flip_cnt} pipes auto-reversed). Click any row to zoom & highlight:"
            self.show_subwindow(self.PAGE_ALIGN_AUDIT_ISSUES)

        self._schedule_auto_save()
        target_lbl.setText(summary_txt)
        self.log_info(summary_txt)
        if self._queued_calc_request is not None and hasattr(self, "_interactive_recalc_timer"):
            self._interactive_recalc_timer.start(250)

    # ==========================================================================
    # MAIN HYDRAULIC CALCULATION WORKFLOW
    # ==========================================================================
    def start_async_calculation(
        self,
        action_type="hydraulic_calc",
        clicked_pipe_label=None,
        clicked_pipe_dia=None,
        use_cached_network=False,
        strict_gatekeeper=False,
        modifier_action=None
    ):
        try:
            if not self._ensure_user_agreement_accepted():
                return
            if self.is_calculating:
                self._queued_calc_request = {
                    "action_type": action_type,
                    "clicked_pipe_label": clicked_pipe_label,
                    "clicked_pipe_dia": clicked_pipe_dia,
                    "use_cached_network": use_cached_network,
                    "strict_gatekeeper": strict_gatekeeper,
                    "modifier_action": modifier_action
                }
                return

            self.clear_highlight()
            self.save_current_settings()

            if not self.check_tool_permission_with_alert(action_type, force_refresh=False, skip_bg_warmup=True):
                return

            project = QgsProject.instance()
            pipe_layer = self.get_active_pipe_layer() or self.cmb_pipes.currentLayer()
            source_layer = self.cmb_sources.currentLayer()
            chak_layer = self.cmb_chaks.currentLayer()
            dem_layer = self.cmb_dem.currentLayer()
            valve_layer = self.cmb_valves.currentLayer()

            if not pipe_layer or not source_layer or not chak_layer:
                self.show_subwindow(self.PAGE_HYDRAULIC_INPUTS)
                self.log_error("Please select Pipe Alignment, Source Points, and Chak Polygons layers in '3. Inputs'.")
                return

            user_id = self.txt_user_id.text().strip()
            api_key = self.txt_api_key.text().strip()
            default_cr = self.spn_default_cr.value()
            raw_boq_text = self.txt_boq.toPlainText().strip()
            raw_excel_pipes_text = self.txt_excel_pipes.toPlainText().strip()
            raw_chaks_text = self.txt_chaks.toPlainText().strip()
            raw_valves_text = self.txt_valves.toPlainText().strip() if _is_qgis_obj_alive(getattr(self, "txt_valves", None)) else ""

            boq_list = self._get_cached_boq_catalog()
            if not raw_boq_text and not boq_list:
                self.show_subwindow(self.PAGE_EXCEL_PASTE)
                self.log_error("Pipe Diameter Catalog in '5. Excel Paste' is empty or invalid.")
                return

            force_reset_dia = self.chk_reset_dia.isChecked()
            if force_reset_dia:
                self.custom_label_dia_map.clear()
                self.map_click_dia_overrides.clear()
            else:
                # Strict Priority: 1. Map Click Overrides > 2. Live Box 1 Excel Paste > 3. Attribute Column > 4. Default
                # Clear any stale Excel-pasted diameters from in-memory cache; keep ONLY Map Click overrides here.
                self.custom_label_dia_map = dict(self.map_click_dia_overrides)
            if clicked_pipe_label and clicked_pipe_dia is not None:
                c_lbl_up = str(clicked_pipe_label).strip().upper()
                self.map_click_dia_overrides[c_lbl_up] = float(clicked_pipe_dia)
                self.custom_label_dia_map[c_lbl_up] = float(clicked_pipe_dia)

            duty_val = self.safe_float(self.txt_duty.text(), 0.52) or 0.52
            round_7_8 = self.chk_round_7_8.isChecked()
            snap_tol = self.spn_node_snap.value()
            dangle_tol = self.spn_dangle_tol.value()

            cache_signature = (
                pipe_layer.id(),
                chak_layer.id(),
                source_layer.id(),
                dem_layer.id() if (dem_layer and dem_layer.isValid()) else "",
                valve_layer.id() if (valve_layer and valve_layer.isValid()) else "",
                round(float(duty_val), 6),
                bool(round_7_8),
                round(float(snap_tol), 4),
                self.cmb_pipe_id.currentField(),
                self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else "",
                self.cmb_elev_start.currentField(),
                self.cmb_elev_end.currentField(),
                self.cmb_source_hgl.currentField(),
                self.cmb_chak_id.currentField(),
                self.cmb_chak_area.currentField(),
                self.cmb_valve_type.currentField() if hasattr(self, "cmb_valve_type") else "",
                self.cmb_valve_setting.currentField(),
                raw_excel_pipes_text,
                raw_chaks_text,
                raw_valves_text,
                bool(force_reset_dia),
            )

            can_use_cache = (
                use_cached_network and
                self._cached_calc_state is not None and
                self._cached_calc_state.get("cache_signature") == cache_signature
            )

            if can_use_cache:
                cs = self._cached_calc_state
                work_crs = cs["work_crs"]
                xform_work_to_pipe = cs["xform_work_to_pipe"]
                if clicked_pipe_label and clicked_pipe_dia is not None:
                    c_up = str(clicked_pipe_label).strip().upper()
                    for hp in cs["healed_pipes_payload"]:
                        if str(hp.get("label", "")).strip().upper() == c_up or str(hp.get("orig_label", "")).strip().upper() == c_up:
                            hp["existing_dia"] = float(clicked_pipe_dia)
                if cs.get("needs_chak_rejoin") and chak_layer and chak_layer.isValid():
                    try:
                        xform_chak = QgsCoordinateTransform(chak_layer.crs(), work_crs, project) if (chak_layer.crs().isValid() and chak_layer.crs() != work_crs) else None
                        re_join = self.perform_local_spatial_join_and_stamp(
                            pipe_layer=pipe_layer,
                            pipes_payload=cs["healed_pipes_payload"],
                            sources_payload=cs["sources_payload"],
                            chak_layer=chak_layer,
                            xform_chak=xform_chak,
                            snap_tol=snap_tol,
                            duty_lps_ha=duty_val,
                            round_7_8=round_7_8
                        )
                        cs["join_res"] = {
                            "total_area_ha": re_join["total_area_ha"],
                            "pipe_count": re_join["pipe_count"],
                            "total_length_m": re_join["total_length_m"],
                            "local_problem_chaks": re_join["local_problem_chaks"],
                            "compat_chaks": list(re_join["compat_chaks"]),
                            "chak_geom_cache": {k: QgsGeometry(g) for k, g in re_join["chak_geom_cache"].items()}
                        }
                        cs["needs_chak_rejoin"] = False
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                healed_pipes_payload = [dict(hp) for hp in cs["healed_pipes_payload"]]
                sources_payload = cs["sources_payload"]
                valves_payload = cs["valves_payload"]
                join_res = cs["join_res"]
                pre_align = cs["pre_align"]
            else:
                if not self._run_preflight_input_guardrails(pipe_layer, source_layer, chak_layer, "Hydraulic Calculation"):
                    return
                work_crs = None
                for cand in (pipe_layer.crs(), project.crs(), chak_layer.crs(), source_layer.crs()):
                    if cand is not None and cand.isValid() and cand.mapUnits() == _DIST_METERS:
                        work_crs = cand
                        break
                if work_crs is None:
                    work_crs = QgsCoordinateReferenceSystem("EPSG:32643")
                self.work_crs = work_crs

                xform_pipe_to_work = QgsCoordinateTransform(pipe_layer.crs(), work_crs, project) if (pipe_layer.crs().isValid() and pipe_layer.crs() != work_crs) else None
                xform_work_to_pipe = QgsCoordinateTransform(work_crs, pipe_layer.crs(), project) if (pipe_layer.crs().isValid() and pipe_layer.crs() != work_crs) else None
                xform_src = QgsCoordinateTransform(source_layer.crs(), work_crs, project) if (source_layer.crs().isValid() and source_layer.crs() != work_crs) else None
                xform_chak = QgsCoordinateTransform(chak_layer.crs(), work_crs, project) if (chak_layer.crs().isValid() and chak_layer.crs() != work_crs) else None
                xform_to_dem = QgsCoordinateTransform(work_crs, dem_layer.crs(), project) if (dem_layer and dem_layer.isValid() and dem_layer.crs().isValid() and dem_layer.crs() != work_crs) else None
                xform_valve = QgsCoordinateTransform(valve_layer.crs(), work_crs, project) if (valve_layer and valve_layer.isValid() and valve_layer.crs().isValid() and valve_layer.crs() != work_crs) else None

                pipe_f_names = pipe_layer.fields().names()
                f_label = self.cmb_pipe_id.currentField()
                _sel_dia_field = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
                f_dia = _sel_dia_field if (_sel_dia_field and _sel_dia_field in pipe_f_names) else ""
                f_zs_resolved = self.resolve_actual_field_name(pipe_layer, "Start Elev (m)")
                f_ze_resolved = self.resolve_actual_field_name(pipe_layer, "Stop Elev (m)")
                f_zs = self.cmb_elev_start.currentField() or (f_zs_resolved if f_zs_resolved in pipe_f_names else "")
                f_ze = self.cmb_elev_end.currentField() or (f_ze_resolved if f_ze_resolved in pipe_f_names else "")
                f_lbl_fallback = self.resolve_actual_field_name(pipe_layer, "Label")

                pipes_payload = []
                _base_inp_lyr = self.cmb_pipes.currentLayer()
                _is_calc_output_lyr = (
                    _base_inp_lyr is not None and _base_inp_lyr.isValid()
                    and _base_inp_lyr.id() != pipe_layer.id()
                )
                _base_attr_dia_map = {}
                if _is_calc_output_lyr:
                    _u_dia_col = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
                    _b_fnames = _base_inp_lyr.fields().names()
                    if _u_dia_col and _u_dia_col in _b_fnames:
                        _b_lbl_col = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
                        _b_lbl_fb = self.resolve_actual_field_name(_base_inp_lyr, "Label")
                        _b_sub_idx = [_base_inp_lyr.fields().indexOf(c) for c in (_u_dia_col, _b_lbl_col, _b_lbl_fb) if c and c in _b_fnames]
                        _b_req = QgsFeatureRequest().setFlags(_enum(QgsFeatureRequest, "Flag", "NoGeometry")).setSubsetOfAttributes(_b_sub_idx)
                        for _bf in _base_inp_lyr.getFeatures(_b_req):
                            _bl = ""
                            if _b_lbl_col and _b_lbl_col in _b_fnames:
                                _bl = self.safe_str(_bf[_b_lbl_col], "")
                            if not _bl and _b_lbl_fb in _b_fnames:
                                _bl = self.safe_str(_bf[_b_lbl_fb], "")
                            if not _bl:
                                _bl = f"P_{_bf.id()}"
                            _bd = self.safe_float(_bf[_u_dia_col], None)
                            if _bd is not None and _bd > 10.0:
                                _base_attr_dia_map[_bl.strip().upper()] = float(_bd)
                for feat in pipe_layer.getFeatures():
                    geom = QgsGeometry(feat.geometry())
                    if not geom or geom.isEmpty():
                        continue
                    try:
                        merged_g = geom.mergeLines()
                        if merged_g and not merged_g.isEmpty():
                            geom = merged_g
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    if xform_pipe_to_work:
                        try:
                            geom.transform(xform_pipe_to_work)
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    verts = [QgsPointXY(v.x(), v.y()) for v in geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                    if len(verts) < 2 or geom.length() <= 0:
                        continue

                    lbl = ""
                    if f_lbl_fallback in pipe_f_names:
                        lbl = self.safe_str(feat[f_lbl_fallback], "")
                    if not lbl and f_label and f_label in pipe_f_names:
                        lbl = self.safe_str(feat[f_label], "")
                    if not lbl:
                        lbl = f"P_{feat.id()}"

                    zs_dem = self.sample_dem_elevation(dem_layer, xform_to_dem, verts[0]) if (dem_layer and dem_layer.isValid()) else None
                    ze_dem = self.sample_dem_elevation(dem_layer, xform_to_dem, verts[-1]) if (dem_layer and dem_layer.isValid()) else None
                    zs_attr = self.safe_float(feat[f_zs]) if (f_zs and f_zs in pipe_f_names) else None
                    ze_attr = self.safe_float(feat[f_ze]) if (f_ze and f_ze in pipe_f_names) else None
                    zs = zs_dem if zs_dem is not None else (zs_attr if zs_attr is not None else 250.0)
                    ze = ze_dem if ze_dem is not None else (ze_attr if ze_attr is not None else 250.0)

                    lbl_up = lbl.strip().upper()
                    shifter_ov = self._shifter_geom_overrides.get(lbl_up)
                    if shifter_ov and len(shifter_ov.get("verts", [])) >= 2:
                        verts_out = [[round(float(v[0]), 3), round(float(v[1]), 3)] for v in shifter_ov["verts"]]
                        len_out = round(float(shifter_ov.get("length", _poly_len_2d(verts_out))), 3)
                        if shifter_ov.get("elev_start") is not None:
                            zs = float(shifter_ov["elev_start"])
                        if shifter_ov.get("elev_end") is not None:
                            ze = float(shifter_ov["elev_end"])
                    else:
                        verts_out = [[round(v.x(), 3), round(v.y(), 3)] for v in verts]
                        len_out = round(geom.length(), 3)

                    if _is_calc_output_lyr:
                        # Priority 3: read attribute diameter strictly from original input layer (never stale calculated output)
                        existing_d = _base_attr_dia_map.get(lbl_up, None)
                        if existing_d is None and "_" in lbl_up:
                            existing_d = _base_attr_dia_map.get(lbl_up.rsplit("_", 1)[0], None)
                    else:
                        existing_d = self.safe_float(feat[f_dia]) if (f_dia and f_dia in pipe_f_names) else None
                    if not force_reset_dia and lbl_up in self.map_click_dia_overrides:
                        existing_d = float(self.map_click_dia_overrides[lbl_up])

                    pipes_payload.append({
                        "fid": int(feat.id()),
                        "label": lbl,
                        "verts": verts_out,
                        "length": len_out,
                        "elev_start": round(float(zs), 3),
                        "elev_end": round(float(ze), 3),
                        "existing_dia": existing_d,
                        "local_demand_lps": 0.0,
                        "chak_name": None,
                        "chak_area_ha": 0.0
                    })

                if not pipes_payload:
                    self.log_error("No valid pipe line geometries found in the selected Pipe Alignment layer.")
                    return

                src_f_names = source_layer.fields().names()
                f_shgl = self.cmb_source_hgl.currentField()
                sources_payload = []
                for s_feat in source_layer.getFeatures():
                    s_geom = QgsGeometry(s_feat.geometry())
                    if not s_geom or s_geom.isEmpty():
                        continue
                    if xform_src:
                        try:
                            s_geom.transform(xform_src)
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    pts = [QgsPointXY(v.x(), v.y()) for v in s_geom.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
                    if pts:
                        hgl_v = self.safe_float(s_feat[f_shgl], 258.0) if (f_shgl and f_shgl in src_f_names) else 258.0
                        sources_payload.append({
                            "fid": int(s_feat.id()),
                            "x": round(pts[0].x(), 3),
                            "y": round(pts[0].y(), 3),
                            "hgl": float(hgl_v)
                        })

                if not sources_payload:
                    self.log_error("No valid source point geometries found in the selected Source Points layer.")
                    return

                valves_payload = self._collect_pipe_layer_valves(pipe_layer, xform_pipe_to_work)
                if valve_layer and valve_layer.isValid():
                    vf_names = valve_layer.fields().names()
                    f_vtype = self.cmb_valve_type.currentField() if hasattr(self, "cmb_valve_type") else ""
                    f_vset = self.cmb_valve_setting.currentField()
                    for v_feat in valve_layer.getFeatures():
                        vg = QgsGeometry(v_feat.geometry())
                        if not vg or vg.isEmpty():
                            continue
                        if xform_valve:
                            try:
                                vg.transform(xform_valve)
                            except Exception as _ex:
                                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                        vpts = [QgsPointXY(v.x(), v.y()) for v in vg.vertices()]
                        if vpts:
                            raw_vt = self.safe_str(v_feat[f_vtype], "PRV").upper() if (f_vtype and f_vtype in vf_names) else "PRV"
                            vt_clean = raw_vt if raw_vt in ("PRV", "HGL_CAP", "TCV", "CLOSED", "ISOLATION", "OPEN") else "PRV"
                            v_set = self.safe_float(v_feat[f_vset], 20.0) if (f_vset and f_vset in vf_names) else 20.0
                            valves_payload.append({
                                "valve_id": f"{vt_clean}_{v_feat.id()}",
                                "valve_type": vt_clean,
                                "setting": float(v_set),
                                "pipe_label": None,
                                "node_id": None,
                                "x": round(vpts[0].x(), 3),
                                "y": round(vpts[0].y(), 3)
                            })

                pre_align = {"issues": [], "fatal_count": 0}
                healed_pipes_payload = pipes_payload
                join_res = self.perform_local_spatial_join_and_stamp(
                    pipe_layer=pipe_layer,
                    pipes_payload=healed_pipes_payload,
                    sources_payload=sources_payload,
                    chak_layer=chak_layer,
                    xform_chak=xform_chak,
                    snap_tol=snap_tol,
                    duty_lps_ha=duty_val,
                    round_7_8=round_7_8
                )
                self._cached_calc_state = {
                    "cache_signature": cache_signature,
                    "pipe_layer_id": pipe_layer.id(),
                    "chak_layer_id": chak_layer.id(),
                    "source_layer_id": source_layer.id(),
                    "work_crs": work_crs,
                    "xform_work_to_pipe": xform_work_to_pipe,
                    "healed_pipes_payload": [dict(hp) for hp in healed_pipes_payload],
                    "sources_payload": list(sources_payload),
                    "valves_payload": list(valves_payload),
                    "join_res": {
                        "total_area_ha": join_res["total_area_ha"],
                        "pipe_count": join_res["pipe_count"],
                        "total_length_m": join_res["total_length_m"],
                        "local_problem_chaks": join_res["local_problem_chaks"],
                        "compat_chaks": list(join_res["compat_chaks"]),
                        "chak_geom_cache": {k: QgsGeometry(g) for k, g in join_res["chak_geom_cache"].items()}
                    },
                    "pre_align": pre_align
                }

            if not force_reset_dia and self.map_click_dia_overrides:
                for hp in healed_pipes_payload:
                    lbl_u = str(hp.get("label", "")).strip().upper()
                    orig_u = str(hp.get("orig_label", "")).strip().upper()
                    if lbl_u in self.map_click_dia_overrides:
                        hp["existing_dia"] = float(self.map_click_dia_overrides[lbl_u])
                    elif orig_u in self.map_click_dia_overrides:
                        hp["existing_dia"] = float(self.map_click_dia_overrides[orig_u])

            base_pipe_lyr = self.cmb_pipes.currentLayer()
            modify_in_place_flag = self.rad_modify.isChecked()

            payload_dict = {
                "action_type": action_type,
                "modifier_action": modifier_action,
                "clicked_pipe_label": clicked_pipe_label,
                "clicked_pipe_dia": clicked_pipe_dia,
                "default_dia": self.spn_default_dia.value(),
                "force_reset_dia": force_reset_dia,
                "duty_lps_ha": duty_val,
                "round_7_8": round_7_8,
                "minor_loss_pct": self.spn_minor_loss.value(),
                "default_cr": default_cr,
                "snap_tol": snap_tol,
                "dangle_tol": dangle_tol,
                "auto_split_junctions": False,
                "strict_alignment_gatekeeper": bool(strict_gatekeeper),
                "min_pressure_m": self.spn_min_junc_press.value(),
                "max_pressure_m": self.spn_max_junc_press.value(),
                "min_junc_pressure_m": self.spn_min_junc_press.value(),
                "max_junc_pressure_m": self.spn_max_junc_press.value(),
                "min_outlet_pressure_m": self.spn_min_outlet_press.value(),
                "max_outlet_pressure_m": self.spn_max_outlet_press.value(),
                "min_velocity_ms": self.spn_min_vel.value(),
                "max_velocity_ms": self.spn_max_vel.value(),
                "total_area_ha": join_res["total_area_ha"],
                "pipe_count": join_res["pipe_count"],
                "total_length_m": join_res["total_length_m"],
                "raw_boq_text": raw_boq_text,
                "raw_excel_pipes_text": "" if force_reset_dia else raw_excel_pipes_text,
                "raw_chaks_text": raw_chaks_text,
                "raw_valves_text": raw_valves_text,
                "boq_list": boq_list,
                "pasted_areas": {},
                "custom_label_dia_map": {} if force_reset_dia else dict(self.map_click_dia_overrides),
                "valves": valves_payload,
                "pipes": healed_pipes_payload,
                "sources": sources_payload,
                "chaks": join_res["compat_chaks"]
            }

            self._pending_context = {
                "task_kind": "calculation",
                "pipe_layer_id": pipe_layer.id(),
                "pipe_layer_name": (base_pipe_lyr.name() if (base_pipe_lyr and base_pipe_lyr.isValid()) else pipe_layer.name()).replace("_Calculated", ""),
                "work_crs": work_crs,
                "xform_work_to_pipe": xform_work_to_pipe,
                "boq_list": boq_list,
                "chak_geom_cache": {k: QgsGeometry(g) for k, g in join_res["chak_geom_cache"].items()},
                "local_problem_chaks": join_res["local_problem_chaks"],
                "pre_align_issues": pre_align["issues"],
                "pre_align_fatal_count": pre_align["fatal_count"],
                "healed_pipes_payload": healed_pipes_payload,
                "has_valves": bool(valves_payload or raw_valves_text),
                "modify_in_place": modify_in_place_flag,
                "stay_on_modifier_tab": (self.stack.currentIndex() == self.PAGE_ALIGNMENT_MODIFIER)
            }

            self.is_calculating = True
            self.set_action_buttons_enabled(False)
            self.log_info("Calculating network hydraulics on Cloud Server...")

            self.active_task = HydraulicCloudTask(
                "PDN Cloud Hydraulic Calculation",
                "/api/v1/calculate-network",
                user_id,
                api_key,
                payload_dict,
                self.on_cloud_calculation_success,
                self.on_cloud_calculation_error,
                device_id=self.device_id,
                action_type=action_type
            )
            self._register_background_task(self.active_task)

        except Exception as ex:
            self.is_calculating = False
            self.set_action_buttons_enabled(True)
            self.log_error(f"Pre-flight error: {str(ex)}")

    # ==========================================================================
    # Regarding Copyright and Strict Warning - The cloud computation API, backend
    # algorithms, and user credentials are proprietary services. Sharing API
    # credentials, automated abuse, or unauthorized access to the cloud backend is
    # prohibited and may result in account suspension and legal action.
    # (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
    # ==========================================================================
    def on_cloud_calculation_error(self, err_msg):
        self.is_calculating = False
        self.set_action_buttons_enabled(True)
        self._pending_context = None
        if "session ended" in str(err_msg or "").lower():
            _clear_session_token(self.txt_user_id.text().strip() if hasattr(self, "txt_user_id") else "")
            _SHEET_PERM_CACHE.clear()
        self.log_error(err_msg)
        if self._queued_calc_request is not None and hasattr(self, "_interactive_recalc_timer"):
            self._interactive_recalc_timer.start(300)

    # ==========================================================================
    # APPLY HYDRAULIC RESULTS TO SINGLE UNIFIED PIPELINE VECTOR LAYER
    # ==========================================================================
    def on_cloud_calculation_success(self, resp):
        if (getattr(self, "node_shifter_tool", None) is not None and getattr(self.node_shifter_tool, "_grab_state", None) is not None) or (
            getattr(self, "map_click_tool", None) is not None and getattr(self.map_click_tool, "_busy_popup", False)
        ):
            QTimer.singleShot(150, lambda r=resp: self.on_cloud_calculation_success(r))
            return

        self.is_calculating = False
        self.set_action_buttons_enabled(True)
        ctx = self._pending_context
        self._pending_context = None
        if not ctx:
            return

        self.update_quota_badge_from_response(resp)
        if resp.get("boq_list"):
            self._last_server_boq_list = list(resp["boq_list"])
        # Keep self.custom_label_dia_map strictly synced to manual Map Click overrides
        # (never cache Box 1 Excel-pasted diameters across runs so clearing/editing Box 1 takes effect immediately)
        self.custom_label_dia_map = dict(self.map_click_dia_overrides)

        self.lst_notifications.clear()
        if hasattr(self, "lst_modifier_notifications"):
            self.lst_modifier_notifications.clear()

        stay_on_modifier = bool(ctx.get("stay_on_modifier_tab")) and (self.stack.currentIndex() == self.PAGE_ALIGNMENT_MODIFIER)
        if not stay_on_modifier:
            self.show_subwindow(self.PAGE_HYDRAULIC_ISSUES)

        project = QgsProject.instance()
        pipe_layer = project.mapLayer(ctx["pipe_layer_id"]) or self.get_active_pipe_layer()

        if resp.get("status") == "alignment_error":
            # Requirement (Tab 9): If modified network fails validation, DO NOT calculate;
            # remove all labels and clear all calculation attributes on the calculated layer!
            if pipe_layer and pipe_layer.isValid():
                self._clear_calculated_attributes_and_labels_on_invalid_network(pipe_layer)
            if self.last_calculated_pipe_layer and _is_qgis_obj_alive(self.last_calculated_pipe_layer) and (not pipe_layer or self.last_calculated_pipe_layer.id() != pipe_layer.id()):
                self._clear_calculated_attributes_and_labels_on_invalid_network(self.last_calculated_pipe_layer)

            align_issues = resp.get("alignment_issues") or ctx.get("pre_align_issues", [])
            for iss in align_issues:
                geom_w = self.build_highlight_geom_from_dict(iss)
                self.add_notification_item(self.lst_notifications, iss["text"], geom_w, iss.get("fid"), iss.get("color", "#c62828"))
                if hasattr(self, "lst_modifier_notifications"):
                    self.add_notification_item(self.lst_modifier_notifications, iss["text"], geom_w, iss.get("fid"), iss.get("color", "#c62828"))
            fatal_cnt = resp.get("fatal_count") or ctx.get("pre_align_fatal_count", len(align_issues))
            halt_msg = f"⛔ Network Validation Failed ({fatal_cnt} issue(s)) — Calculation halted, labels & calculated attributes cleared. Click any issue below or press Ctrl+Z to Undo."
            self.lbl_hyd_summary.setText(halt_msg)
            self.lbl_hyd_summary.setStyleSheet("font-weight: bold; color: #b71c1c;")
            if hasattr(self, "lbl_modifier_summary"):
                self.lbl_modifier_summary.setText(halt_msg)
                self.lbl_modifier_summary.setStyleSheet("font-weight: bold; color: #b71c1c; font-size: 10px;")
            self.log_error(resp.get("message", halt_msg), show_popup=True)
            return

        modify_in_place = ctx["modify_in_place"]
        if modify_in_place and (pipe_layer is None or not pipe_layer.isValid()):
            self.log_error("The target Pipe Alignment layer was removed while the calculation was running.")
            return

        work_crs = ctx["work_crs"]
        xform_work_to_pipe = ctx["xform_work_to_pipe"]
        boq_list = self._last_server_boq_list or ctx["boq_list"]
        chak_geom_cache = ctx["chak_geom_cache"]

        pipes_out = resp.get("pipes", [])
        outlets_out = resp.get("outlets", [])
        junctions_out = resp.get("junctions", [])
        problem_chaks = resp.get("problem_chaks", []) if resp.get("problem_chaks") is not None else (ctx.get("local_problem_chaks") or [])

        outlet_feed_pipes = {o.get("feed_pipe") for o in outlets_out if o.get("feed_pipe")}
        node_type_map = {j.get("node_id"): str(j.get("node_type", "Junction")) for j in junctions_out if j.get("node_id")}

        # Persist calculated diameters into _cached_calc_state; if any pipe was flipped or split, invalidate cache so next run reads healed layer
        if self._cached_calc_state is not None:
            if any(bool(p.get("reversed_fixed", False)) or bool(p.get("is_split_child", False)) for p in pipes_out):
                self._cached_calc_state = None
            else:
                dia_by_lbl = {str(p.get("label", "")).strip().upper(): float(p.get("dia", 200.0)) for p in pipes_out if p.get("dia")}
                for hp in self._cached_calc_state.get("healed_pipes_payload", []):
                    lu = str(hp.get("label", "")).strip().upper()
                    if lu in dia_by_lbl:
                        hp["existing_dia"] = dia_by_lbl[lu]

        merged_align_notices = []
        seen_notice_texts = set()
        for iss in (ctx.get("pre_align_issues", []) + (resp.get("alignment_issues") or [])):
            t_str = iss.get("text", "")
            if t_str and t_str not in seen_notice_texts:
                seen_notice_texts.add(t_str)
                merged_align_notices.append(iss)
        align_notices = merged_align_notices
        self.last_export_rows = [
            {
                "start": p["start_node"],
                "end": p["stop_node"],
                "pipe": p["label"],
                "len": round(float(p["length"]), 2),
                "flow": round(float(p["flow_lps"]), 2),
                "dia": round(float(p["dia"]), 2)
            }
            for p in pipes_out
        ]

        min_v_lim = self.spn_min_vel.value()
        max_v_lim = self.spn_max_vel.value()
        min_jp_lim = self.spn_min_junc_press.value()
        max_jp_lim = self.spn_max_junc_press.value()
        min_op_lim = self.spn_min_outlet_press.value()
        max_op_lim = self.spn_max_outlet_press.value()

        for p in pipes_out:
            is_outlet_pipe = (
                p.get("stop_node_type") == "Outlet" or
                p["label"] in outlet_feed_pipes or
                node_type_map.get(p["stop_node"]) == "Outlet" or
                bool(p.get("chak_name")) or
                float(p.get("chak_area_ha") or 0.0) > 0.0
            )
            p["stop_node_type"] = "Outlet" if is_outlet_pipe else "Junction"

            p_end = float(p.get("pressure_end", 0.0))
            flw = float(p.get("flow_lps", 0.0))
            v_val = float(p.get("vel", 0.0))
            low_lim = min_op_lim if is_outlet_pipe else min_jp_lim
            high_lim = max_op_lim if is_outlet_pipe else max_jp_lim
            if flw <= 1e-6:
                p["node_status"] = "ZERO_FLOW"
                p["vel_status"] = "OK"
            else:
                if p_end < low_lim:
                    p["node_status"] = "LOW_PRESSURE"
                elif p_end > high_lim:
                    p["node_status"] = "HIGH_PRESSURE"
                else:
                    p["node_status"] = "OK"

                if v_val < min_v_lim:
                    p["vel_status"] = "LOW_VELOCITY"
                elif v_val > max_v_lim:
                    p["vel_status"] = "HIGH_VELOCITY"
                else:
                    p["vel_status"] = "OK"

        violations = []
        active_vels = []
        junc_press = []
        outlet_press = []
        all_press = []
        for p in pipes_out:
            v_val = float(p.get("vel", 0.0))
            if float(p.get("flow_lps", 0.0)) > 1e-6:
                active_vels.append((v_val, p["label"], p["fid"]))
                if v_val < min_v_lim:
                    violations.append({
                        "category": "LOW_VELOCITY", "fid": p["fid"], "label": p["label"],
                        "geom_type": "LineString", "coords": p["verts_2d"], "color": "#c62828",
                        "text": f"⚠️ [LOW VELOCITY] Pipe {p['label']} (FID {p['fid']}): V = {v_val:.2f} m/s < Min {min_v_lim:.2f} m/s"
                    })
                elif v_val > max_v_lim:
                    violations.append({
                        "category": "HIGH_VELOCITY", "fid": p["fid"], "label": p["label"],
                        "geom_type": "LineString", "coords": p["verts_2d"], "color": "#c62828",
                        "text": f"❌ [HIGH VELOCITY] Pipe {p['label']} (FID {p['fid']}): V = {v_val:.2f} m/s > Max {max_v_lim:.2f} m/s"
                    })

        active_flow_nodes = {
            str(p.get("stop_node", "")).strip()
            for p in pipes_out
            if float(p.get("flow_lps", 0.0)) > 1e-6
        } | {
            str(p.get("start_node", "")).strip()
            for p in pipes_out
            if float(p.get("flow_lps", 0.0)) > 1e-6
        }
        for j in junctions_out:
            ntype = j.get("node_type", "")
            nid_chk = str(j.get("node_id", "")).strip()
            is_j_active = bool(j["active_flow"]) if ("active_flow" in j) else (nid_chk in active_flow_nodes or not active_flow_nodes)
            if is_j_active and ntype in ("Junction", "Outlet"):
                p_val = float(j.get("pressure_m", 0.0))
                nid_s = j.get("node_id", "J")
                all_press.append((p_val, nid_s))
                if ntype == "Junction":
                    junc_press.append((p_val, nid_s))
                    low_lim, high_lim = min_jp_lim, max_jp_lim
                else:
                    outlet_press.append((p_val, nid_s))
                    low_lim, high_lim = min_op_lim, max_op_lim
                if p_val < low_lim:
                    violations.append({
                        "category": "LOW_PRESSURE", "fid": None, "label": nid_s,
                        "geom_type": "Point", "coords": [j["x"], j["y"]], "color": "#c62828",
                        "text": f"❌ [LOW {ntype.upper()} PRESSURE] {ntype} {nid_s}: P = {p_val:.2f} m < Min {low_lim:.2f} m"
                    })
                elif p_val > high_lim:
                    violations.append({
                        "category": "HIGH_PRESSURE", "fid": None, "label": nid_s,
                        "geom_type": "Point", "coords": [j["x"], j["y"]], "color": "#c62828",
                        "text": f"⚠️ [HIGH {ntype.upper()} PRESSURE] {ntype} {nid_s}: P = {p_val:.2f} m > Max {high_lim:.2f} m"
                    })

        min_vr = min(active_vels, key=lambda x: x[0]) if active_vels else (0.0, "N/A", None)
        max_vr = max(active_vels, key=lambda x: x[0]) if active_vels else (0.0, "N/A", None)
        min_pr = min(all_press, key=lambda x: x[0]) if all_press else (0.0, "N/A")
        max_pr = max(all_press, key=lambda x: x[0]) if all_press else (0.0, "N/A")
        min_jpr = min(junc_press, key=lambda x: x[0]) if junc_press else (0.0, "N/A")
        max_jpr = max(junc_press, key=lambda x: x[0]) if junc_press else (0.0, "N/A")
        min_opr = min(outlet_press, key=lambda x: x[0]) if outlet_press else (0.0, "N/A")
        max_opr = max(outlet_press, key=lambda x: x[0]) if outlet_press else (0.0, "N/A")
        stats = {
            "min_vel_ms": round(min_vr[0], 2), "min_vel_pipe": min_vr[1],
            "max_vel_ms": round(max_vr[0], 2), "max_vel_pipe": max_vr[1],
            "min_press_m": round(min_pr[0], 2), "min_press_node": min_pr[1],
            "max_press_m": round(max_pr[0], 2), "max_press_node": max_pr[1],
            "min_junc_press_m": round(min_jpr[0], 2), "min_junc_press_node": min_jpr[1],
            "max_junc_press_m": round(max_jpr[0], 2), "max_junc_press_node": max_jpr[1],
            "min_outlet_press_m": round(min_opr[0], 2), "min_outlet_press_node": min_opr[1],
            "max_outlet_press_m": round(max_opr[0], 2), "max_outlet_press_node": max_opr[1],
            "violation_count": len(violations)
        }

        run_num = resp.get("run_number", 1)

        root_tree = project.layerTreeRoot()
        base_name = ctx["pipe_layer_name"]
        group_name = f"{base_name}_Hydraulic_Model"
        existing_grp = root_tree.findGroup(group_name)
        target_group = existing_grp if existing_grp is not None else root_tree.insertGroup(0, group_name)

        # Unified Single Pipeline Vector Layer Fields (Renamed per Tab 9 specification!)
        req_fields = [
            _make_qgs_field("Start Node", "string"),
            _make_qgs_field("Stop Node", "string"),
            _make_qgs_field("Label", "string"),
            _make_qgs_field("Length (m)", "double"),
            _make_qgs_field("Flow (L/s)", "double"),
            _make_qgs_field("Dia. (mm)", "double"),
            _make_qgs_field("Pipe Spec.", "string"),
            _make_qgs_field("Headloss (m)", "double"),
            _make_qgs_field("HGL (Start) (m)", "double"),
            _make_qgs_field("HGL (Stop) (m)", "double"),
            _make_qgs_field("Press. (Start) (m)", "double"),
            _make_qgs_field("Press. (Stop) (m)", "double"),
            _make_qgs_field("Velocity (m/s)", "double"),
            _make_qgs_field("HL_Grd.(m/km)", "double"),
            _make_qgs_field("Cr", "double"),
            _make_qgs_field("Valve_Info", "string"),
            _make_qgs_field("Chak Name", "string"),
            _make_qgs_field("Chak Area (Ha)", "double"),
            _make_qgs_field("Demand (L/s)", "double"),
            _make_qgs_field("Start Elev (m)", "double"),
            _make_qgs_field("Stop Elev (m)", "double"),
            _make_qgs_field("Node_Type", "string"),
            _make_qgs_field("Node_Stat", "string"),
            _make_qgs_field("Vel_Stat", "string")
        ]

        legacy_to_new_rename_map = {
            "Length (Scaled) (m)": "Length (m)",
            "Diameter (mm)": "Dia. (mm)",
            "Pipe Specification": "Pipe Spec.",
            "Hydraulic Grade (Start) (m)": "HGL (Start) (m)",
            "Hydraulic Grade (Stop) (m)": "HGL (Stop) (m)",
            "Pressure (Start) (m H2O)": "Press. (Start) (m)",
            "Pressure (Start) (m)": "Press. (Start) (m)",
            "Pressure (Stop) (m H2O)": "Press. (Stop) (m)",
            "Pressure (Stop) (m)": "Press. (Stop) (m)",
            "Headloss Gradient (m/km)": "HL_Grd.(m/km)",
            "Modified Hazen-Williams Cr": "Cr",
            "Outlet Demand (L/s)": "Demand (L/s)",
        }

        def _upgrade_legacy_field_names_in_place(t_lyr):
            if not t_lyr or not t_lyr.isValid():
                return
            try:
                cur_names = set(t_lyr.fields().names())
                needs_rename = any((old_n in cur_names and new_n not in cur_names) for old_n, new_n in legacy_to_new_rename_map.items())
                if needs_rename:
                    was_ed = t_lyr.isEditable()
                    if not was_ed:
                        t_lyr.startEditing()
                    for old_n, new_n in legacy_to_new_rename_map.items():
                        f_curr = t_lyr.fields().names()
                        if old_n in f_curr and new_n not in f_curr:
                            idx_o = t_lyr.fields().indexFromName(old_n)
                            if idx_o >= 0:
                                t_lyr.renameAttribute(idx_o, new_n)
                    if not was_ed:
                        if not t_lyr.commitChanges():
                            t_lyr.rollBack()
                    t_lyr.updateFields()
            except Exception as _ex:
                QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

        self._is_updating_layers = True
        _get_iface().mapCanvas().freeze(True)
        try:
            if modify_in_place:
                _upgrade_legacy_field_names_in_place(pipe_layer)

                def _is_field_type_compatible(fld_obj, expected_qvariant_type):
                    if fld_obj is None or expected_qvariant_type is None:
                        return True
                    t_actual = fld_obj.type()
                    t_name = (fld_obj.typeName() or "").lower()
                    want_str = (expected_qvariant_type == _QVAR_STR)
                    actual_is_str = (t_actual == _QVAR_STR) or any(k in t_name for k in ("string", "text", "char", "varchar"))
                    return want_str == actual_is_str

                def _coerce_val_for_field(fld_obj, raw_val):
                    if raw_val is None or fld_obj is None:
                        return raw_val
                    t_actual = fld_obj.type()
                    t_name = (fld_obj.typeName() or "").lower()
                    if t_actual == _QVAR_STR or any(k in t_name for k in ("string", "text", "char", "varchar")):
                        return str(raw_val)
                    if t_actual == _QVAR_DBL or any(k in t_name for k in ("double", "real", "float", "numeric", "dec")):
                        try:
                            return float(raw_val)
                        except (ValueError, TypeError):
                            return 0.0
                    if t_actual in (_QVAR_INT, _QVAR_LONG) or "int" in t_name:
                        try:
                            return int(round(float(raw_val)))
                        except (ValueError, TypeError):
                            return 0
                    return raw_val

                def find_field_idx(lyr, full_name, used_indices, expected_type=None):
                    resolved = self.resolve_actual_field_name(lyr, full_name)
                    idx = lyr.fields().indexFromName(resolved)
                    if idx != -1 and idx not in used_indices and _is_field_type_compatible(lyr.fields().at(idx), expected_type):
                        return idx
                    idx_raw = lyr.fields().indexFromName(full_name)
                    if idx_raw != -1 and idx_raw not in used_indices and _is_field_type_compatible(lyr.fields().at(idx_raw), expected_type):
                        return idx_raw
                    for plen in (10, 9, 8, 7):
                        pref = full_name[:plen].lower()
                        for i, fld in enumerate(lyr.fields()):
                            if full_name in ("Stop Node Type", "Node_Type") and fld.name().lower().strip() == "stop node":
                                continue
                            if i not in used_indices and fld.name().lower().startswith(pref):
                                if _is_field_type_compatible(fld, expected_type):
                                    return i
                    return -1

                try:
                    is_shp = ("shapefile" in pipe_layer.storageType().lower()) or pipe_layer.source().lower().endswith(".shp")
                    shp_safe_alias = {
                        "HGL (Start) (m)": "HGL_Start",
                        "HGL (Stop) (m)": "HGL_Stop_m",
                        "Press. (Start) (m)": "Press_Strt",
                        "Press. (Stop) (m)": "Press_Stop",
                        "HL_Grd.(m/km)": "HL_Grad_km",
                    }

                    used_chk = set()
                    missing_f_objs = []
                    existing_10char_prefixes = {fld.name()[:10].lower() for fld in pipe_layer.fields()}
                    for f_obj in req_fields:
                        found_i = find_field_idx(pipe_layer, f_obj.name(), used_chk, f_obj.type())
                        if found_i != -1:
                            used_chk.add(found_i)
                        else:
                            add_name = f_obj.name()
                            if is_shp and (add_name[:10].lower() in existing_10char_prefixes) and (add_name in shp_safe_alias):
                                add_name = shp_safe_alias[add_name]
                            existing_10char_prefixes.add(add_name[:10].lower())
                            f_kind = "string" if (f_obj.type() == _QVAR_STR or "str" in (f_obj.typeName() or "").lower()) else "double"
                            missing_f_objs.append(_make_qgs_field(add_name, f_kind))

                    if missing_f_objs:
                        if pipe_layer.isEditable():
                            pipe_layer.commitChanges()
                        if pipe_layer.dataProvider() and (pipe_layer.dataProvider().capabilities() & _enum(QgsVectorDataProvider, "Capability", "AddAttributes")):
                            pipe_layer.dataProvider().addAttributes(missing_f_objs)
                            pipe_layer.updateFields()
                        else:
                            pipe_layer.startEditing()
                            for mf in missing_f_objs:
                                pipe_layer.addAttribute(mf)
                            pipe_layer.updateFields()

                    if not pipe_layer.isEditable():
                        pipe_layer.startEditing()

                    used_idx = set()
                    field_idx_map = {}
                    for f_obj in req_fields:
                        found_i = find_field_idx(pipe_layer, f_obj.name(), used_idx, f_obj.type())
                        if found_i == -1 and f_obj.name() in shp_safe_alias:
                            found_i = find_field_idx(pipe_layer, shp_safe_alias[f_obj.name()], used_idx, f_obj.type())
                        if found_i != -1:
                            used_idx.add(found_i)
                        field_idx_map[f_obj.name()] = found_i

                    user_lbl_col = self.cmb_pipe_id.currentField()
                    user_lbl_idx = pipe_layer.fields().indexFromName(user_lbl_col) if user_lbl_col else -1
                    is_multi_line = QgsWkbTypes.isMultiType(pipe_layer.wkbType())
                    split_parent_fids_calc = {p["fid"] for p in pipes_out if p.get("is_split_child", False)}
                    saved_calc_split_valves = []
                    split_calc_child_labels = []
                    f_vt_c = self.resolve_actual_field_name(pipe_layer, "Valve Type")
                    f_vs_c = self.resolve_actual_field_name(pipe_layer, "Valve Setting (m)")
                    f_vc_c = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
                    p_fn_c = pipe_layer.fields().names()
                    if split_parent_fids_calc and f_vt_c in p_fn_c and f_vc_c in p_fn_c:
                        orig_feats_c = {f.id(): f for f in pipe_layer.getFeatures()}
                        for sp_fid in split_parent_fids_calc:
                            of_v = orig_feats_c.get(sp_fid)
                            if of_v and of_v.hasGeometry() and not of_v.geometry().isEmpty():
                                vt_v = self.safe_str(of_v[f_vt_c], "").strip().upper()
                                if vt_v:
                                    vs_v = self.safe_float(of_v[f_vs_c], 0.0) if f_vs_c in p_fn_c else 0.0
                                    vc_v = self.safe_float(of_v[f_vc_c], None)
                                    gl_v = of_v.geometry().length()
                                    ch_v = max(0.0, min(gl_v, float(vc_v))) if vc_v is not None else (0.5 * gl_v)
                                    pt_v = of_v.geometry().interpolate(ch_v)
                                    if pt_v and not pt_v.isEmpty():
                                        saved_calc_split_valves.append({"vt": vt_v, "vs": vs_v, "pt": pt_v.asPoint()})
                        for p_c in pipes_out:
                            if p_c["fid"] in split_parent_fids_calc and p_c.get("label"):
                                split_calc_child_labels.append(p_c["label"])
                    new_split_feats = []
                    pipe_layer.blockSignals(True)
                    try:
                        for p in pipes_out:
                            vals = [
                                p["start_node"], p["stop_node"], p["label"], p["length"],
                                p["flow_lps"], p["dia"], p["pipe_name"], round(float(p["head_loss"]), 3),
                                round(float(p["hgl_start"]), 3), round(float(p["hgl_end"]), 3),
                                round(float(p["pressure_start"]), 3), round(float(p["pressure_end"]), 3),
                                p["vel"], round(float(p["hl_grad"]), 3), p["cr"],
                                "",
                                p.get("chak_name", ""), p.get("chak_area_ha", 0.0), p.get("local_demand_lps", 0.0),
                                round(float(p.get("elev_start", 250.0)), 3), round(float(p.get("elev_end", 250.0)), 3),
                                p.get("stop_node_type", "Junction"), p.get("node_status", "OK"),
                                p.get("vel_status", "OK")
                            ]
                            out_geom = QgsGeometry.fromPolylineXY([QgsPointXY(v[0], v[1]) for v in p["verts_2d"]])
                            if xform_work_to_pipe:
                                try:
                                    out_geom.transform(xform_work_to_pipe)
                                except Exception as _ex:
                                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                            if is_multi_line:
                                out_geom.convertToMultiType()

                            if not p.get("is_split_child", False):
                                for f_obj, val in zip(req_fields, vals):
                                    f_idx = field_idx_map.get(f_obj.name(), -1)
                                    if f_idx >= 0:
                                        c_val = _coerce_val_for_field(pipe_layer.fields().at(f_idx), val)
                                        pipe_layer.changeAttributeValue(p["fid"], f_idx, c_val)
                                if user_lbl_idx >= 0:
                                    c_lbl = _coerce_val_for_field(pipe_layer.fields().at(user_lbl_idx), p["label"])
                                    pipe_layer.changeAttributeValue(p["fid"], user_lbl_idx, c_lbl)
                                vl_col_nm = self.resolve_actual_field_name(pipe_layer, "Valve Loss (m)")
                                vl_col_idx = pipe_layer.fields().indexFromName(vl_col_nm) if vl_col_nm in pipe_layer.fields().names() else -1
                                if vl_col_idx >= 0:
                                    pipe_layer.changeAttributeValue(p["fid"], vl_col_idx, round(float(p.get("valve_loss", 0.0) or 0.0), 3))
                                if p.get("reversed_fixed", False):
                                    vc_col_nm = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
                                    vc_col_idx = pipe_layer.fields().indexFromName(vc_col_nm) if vc_col_nm in pipe_layer.fields().names() else -1
                                    if vc_col_idx >= 0:
                                        ft_cur = pipe_layer.getFeature(p["fid"])
                                        if ft_cur.isValid():
                                            old_vc = self.safe_float(ft_cur[vc_col_idx], None)
                                            if old_vc is not None and old_vc > 0.0:
                                                new_vc = round(max(0.0, float(p.get("length", 0.0) or 0.0) - float(old_vc)), 2)
                                                pipe_layer.changeAttributeValue(p["fid"], vc_col_idx, new_vc)
                                pipe_layer.changeGeometry(p["fid"], out_geom)
                            else:
                                nf = QgsFeature(pipe_layer.fields())
                                nf.setGeometry(out_geom)
                                for f_obj, val in zip(req_fields, vals):
                                    f_idx = field_idx_map.get(f_obj.name(), -1)
                                    if f_idx >= 0:
                                        c_val = _coerce_val_for_field(pipe_layer.fields().at(f_idx), val)
                                        nf.setAttribute(f_idx, c_val)
                                if user_lbl_idx >= 0:
                                    c_lbl = _coerce_val_for_field(pipe_layer.fields().at(user_lbl_idx), p["label"])
                                    nf.setAttribute(user_lbl_idx, c_lbl)
                                vl_col_nm = self.resolve_actual_field_name(pipe_layer, "Valve Loss (m)")
                                vl_col_idx = pipe_layer.fields().indexFromName(vl_col_nm) if vl_col_nm in pipe_layer.fields().names() else -1
                                if vl_col_idx >= 0:
                                    nf.setAttribute(vl_col_idx, round(float(p.get("valve_loss", 0.0) or 0.0), 3))
                                new_split_feats.append(nf)

                        if new_split_feats:
                            pipe_layer.addFeatures(new_split_feats)
                    finally:
                        pipe_layer.blockSignals(False)

                    if not pipe_layer.commitChanges():
                        errs = "; ".join(pipe_layer.commitErrors())
                        pipe_layer.rollBack()
                        raise RuntimeError(f"commitChanges failed: {errs}")
                    if saved_calc_split_valves and split_calc_child_labels:
                        self._transfer_valve_to_matching_pipes(pipe_layer, saved_calc_split_valves, split_calc_child_labels)
                    target_pipe_lyr = pipe_layer

                    self.cmb_pipe_dia_field.setLayer(pipe_layer)
                    actual_dia_col = self.resolve_actual_field_name(pipe_layer, "Dia. (mm)")
                    if actual_dia_col in pipe_layer.fields().names():
                        self.cmb_pipe_dia_field.setField(actual_dia_col)
                    pipe_layer.updateExtents()
                    pipe_layer.triggerRepaint()
                except Exception as ex:
                    if pipe_layer.isEditable():
                        pipe_layer.rollBack()
                    self.log_error(f"Transaction rolled back on Pipe Layer: {ex}")
                    return
            else:
                calc_lyr_name = f"{base_name}_Calculated"
                existing_calc_lyrs = [
                    lyr for lyr in project.mapLayers().values()
                    if lyr and lyr.isValid() and lyr.name() == calc_lyr_name and lyr.crs() == work_crs
                ]
                if existing_calc_lyrs:
                    target_pipe_lyr = existing_calc_lyrs[0]
                    for extra_c in existing_calc_lyrs[1:]:
                        try:
                            project.removeMapLayer(extra_c.id())
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    if target_pipe_lyr.isEditable():
                        target_pipe_lyr.commitChanges()
                    _upgrade_legacy_field_names_in_place(target_pipe_lyr)
                    pr = target_pipe_lyr.dataProvider()
                    existing_f_names = set(target_pipe_lyr.fields().names())
                    missing_calc_f = [f_obj for f_obj in req_fields if self.resolve_actual_field_name(target_pipe_lyr, f_obj.name()) not in existing_f_names]
                    if missing_calc_f:
                        pr.addAttributes(missing_calc_f)
                        target_pipe_lyr.updateFields()
                else:
                    target_pipe_lyr = self._create_or_load_permanent_gpkg_layer(
                        calc_lyr_name, "LineString", work_crs, req_fields
                    )
                    _upgrade_legacy_field_names_in_place(target_pipe_lyr)
                    pr = target_pipe_lyr.dataProvider()

                calc_col_indices = [
                    target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, f_obj.name()))
                    for f_obj in req_fields
                ]
                lbl_col_i = target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, "Label"))
                ex_fids_by_lbl = {}
                if existing_calc_lyrs and lbl_col_i >= 0:
                    for ef in target_pipe_lyr.getFeatures(QgsFeatureRequest().setFlags(_enum(QgsFeatureRequest, "Flag", "NoGeometry")).setSubsetOfAttributes([lbl_col_i])):
                        l_s = self.safe_str(ef.attribute(lbl_col_i), "").strip().upper()
                        if l_s:
                            ex_fids_by_lbl[l_s] = int(ef.id())

                can_update_in_place = (
                    bool(ex_fids_by_lbl) and
                    len(ex_fids_by_lbl) == len(pipes_out) and
                    all(str(p.get("label", "")).strip().upper() in ex_fids_by_lbl for p in pipes_out)
                )
                if can_update_in_place:
                    g_map = {}
                    a_map = {}
                    _t_fnames_ip = target_pipe_lyr.fields().names()
                    vl_c_nm = self.resolve_actual_field_name(target_pipe_lyr, "Valve Loss (m)")
                    vl_c_i = target_pipe_lyr.fields().indexFromName(vl_c_nm) if vl_c_nm in _t_fnames_ip else -1
                    vc_c_nm = self.resolve_actual_field_name(target_pipe_lyr, "Valve Chainage (m)")
                    vc_c_i = target_pipe_lyr.fields().indexFromName(vc_c_nm) if vc_c_nm in _t_fnames_ip else -1
                    for p in pipes_out:
                        efid = ex_fids_by_lbl[str(p.get("label", "")).strip().upper()]
                        g_map[efid] = QgsGeometry.fromPolylineXY([QgsPointXY(v[0], v[1]) for v in p["verts_2d"]])
                        vals = [
                            p["start_node"], p["stop_node"], p["label"], p["length"],
                            p["flow_lps"], p["dia"], p["pipe_name"], round(float(p["head_loss"]), 3),
                            round(float(p["hgl_start"]), 3), round(float(p["hgl_end"]), 3),
                            round(float(p["pressure_start"]), 3), round(float(p["pressure_end"]), 3),
                            p["vel"], round(float(p["hl_grad"]), 3), p["cr"],
                            "",
                            p.get("chak_name", ""), p.get("chak_area_ha", 0.0), p.get("local_demand_lps", 0.0),
                            round(float(p.get("elev_start", 250.0)), 3), round(float(p.get("elev_end", 250.0)), 3),
                            p.get("stop_node_type", "Junction"), p.get("node_status", "OK"),
                            p.get("vel_status", "OK")
                        ]
                        row_amap = {c_idx: val for c_idx, val in zip(calc_col_indices, vals) if c_idx >= 0}
                        if vl_c_i >= 0:
                            row_amap[vl_c_i] = round(float(p.get("valve_loss", 0.0) or 0.0), 3)
                        if p.get("reversed_fixed", False):
                            if vc_c_i >= 0:
                                ft_c_cur = target_pipe_lyr.getFeature(efid)
                                if ft_c_cur.isValid():
                                    old_vc_c = self.safe_float(ft_c_cur[vc_c_i], None)
                                    if old_vc_c is not None and old_vc_c > 0.0:
                                        row_amap[vc_c_i] = round(max(0.0, float(p.get("length", 0.0) or 0.0) - float(old_vc_c)), 2)
                        a_map[efid] = row_amap
                    pr.changeGeometryValues(g_map)
                    pr.changeAttributeValues(a_map)
                else:
                    if existing_calc_lyrs:
                        if not pr.truncate():
                            pr.deleteFeatures(target_pipe_lyr.allFeatureIds())
                    feats = []
                    src_valve_by_fid = {}
                    split_parent_fids_new = {int(p["fid"]) for p in pipes_out if p.get("is_split_child", False)}
                    saved_new_split_valves = []
                    split_new_child_labels = [p["label"] for p in pipes_out if int(p["fid"]) in split_parent_fids_new and p.get("label")]
                    if pipe_layer and pipe_layer.isValid():
                        s_fn = pipe_layer.fields().names()
                        s_vt = self.resolve_actual_field_name(pipe_layer, "Valve Type")
                        s_vs = self.resolve_actual_field_name(pipe_layer, "Valve Setting (m)")
                        s_vc = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
                        if s_vt in s_fn:
                            for sft in pipe_layer.getFeatures():
                                svt = self.safe_str(sft[s_vt], "").strip().upper()
                                if svt:
                                    svs = self.safe_float(sft[s_vs], 0.0) if s_vs in s_fn else 0.0
                                    svc = self.safe_float(sft[s_vc], 0.0) if s_vc in s_fn else 0.0
                                    sfid_i = int(sft.id())
                                    if sfid_i in split_parent_fids_new and sft.hasGeometry() and not sft.geometry().isEmpty():
                                        gl_s = sft.geometry().length()
                                        ch_s = max(0.0, min(gl_s, float(svc)))
                                        pt_s = sft.geometry().interpolate(ch_s)
                                        if pt_s and not pt_s.isEmpty():
                                            saved_new_split_valves.append({"vt": svt, "vs": svs, "pt": pt_s.asPoint()})
                                    else:
                                        src_valve_by_fid[sfid_i] = (svt, svs, svc)
                            if src_valve_by_fid or saved_new_split_valves or ctx.get("has_valves"):
                                v_needed = [
                                    ("Valve Type", "string"),
                                    ("Valve Setting (m)", "double"),
                                    ("Valve Chainage (m)", "double"),
                                    ("Valve Loss (m)", "double"),
                                ]
                                t_fn_now = target_pipe_lyr.fields().names()
                                v_add = [_make_qgs_field(cn, ck) for cn, ck in v_needed if self.resolve_actual_field_name(target_pipe_lyr, cn) not in t_fn_now]
                                if v_add:
                                    pr.addAttributes(v_add)
                                    target_pipe_lyr.updateFields()
                    t_fn_all = target_pipe_lyr.fields().names()
                    vt_c_i = target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, "Valve Type")) if self.resolve_actual_field_name(target_pipe_lyr, "Valve Type") in t_fn_all else -1
                    vs_c_i = target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, "Valve Setting (m)")) if self.resolve_actual_field_name(target_pipe_lyr, "Valve Setting (m)") in t_fn_all else -1
                    vc_c_i = target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, "Valve Chainage (m)")) if self.resolve_actual_field_name(target_pipe_lyr, "Valve Chainage (m)") in t_fn_all else -1
                    vl_c_i = target_pipe_lyr.fields().indexFromName(self.resolve_actual_field_name(target_pipe_lyr, "Valve Loss (m)")) if self.resolve_actual_field_name(target_pipe_lyr, "Valve Loss (m)") in t_fn_all else -1
                    for p in pipes_out:
                        f = QgsFeature(target_pipe_lyr.fields())
                        f.setGeometry(QgsGeometry.fromPolylineXY([QgsPointXY(v[0], v[1]) for v in p["verts_2d"]]))
                        vals = [
                            p["start_node"], p["stop_node"], p["label"], p["length"],
                            p["flow_lps"], p["dia"], p["pipe_name"], round(float(p["head_loss"]), 3),
                            round(float(p["hgl_start"]), 3), round(float(p["hgl_end"]), 3),
                            round(float(p["pressure_start"]), 3), round(float(p["pressure_end"]), 3),
                            p["vel"], round(float(p["hl_grad"]), 3), p["cr"],
                            "",
                            p.get("chak_name", ""), p.get("chak_area_ha", 0.0), p.get("local_demand_lps", 0.0),
                            round(float(p.get("elev_start", 250.0)), 3), round(float(p.get("elev_end", 250.0)), 3),
                            p.get("stop_node_type", "Junction"), p.get("node_status", "OK"),
                            p.get("vel_status", "OK")
                        ]
                        for c_idx, val in zip(calc_col_indices, vals):
                            if c_idx >= 0:
                                f.setAttribute(c_idx, val)
                        if not p.get("is_split_child", False) and int(p["fid"]) in src_valve_by_fid:
                            svt, svs, svc = src_valve_by_fid[int(p["fid"])]
                            if p.get("reversed_fixed", False) and svc > 0.0:
                                svc = round(max(0.0, float(p.get("length", 0.0) or 0.0) - float(svc)), 2)
                            if vt_c_i >= 0: f.setAttribute(vt_c_i, svt)
                            if vs_c_i >= 0: f.setAttribute(vs_c_i, round(float(svs), 3))
                            if vc_c_i >= 0: f.setAttribute(vc_c_i, round(float(svc), 2))
                        if vl_c_i >= 0:
                            f.setAttribute(vl_c_i, round(float(p.get("valve_loss", 0.0) or 0.0), 3))
                        feats.append(f)
                    pr.addFeatures(feats)
                    if saved_new_split_valves and split_new_child_labels:
                        self._transfer_valve_to_matching_pipes(target_pipe_lyr, saved_new_split_valves, split_new_child_labels)
                target_pipe_lyr.updateExtents()
                try:
                    target_pipe_lyr.dataChanged.emit()
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                if not existing_calc_lyrs:
                    self.add_layer_to_group(project, target_group, target_pipe_lyr, True)
                elif root_tree.findLayer(target_pipe_lyr.id()) is None:
                    target_group.addLayer(target_pipe_lyr)

            self.last_calculated_pipe_layer = target_pipe_lyr
            self.last_calculated_outlet_layer = target_pipe_lyr
            self.last_calculated_junction_layer = target_pipe_lyr
            self._sync_valve_info_and_table_config(target_pipe_lyr)
            self.setup_diameter_dropdown_widget(target_pipe_lyr, boq_list, [p["dia"] for p in pipes_out])
            self.apply_unified_single_layer_symbology(target_pipe_lyr)
            self.apply_unified_single_layer_labels(target_pipe_lyr)
            self._auto_verify_limits_after_calc = False
            if resp.get("min_catalog_dia") is not None:
                self._last_server_min_catalog_dia = float(resp.get("min_catalog_dia"))

            # 2. 3D HGL Vector Line Layer (LineStringZ rendered directly from cloud response)
            hgl_req_fields = [
                _make_qgs_field("Pipe", "string"), _make_qgs_field("Start_Node", "string"),
                _make_qgs_field("End_Node", "string"), _make_qgs_field("HGL_Start_m", "double"),
                _make_qgs_field("HGL_End_m", "double"), _make_qgs_field("Headloss_m", "double"),
                _make_qgs_field("HL_Grad_m_km", "double")
            ]
            existing_hgl_lyrs = [
                lyr for lyr in project.mapLayers().values()
                if lyr and lyr.isValid() and lyr.name() == "HGL_Profile_Line"
            ]
            vl_hgl = None
            pending_hgl_popup_msg = None
            allow_hgl_profile = bool(resp.get("allow_hgl", resp.get("permissions", {}).get("hgl_profile", True)))
            self._allow_hgl_profile = allow_hgl_profile
            if allow_hgl_profile:
                self._hgl_limit_notified = False
            hgl_pipes = [
                p for p in pipes_out
                if float(p.get("flow_lps", 0.0) or 0.0) > 1e-6 and len(p.get("verts_3d") or []) >= 2
            ] if allow_hgl_profile else []
            if not allow_hgl_profile:
                # Allow_HGL is NO: remove any stale HGL_Profile_Line layer and defer popup until canvas is unfrozen
                for stale_hgl in existing_hgl_lyrs:
                    with contextlib.suppress(Exception):
                        project.removeMapLayer(stale_hgl.id())
                _raw_hgl_msg = str(
                    resp.get("hgl_notice")
                    or "HGL profile vector line will not be shown. Upgrade to Premium to continue viewing 3D HGL profiles."
                ).strip()
                if IRRIPDN_PRIMARY_EMAIL not in _raw_hgl_msg:
                    hgl_msg = f"{_raw_hgl_msg}\n\n{IRRIPDN_PREMIUM_CONTACT_TEXT}"
                else:
                    hgl_msg = _raw_hgl_msg
                self.log_warning(hgl_msg)
                if not getattr(self, "_hgl_limit_notified", False):
                    self._hgl_limit_notified = True
                    pending_hgl_popup_msg = hgl_msg
            elif not hgl_pipes:
                # Zero-flow network: do NOT create/add HGL_Profile_Line; clear any stale HGL layer features
                for stale_hgl in existing_hgl_lyrs:
                    with contextlib.suppress(Exception):
                        if stale_hgl.isEditable():
                            stale_hgl.commitChanges()
                        fids_clr = [int(f.id()) for f in stale_hgl.getFeatures()]
                        if fids_clr:
                            stale_hgl.dataProvider().deleteFeatures(fids_clr)
                            stale_hgl.updateExtents()
                            stale_hgl.triggerRepaint()
                hgl_pipes = []
            elif existing_hgl_lyrs:
                vl_hgl = existing_hgl_lyrs[0]
                for extra_hgl in existing_hgl_lyrs[1:]:
                    try:
                        project.removeMapLayer(extra_hgl.id())
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                if vl_hgl.isEditable():
                    vl_hgl.commitChanges()
                pr_hgl = vl_hgl.dataProvider()
            else:
                vl_hgl = self._create_or_load_permanent_gpkg_layer(
                    "HGL_Profile_Line", "LineStringZ", work_crs, hgl_req_fields
                )
                pr_hgl = vl_hgl.dataProvider()

            hgl_col_indices = [vl_hgl.fields().indexFromName(f_obj.name()) for f_obj in hgl_req_fields] if hgl_pipes else []
            hgl_pipe_i = vl_hgl.fields().indexFromName("Pipe") if hgl_pipes else -1
            ex_hgl_by_lbl = {}
            if hgl_pipes and existing_hgl_lyrs and hgl_pipe_i >= 0:
                for ehf in vl_hgl.getFeatures(QgsFeatureRequest().setFlags(_enum(QgsFeatureRequest, "Flag", "NoGeometry")).setSubsetOfAttributes([hgl_pipe_i])):
                    ps = self.safe_str(ehf.attribute(hgl_pipe_i), "").strip().upper()
                    if ps:
                        ex_hgl_by_lbl[ps] = int(ehf.id())

            can_hgl_in_place = (
                bool(hgl_pipes) and
                bool(ex_hgl_by_lbl) and
                len(ex_hgl_by_lbl) == len(hgl_pipes) and
                all(str(p.get("label", "")).strip().upper() in ex_hgl_by_lbl for p in hgl_pipes)
            )
            if not hgl_pipes:
                pass
            elif can_hgl_in_place:
                hg_map = {}
                ha_map = {}
                for p in hgl_pipes:
                    hfid = ex_hgl_by_lbl[str(p.get("label", "")).strip().upper()]
                    pts_3d = [QgsPoint(float(v[0]), float(v[1]), float(v[2])) for v in p["verts_3d"]]
                    hg_map[hfid] = QgsGeometry(QgsLineString(pts_3d))
                    h_vals = [
                        p["label"], p["start_node"], p["stop_node"],
                        p["hgl_start"], p["hgl_end"], p["head_loss"], p["hl_grad"]
                    ]
                    ha_map[hfid] = {c_idx: val for c_idx, val in zip(hgl_col_indices, h_vals) if c_idx >= 0}
                pr_hgl.changeGeometryValues(hg_map)
                pr_hgl.changeAttributeValues(ha_map)
            else:
                if existing_hgl_lyrs:
                    if not pr_hgl.truncate():
                        pr_hgl.deleteFeatures(vl_hgl.allFeatureIds())
                hgl_feats = []
                for p in hgl_pipes:
                    hf = QgsFeature(vl_hgl.fields())
                    pts_3d = [QgsPoint(float(v[0]), float(v[1]), float(v[2])) for v in p["verts_3d"]]
                    hf.setGeometry(QgsGeometry(QgsLineString(pts_3d)))
                    h_vals = [
                        p["label"], p["start_node"], p["stop_node"],
                        p["hgl_start"], p["hgl_end"], p["head_loss"], p["hl_grad"]
                    ]
                    for c_idx, val in zip(hgl_col_indices, h_vals):
                        if c_idx >= 0:
                            hf.setAttribute(c_idx, val)
                    hgl_feats.append(hf)
                pr_hgl.addFeatures(hgl_feats)
            if vl_hgl is not None:
                vl_hgl.updateExtents()
                _set_layer_single_symbol(vl_hgl, self.make_line_symbol(QColor(0, 102, 255), 0.65, QColor(0, 102, 255), False))
                if not existing_hgl_lyrs:
                    self.add_layer_to_group(project, target_group, vl_hgl, True)
                else:
                    if root_tree.findLayer(vl_hgl.id()) is None:
                        target_group.addLayer(vl_hgl)

            for _prof_lyr, _is_3d_hgl in ((vl_hgl, True), (target_pipe_lyr, False)):
                try:
                    if _prof_lyr and _prof_lyr.isValid() and hasattr(_prof_lyr, "elevationProperties"):
                        ep = _prof_lyr.elevationProperties()
                        if ep is not None:
                            if hasattr(Qgis, "AltitudeClamping") and hasattr(ep, "setClamping"):
                                ep.setClamping(Qgis.AltitudeClamping.Absolute)
                            if hasattr(Qgis, "AltitudeBinding") and hasattr(ep, "setBinding"):
                                ep.setBinding(Qgis.AltitudeBinding.Vertex)
                            if hasattr(ep, "setExtrusionEnabled"):
                                ep.setExtrusionEnabled(False)
                            if hasattr(ep, "setRespectLayerSymbology"):
                                ep.setRespectLayerSymbology(True)
                            if hasattr(ep, "setCustomToleranceEnabled"):
                                ep.setCustomToleranceEnabled(True)
                            if hasattr(ep, "setCustomTolerance"):
                                ep.setCustomTolerance(1.5 if _is_3d_hgl else 0.5)
                            if hasattr(ep, "profileGenerationPropertyChanged"):
                                try:
                                    ep.profileGenerationPropertyChanged.emit()
                                except Exception as _ex:
                                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            if vl_hgl is not None:
                vl_hgl.triggerRepaint()
                try:
                    vl_hgl.dataChanged.emit()
                except Exception as _ex:
                    QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
            self._refresh_open_elevation_profile_canvases()

            # 3. Problem_Chaks Layer
            prob_req_fields = [
                _make_qgs_field("Chak_Name", "string"),
                _make_qgs_field("Outlet_Count", "int"),
                _make_qgs_field("Issue", "string")
            ]
            existing_prob_lyrs = [
                lyr for lyr in project.mapLayers().values()
                if lyr and lyr.isValid() and lyr.name() == "Problem_Chaks"
            ]
            if problem_chaks:
                if existing_prob_lyrs:
                    vl_prob = existing_prob_lyrs[0]
                    for extra_p in existing_prob_lyrs[1:]:
                        try:
                            project.removeMapLayer(extra_p.id())
                        except Exception as _ex:
                            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
                    if vl_prob.isEditable():
                        vl_prob.commitChanges()
                    pr_p = vl_prob.dataProvider()
                    if not pr_p.truncate():
                        pr_p.deleteFeatures(vl_prob.allFeatureIds())
                else:
                    vl_prob = self._create_or_load_permanent_gpkg_layer(
                        "Problem_Chaks", "Polygon", work_crs, prob_req_fields
                    )
                    pr_p = vl_prob.dataProvider()
                prob_col_indices = [vl_prob.fields().indexFromName(f_obj.name()) for f_obj in prob_req_fields]
                p_feats = []
                for pc in problem_chaks:
                    c_geom = chak_geom_cache.get(int(pc["cid"])) if pc.get("cid") is not None else None
                    if c_geom:
                        p_txt = f"⚠️ [CHAK OUTLET ISSUE] Chak '{pc['name']}': {pc['issue']}"
                        self.add_notification_item(self.lst_notifications, p_txt, QgsGeometry(c_geom), None, "#e65100")
                        if hasattr(self, "lst_modifier_notifications"):
                            self.add_notification_item(self.lst_modifier_notifications, p_txt, QgsGeometry(c_geom), None, "#e65100")
                        pf = QgsFeature(vl_prob.fields())
                        pf.setGeometry(c_geom)
                        for c_idx, val in zip(prob_col_indices, [pc["name"], pc["outlet_count"], pc["issue"]]):
                            if c_idx >= 0:
                                pf.setAttribute(c_idx, val)
                        p_feats.append(pf)
                pr_p.addFeatures(p_feats)
                vl_prob.updateExtents()
                sym_p = QgsSymbol.defaultSymbol(_WKB_POLY_GEOM)
                sym_p.setColor(QColor(241, 196, 15, 0))
                sym_p.symbolLayer(0).setStrokeColor(QColor(230, 126, 34))
                sym_p.symbolLayer(0).setStrokeWidth(0.95)
                _set_layer_single_symbol(vl_prob, sym_p)
                vl_prob.triggerRepaint()
                if not existing_prob_lyrs:
                    self.add_layer_to_group(project, target_group, vl_prob, True)
                elif root_tree.findLayer(vl_prob.id()) is None:
                    target_group.addLayer(vl_prob)
            else:
                for old_prob in existing_prob_lyrs:
                    try:
                        project.removeMapLayer(old_prob.id())
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        finally:
            self._is_updating_layers = False
            chak_geom_cache.clear()
            _get_iface().mapCanvas().freeze(False)
            _get_iface().mapCanvas().refresh()

        if pending_hgl_popup_msg:
            with contextlib.suppress(Exception):
                QMessageBox.information(self, "HGL Profile Notice", pending_hgl_popup_msg)

        min_v = stats.get("min_vel_ms", 0.0)
        max_v = stats.get("max_vel_ms", 0.0)
        min_p = stats.get("min_press_m", 0.0)
        max_p = stats.get("max_press_m", 0.0)
        v_cnt = len(violations)

        summary_banner = (
            f"📊 Vel: {min_v:.2f}..{max_v:.2f} m/s ({stats.get('min_vel_pipe', 'N/A')} / {stats.get('max_vel_pipe', 'N/A')})  |  "
            f"Junc P: {stats.get('min_junc_press_m', min_p):.2f}..{stats.get('max_junc_press_m', max_p):.2f} m  |  "
            f"Outlet P: {stats.get('min_outlet_press_m', min_p):.2f}..{stats.get('max_outlet_press_m', max_p):.2f} m  |  "
            f"Violations: {v_cnt}"
        )
        self.lbl_hyd_summary.setText(summary_banner)
        self.lbl_hyd_summary.setStyleSheet("font-weight: bold; color: #b71c1c; font-size: 11px;" if v_cnt > 0 else "font-weight: bold; color: #1b5e20; font-size: 11px;")
        if hasattr(self, "lbl_modifier_summary"):
            self.lbl_modifier_summary.setText(summary_banner)
            self.lbl_modifier_summary.setStyleSheet("font-weight: bold; color: #b71c1c; font-size: 10px;" if v_cnt > 0 else "font-weight: bold; color: #1b5e20; font-size: 10px;")

        if self._should_ignore_x_crossings():
            align_notices = [iss for iss in align_notices if not self._is_x_crossing_issue(iss)]
        for iss in align_notices:
            geom_w = self.build_highlight_geom_from_dict(iss)
            self.add_notification_item(self.lst_notifications, iss["text"], geom_w, iss.get("fid"), iss.get("color", "#1565C0"))
            if hasattr(self, "lst_modifier_notifications"):
                self.add_notification_item(self.lst_modifier_notifications, iss["text"], geom_w, iss.get("fid"), iss.get("color", "#1565C0"))

        for viol in violations:
            geom_w = self.build_highlight_geom_from_dict(viol)
            self.add_notification_item(self.lst_notifications, viol["text"], geom_w, viol.get("fid"), viol.get("color", "#c62828"))
            if hasattr(self, "lst_modifier_notifications"):
                self.add_notification_item(self.lst_modifier_notifications, viol["text"], geom_w, viol.get("fid"), viol.get("color", "#c62828"))

        if v_cnt == 0 and not align_notices:
            ok_txt = "✅ All active pipes, junctions, and outlets are within user-defined Velocity and Pressure limits!"
            ok_item = QListWidgetItem(ok_txt)
            ok_item.setForeground(QColor("#2e7d32"))
            self.lst_notifications.addItem(ok_item)
            if hasattr(self, "lst_modifier_notifications"):
                ok_item2 = QListWidgetItem(ok_txt)
                ok_item2.setForeground(QColor("#2e7d32"))
                self.lst_modifier_notifications.addItem(ok_item2)

        self._schedule_auto_save()
        msg = f"✅ Cloud Calculation complete (Run #{run_num} | {v_cnt} limit violations | Auto-Saved to disk)."
        self.log_info(msg)
        _get_iface().messageBar().pushMessage(LOG_TAG, msg, level=_MSG_SUCCESS, duration=4)
        if self._queued_calc_request is not None and hasattr(self, "_interactive_recalc_timer"):
            self._interactive_recalc_timer.start(250)



    # ==========================================================================
    # v3.3.0 METHODS: STOP PROCESS, REGISTRATION/AGREEMENT, VALVES, NODES GEN,
    # RE-CALCULATE MODIFIED NETWORK, AND TAB 10 INSPECTOR / LABEL RENAMER
    # ==========================================================================
    def _log_client_error_async(self, tool_name: str, category: str, msg: str, pipe_cnt: int = 0, src_cnt: int = 0, chak_cnt: int = 0):
        """Logs client bugs / wrong-input blocks asynchronously to Error_Logs via server.py."""
        uid = self.txt_user_id.text().strip() if hasattr(self, "txt_user_id") else "UNKNOWN"
        payload = {
            "user_id": uid or "UNKNOWN",
            "device_id": getattr(self, "device_id", ""),
            "tool_name": tool_name,
            "error_category": category,
            "error_message": str(msg)[:450],
            "pipe_count": int(pipe_cnt),
            "source_count": int(src_cnt),
            "chak_count": int(chak_cnt),
        }
        t_err = _CloudJsonPostTask("Log Error", "/api/v1/log-error", payload, None)
        self._register_background_task(t_err)

    def _run_preflight_input_guardrails(self, pipe_layer, source_layer, chak_layer=None, tool_name="Hydraulic Calculation") -> bool:
        """
        Lightning-fast (< 15 ms) pre-flight input check using O(1) metadata counts, cached layer
        extents, 50-feature sampling (for Contour detection), and spatial-index source proximity.
        """
        if not _is_qgis_obj_alive(pipe_layer) or not _is_qgis_obj_alive(source_layer):
            self.log_error("Select both Pipe Alignment and Source Points layers first.", show_popup=True)
            return False
        p_cnt = int(pipe_layer.featureCount())
        s_cnt = int(source_layer.featureCount())
        c_cnt = int(chak_layer.featureCount()) if _is_qgis_obj_alive(chak_layer) else 0

        def _fail(cat, txt):
            self._log_client_error_async(tool_name, cat, txt, p_cnt, s_cnt, c_cnt)
            self.log_error(txt, show_popup=True)
            return False

        if p_cnt <= 0:
            return _fail("EMPTY_LAYER", "Selected Pipe layer has 0 features.")
        if p_cnt > 4000:
            return _fail("WRONG_INPUT_TOO_MANY_PIPES", f"Selected Pipe layer has {p_cnt:,} features (max 4,000 allowed). Did you accidentally select Contours or Roads?")
        if s_cnt <= 0:
            return _fail("EMPTY_SOURCE", "Selected Source Points layer has 0 features.")
        if s_cnt > p_cnt:
            return _fail("WRONG_INPUT_SOURCES", f"Source count ({s_cnt}) exceeds Pipe count ({p_cnt}). Did you select a survey/vertex layer as Sources?")
        if _is_qgis_obj_alive(chak_layer):
            if chak_layer.id() == pipe_layer.id():
                return _fail("DUPLICATE_LAYER", "Pipe layer and Chak layer cannot be the same layer.")
            if c_cnt <= 0:
                return _fail("EMPTY_CHAK", "Selected Chak Polygons layer has 0 features.")
            if c_cnt > 2000:
                return _fail("WRONG_INPUT_TOO_MANY_CHAKS", f"Selected Chak layer has {c_cnt:,} polygons (max 2,000 allowed).")

        # Contour / Non-Network Layer Guardrails (< 20 ms, scans full layer up to 4,000 features)
        lname_low = (pipe_layer.name() or "").strip().lower()
        if "contour" in lname_low:
            return _fail(
                "CONTOUR_LAYER_NAME",
                f"Selected Pipe layer '{pipe_layer.name()}' appears to be a Contour layer. Please select a Pipe Alignment layer."
            )

        is_metric_crs = (pipe_layer.crs().mapUnits() == _DIST_METERS)
        ring_tol = 0.05 if is_metric_crs else 1e-6
        ep_grid = 2.0 if is_metric_crs else 0.00002
        scanned, closed_rings, total_v = 0, 0, 0
        ep_counts = {}
        line_eps = []
        for ft in pipe_layer.getFeatures(QgsFeatureRequest().setSubsetOfAttributes([])):
            scanned += 1
            g = ft.geometry()
            if g and not g.isEmpty():
                vs = [QgsPointXY(v.x(), v.y()) for v in g.vertices()]
                nv = len(vs)
                total_v += nv
                if nv >= 2:
                    if nv >= 3 and math.hypot(vs[0].x() - vs[-1].x(), vs[0].y() - vs[-1].y()) < ring_tol:
                        closed_rings += 1
                    k0 = (round(vs[0].x() / ep_grid), round(vs[0].y() / ep_grid))
                    k1 = (round(vs[-1].x() / ep_grid), round(vs[-1].y() / ep_grid))
                    ep_counts[k0] = ep_counts.get(k0, 0) + 1
                    ep_counts[k1] = ep_counts.get(k1, 0) + 1
                    line_eps.append((k0, k1))
            if total_v > 50000:
                return _fail(
                    "CONTOUR_OR_DENSE_LAYER",
                    f"Selected Pipe layer has excessive vertices (>50,000 across {p_cnt:,} features), typical of a Contour or dense boundary layer — not a branched pipe network."
                )

        if scanned > 0:
            avg_v = total_v / float(scanned)
            if (scanned >= 10 and (closed_rings / float(scanned)) > 0.35) or (scanned >= 30 and avg_v > 60.0) or avg_v > 100.0:
                return _fail(
                    "CONTOUR_OR_RING_LAYER",
                    f"Selected Pipe layer looks like Contours or closed rings (avg {avg_v:.1f} vertices/line, {closed_rings} closed loops), not a branched pipe network."
                )
            if len(line_eps) >= 15:
                isolated_lines = sum(1 for (k0, k1) in line_eps if ep_counts.get(k0, 0) <= 1 and ep_counts.get(k1, 0) <= 1)
                iso_ratio = isolated_lines / float(len(line_eps))
                if iso_ratio > 0.65:
                    return _fail(
                        "CONTOUR_DISCONNECTED_LINES",
                        f"Selected Pipe layer looks like Contours or disconnected lines ({int(iso_ratio * 100)}% of lines do not connect to any other pipe), not a branched pipe network."
                    )

        # Fast spatial-index check that at least one Source is near a Pipe (2-10 ms)
        proj = QgsProject.instance()
        xf_sp = QgsCoordinateTransform(source_layer.crs(), pipe_layer.crs(), proj) if source_layer.crs() != pipe_layer.crs() else None
        buf = 50.0 if pipe_layer.crs().mapUnits() == _DIST_METERS else 0.001
        any_conn = False
        for sf in source_layer.getFeatures():
            if not sf.hasGeometry() or sf.geometry().isEmpty():
                continue
            sg = QgsGeometry(sf.geometry())
            if xf_sp:
                with contextlib.suppress(Exception):
                    sg.transform(xf_sp)
            _s_verts = [QgsPointXY(v.x(), v.y()) for v in sg.vertices() if not (math.isnan(v.x()) or math.isnan(v.y()))]
            if not _s_verts:
                continue
            pt_s = _s_verts[0]
            rect = QgsRectangle(pt_s.x() - buf, pt_s.y() - buf, pt_s.x() + buf, pt_s.y() + buf)
            for _pf in pipe_layer.getFeatures(QgsFeatureRequest().setFilterRect(rect).setSubsetOfAttributes([])):
                any_conn = True
                break
            if any_conn:
                break
        if not any_conn:
            return _fail("DISCONNECTED_SOURCE", "Not a single Source point is connected to any Pipe (within 50 m). Check layer selection or CRS.")
        return True

    def logout_and_switch_account(self):
        """Clears locally saved credentials and opens StartupAuthDialog to log in or register."""
        qs = QSettings("PDNCloud", "HydraulicClient")
        qs.setValue("user_id", "")
        qs.setValue("api_key", "")
        self.txt_user_id.setText("")
        self.txt_api_key.setText("")
        _SHEET_PERM_CACHE.clear()
        _clear_session_token()
        self._hgl_limit_notified = False
        self._allow_hgl_profile = True
        auth_dlg = StartupAuthDialog(self)
        if auth_dlg.exec() == getattr(QDialog, "Accepted", 1) and auth_dlg.logged_uid:
            self.txt_user_id.setText(auth_dlg.logged_uid)
            self.txt_api_key.setText(auth_dlg.logged_key)
            qs.setValue("agreement_accepted", True)
            self.save_current_settings()
            self.log_info(f"Switched active account to '{auth_dlg.logged_uid}'.")

    def update_quota_badge_from_response(self, resp: dict):
        """Updates the top status bar Monthly Quota badge from any cloud response."""
        if not isinstance(resp, dict) or not hasattr(self, "lbl_quota_badge"):
            return
        ut = str(resp.get("user_type", "")).strip()
        mr = resp.get("monthly_runs")
        if ut.lower() == "premium":
            self.lbl_quota_badge.setText("Plan: Premium (Unlimited Runs)")
            self.lbl_quota_badge.setVisible(True)
        elif mr is not None:
            self.lbl_quota_badge.setText(f"Monthly Runs: {int(mr)} / 100")
            self.lbl_quota_badge.setVisible(True)

    def _slide_valve_on_pipe_and_recalc(self, fid: int, pipe_label: str, new_pt_lyr: QgsPointXY):
        """Slides a pipe's valve marker strictly along that pipe polyline, records Undo/Redo, and recalculates dynamically."""
        active_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(active_lyr):
            return
        base_lyr = self.cmb_pipes.currentLayer()
        f_vc = self.resolve_actual_field_name(active_lyr, "Valve Chainage (m)")
        if f_vc not in active_lyr.fields().names():
            return
        ft = active_lyr.getFeature(int(fid))
        if not ft.isValid() or not ft.hasGeometry() or ft.geometry().isEmpty():
            return
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (_is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = {k: dict(v, verts=[list(pt) for pt in v.get("verts", [])]) for k, v in self._shifter_geom_overrides.items()}

        _, new_ch = _exact_polyline_chainage_2d(ft.geometry(), new_pt_lyr)
        clamped_ch = round(max(0.1, min(max(0.1, ft.geometry().length() - 0.1), float(new_ch))), 2)
        i_vc = active_lyr.fields().indexFromName(f_vc)
        was_ed = active_lyr.isEditable()
        if not was_ed:
            active_lyr.startEditing()
        active_lyr.changeAttributeValue(ft.id(), i_vc, clamped_ch)
        if not was_ed and not active_lyr.commitChanges():
            active_lyr.rollBack()
        active_lyr.triggerRepaint()

        if _is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id():
            f_vc_b = self.resolve_actual_field_name(base_lyr, "Valve Chainage (m)")
            f_lb_b = self.resolve_actual_field_name(base_lyr, "Label")
            if f_vc_b in base_lyr.fields().names():
                i_vc_b = base_lyr.fields().indexFromName(f_vc_b)
                i_lb_b = base_lyr.fields().indexFromName(f_lb_b) if f_lb_b in base_lyr.fields().names() else -1
                was_ed_b = base_lyr.isEditable()
                if not was_ed_b:
                    base_lyr.startEditing()
                for bft in base_lyr.getFeatures():
                    if i_lb_b >= 0 and self.safe_str(bft[i_lb_b], "").strip().upper() == pipe_label.strip().upper():
                        base_lyr.changeAttributeValue(bft.id(), i_vc_b, clamped_ch)
                if not was_ed_b and not base_lyr.commitChanges():
                    base_lyr.rollBack()

        self._record_full_modifier_undo_entry(
            f"Slide Valve ({pipe_label} -> {clamped_ch:.1f}m)",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before,
            dynamic_recalc=True, recalc_action_type="node_shifter"
        )
        self._sync_valve_info_and_table_config(active_lyr)
        self._cached_calc_state = None
        self.log_info(f"Slid valve on Pipe {pipe_label} to Chainage = {clamped_ch:.2f} m. Recalculating...")
        self._schedule_interactive_cloud_recalc(
            action_type="node_shifter",
            use_cached_network=False,
            delay_ms=200,
            strict_gatekeeper=True,
            modifier_action=f"Slide Valve on {pipe_label} ({clamped_ch:.1f}m)"
        )

    def _transfer_valve_to_matching_pipes(self, target_lyr, saved_valves: list, candidate_labels: list):
        """Transfers/preserves saved valve records onto the closest split or merged pipe using exact bent-pipe projection."""
        if not saved_valves or not _is_qgis_obj_alive(target_lyr):
            return
        f_names = target_lyr.fields().names()
        f_vt = self.resolve_actual_field_name(target_lyr, "Valve Type")
        f_vs = self.resolve_actual_field_name(target_lyr, "Valve Setting (m)")
        f_vc = self.resolve_actual_field_name(target_lyr, "Valve Chainage (m)")
        f_vl = self.resolve_actual_field_name(target_lyr, "Valve Loss (m)")
        f_lbl = self.resolve_actual_field_name(target_lyr, "Label")
        if f_vt not in f_names or f_vc not in f_names or f_lbl not in f_names:
            return
        cand_set = {str(lbl).strip().upper() for lbl in candidate_labels if lbl}
        cand_feats = [ft for ft in target_lyr.getFeatures() if self.safe_str(ft[f_lbl], "").strip().upper() in cand_set]
        if not cand_feats:
            return
        i_vt, i_vs, i_vc, i_vl = (
            target_lyr.fields().indexFromName(f_vt),
            target_lyr.fields().indexFromName(f_vs),
            target_lyr.fields().indexFromName(f_vc),
            target_lyr.fields().indexFromName(f_vl),
        )
        was_ed = target_lyr.isEditable()
        if not was_ed:
            target_lyr.startEditing()
        for cf in cand_feats:
            for ic in (i_vt, i_vs, i_vc, i_vl):
                if ic >= 0:
                    target_lyr.changeAttributeValue(cf.id(), ic, NULL)
        for vrec in saved_valves:
            vpt = vrec["pt"]
            best_cf, best_d, best_ch = None, float("inf"), 0.0
            for cf in cand_feats:
                if cf.hasGeometry() and not cf.geometry().isEmpty():
                    d_c, ch_c = _exact_polyline_chainage_2d(cf.geometry(), vpt)
                    if d_c < best_d:
                        best_d, best_ch, best_cf = d_c, ch_c, cf
            if best_cf is not None:
                if i_vt >= 0: target_lyr.changeAttributeValue(best_cf.id(), i_vt, vrec["vt"])
                if i_vs >= 0: target_lyr.changeAttributeValue(best_cf.id(), i_vs, vrec["vs"])
                if i_vc >= 0: target_lyr.changeAttributeValue(best_cf.id(), i_vc, round(best_ch, 2))
                if i_vl >= 0: target_lyr.changeAttributeValue(best_cf.id(), i_vl, NULL)
        if not was_ed and not target_lyr.commitChanges():
            target_lyr.rollBack()
        self._sync_valve_info_and_table_config(target_lyr)

    def stop_active_process(self):
        """Immediately aborts any running cloud task so QGIS never hangs."""
        if getattr(self, "active_task", None) is not None:
            with contextlib.suppress(Exception):
                if hasattr(self.active_task, "abort_network"):
                    self.active_task.abort_network()
                else:
                    self.active_task.cancel()
        for t in list(getattr(self, "_bg_tasks", [])):
            with contextlib.suppress(Exception):
                if hasattr(t, "abort_network"):
                    t.abort_network()
                else:
                    t.cancel()
        self.is_calculating = False
        self._pending_context = None
        self.set_action_buttons_enabled(True)
        self.log_info("⏹ Process stopped by user.")

    def get_min_catalog_dia(self) -> float:
        """Returns minimum pipe diameter from server-parsed BOQ catalog (falls back to default spinbox)."""
        if getattr(self, "_last_server_min_catalog_dia", None) is not None:
            with contextlib.suppress(Exception):
                v_srv = float(self._last_server_min_catalog_dia)
                if v_srv > 0:
                    return v_srv
        with contextlib.suppress(Exception):
            if hasattr(self, "_get_cached_boq_catalog"):
                cat = self._get_cached_boq_catalog() or []
                dias = [float(item["id"]) for item in cat if item.get("id") and float(item["id"]) > 0]
                if dias:
                    return min(dias)
        return float(self.spn_default_dia.value()) if hasattr(self, "spn_default_dia") else 200.0

    def _ensure_user_agreement_accepted(self) -> bool:
        """Checks QSettings for accepted User Agreement; prompts concisely if not yet agreed."""
        qs = QSettings("PDNCloud", "HydraulicClient")
        if qs.value("agreement_accepted", False, type=bool):
            return True
        dlg = UserAgreementDialog(self)
        if dlg.exec() == getattr(QDialog, "Accepted", 1):
            qs.setValue("agreement_accepted", True)
            return True
        self.log_error("You must accept the User Agreement to use this plugin.", show_popup=True)
        return False

    def open_registration_and_agreement_dialog(self):
        """Opens the User Registration (with Email OTP) & User Agreement dialog."""
        dlg = UserRegistrationDialog(self)
        if dlg.exec() == getattr(QDialog, "Accepted", 1):
            if dlg.registered_uid:
                self.txt_user_id.setText(dlg.registered_uid)
                self.txt_api_key.setText(dlg.registered_pwd or "")
                QSettings("PDNCloud", "HydraulicClient").setValue("agreement_accepted", True)
                self.save_current_settings()
                self.log_info(f"Account '{dlg.registered_uid}' registered and ready!")

    @staticmethod
    def _format_valve_info(v_type: str, v_set, v_ch, v_loss) -> str:
        vt = str(v_type or "").strip().upper()
        if not vt:
            return ""
        ch_s = f"{float(v_ch):.1f}m" if v_ch is not None else "0.0m"
        if vt in ("OPEN", "CLOSED", "ISOLATION"):
            return f"{vt} | Ch: {ch_s}"
        set_s = f"{float(v_set):.1f}m" if v_set is not None else "0.0m"
        vl_f = float(v_loss or 0.0)
        if vl_f > 1e-4:
            return f"{vt} | Set: {set_s} | Ch: {ch_s} | Loss: {vl_f:.3f}m"
        return f"{vt} | Set: {set_s} | Ch: {ch_s}"

    def _get_hidden_attribute_column_names(self, layer) -> set:
        raw_hidden = (
            "fid", "Valve Type", "Valve Setting (m)", "Valve Chainage (m)", "Valve Loss (m)",
            "Pipe Spec.", "Pipe Specification", "Chak Name", "Chak Area (Ha)",
            "Demand (L/s)", "Outlet Demand (L/s)", "Start Elev (m)", "Stop Elev (m)",
            "Node_Type", "Node_Stat", "Vel_Stat", "Rate_Per_m", "Pipe_Cost",
            "Chak_Total_Ha", "Chak_Cmd_Ha", "Chak_Uncmd_Ha", "Chak_Pct_Cmd", "Chak_Pct_Uncmd"
        )
        out = {c.lower() for c in raw_hidden}
        if _is_qgis_obj_alive(layer) and layer.isValid():
            for c in raw_hidden:
                resolved = self.resolve_actual_field_name(layer, c)
                if resolved:
                    out.add(resolved.lower())
        return out

    def _sync_valve_info_and_table_config(self, layer):
        """Populates combined Valve_Info column, hides raw valve + internal columns, and auto-fits visible column widths."""
        if not _is_qgis_obj_alive(layer) or not layer.isValid():
            return
        try:
            f_names = layer.fields().names()
            f_vi = self.resolve_actual_field_name(layer, "Valve_Info")
            f_vt = self.resolve_actual_field_name(layer, "Valve Type")
            f_vs = self.resolve_actual_field_name(layer, "Valve Setting (m)")
            f_vc = self.resolve_actual_field_name(layer, "Valve Chainage (m)")
            f_vl = self.resolve_actual_field_name(layer, "Valve Loss (m)")

            # 1. Populate combined Valve_Info string from the 4 raw valve columns
            if f_vi in f_names:
                i_vi = layer.fields().indexFromName(f_vi)
                i_vt = layer.fields().indexFromName(f_vt) if f_vt in f_names else -1
                i_vs = layer.fields().indexFromName(f_vs) if f_vs in f_names else -1
                i_vc = layer.fields().indexFromName(f_vc) if f_vc in f_names else -1
                i_vl = layer.fields().indexFromName(f_vl) if f_vl in f_names else -1
                vi_updates = {}
                for ft in layer.getFeatures():
                    vt_v = self.safe_str(ft.attribute(i_vt), "") if i_vt >= 0 else ""
                    vs_v = self.safe_float(ft.attribute(i_vs), 0.0) if i_vs >= 0 else 0.0
                    vc_v = self.safe_float(ft.attribute(i_vc), 0.0) if i_vc >= 0 else 0.0
                    vl_v = self.safe_float(ft.attribute(i_vl), 0.0) if i_vl >= 0 else 0.0
                    new_vi = self._format_valve_info(vt_v, vs_v, vc_v, vl_v)
                    cur_vi = self.safe_str(ft.attribute(i_vi), "")
                    if new_vi != cur_vi:
                        vi_updates[int(ft.id())] = {i_vi: new_vi}
                if vi_updates:
                    if layer.isEditable():
                        for fid_u, u_map in vi_updates.items():
                            layer.changeAttributeValue(fid_u, i_vi, u_map[i_vi])
                    elif layer.dataProvider() is not None:
                        layer.dataProvider().changeAttributeValues(vi_updates)

            # 2. Hide internal/raw columns and auto-fit visible column widths via QgsAttributeTableConfig
            hidden_low = self._get_hidden_attribute_column_names(layer)
            max_lens = {fn: len(fn) for fn in f_names}
            sample_n = 0
            for ft in layer.getFeatures():
                sample_n += 1
                if sample_n > 250:
                    break
                for idx, fn in enumerate(f_names):
                    if fn.lower() in hidden_low:
                        continue
                    v = ft.attribute(idx)
                    if v is not None and v != NULL:
                        s_len = len(f"{v:.3f}") if isinstance(v, float) else len(str(v))
                        if s_len > max_lens[fn]:
                            max_lens[fn] = s_len

            cfg = layer.attributeTableConfig()
            cfg.update(layer.fields())
            cols = cfg.columns()
            for col in cols:
                c_low = str(col.name or "").lower()
                if c_low in hidden_low:
                    col.hidden = True
                else:
                    col.hidden = False
                    char_w = max_lens.get(col.name, len(col.name))
                    col.width = max(78, min(265, int(char_w * 7.8 + 26)))
            cfg.setColumns(cols)
            layer.setAttributeTableConfig(cfg)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)

    def _enter_non_dynamic_edit_state(self, target_lyr, info_msg: str):
        """
        For non-dynamic Alignment Modifier tools (Add Junction, Remove Junction, Draw Pipe, Remove Pipe):
        clears calculated hydraulic results & calculation labels, keeping ONLY input fields & labels
        (Pipe Label, Node Names, Diameter, and entered Valve inputs) until Re-Calculate is clicked.
        """
        if _is_qgis_obj_alive(target_lyr) and target_lyr.isValid():
            calc_only_cols = (
                "Flow (L/s)", "Headloss (m)", "HGL (Start) (m)", "HGL (Stop) (m)",
                "Pressure (Start) (m)", "Pressure (Stop) (m)", "Velocity (m/s)",
                "Headloss Gradient (m/km)", "Chak Name", "Chak Area (Ha)", "Demand (L/s)",
                "Node_Type", "Node_Stat", "Vel_Stat", "Valve Loss (m)"
            )
            f_names = target_lyr.fields().names()
            idxs = [target_lyr.fields().indexFromName(self.resolve_actual_field_name(target_lyr, c))
                    for c in calc_only_cols if self.resolve_actual_field_name(target_lyr, c) in f_names]
            idxs = [i for i in idxs if i >= 0]
            if idxs:
                was_ed = target_lyr.isEditable()
                if not was_ed:
                    target_lyr.startEditing()
                target_lyr.blockSignals(True)
                try:
                    for ft in target_lyr.getFeatures():
                        fid = int(ft.id())
                        for ic in idxs:
                            target_lyr.changeAttributeValue(fid, ic, NULL)
                finally:
                    target_lyr.blockSignals(False)
                if not was_ed and not target_lyr.commitChanges():
                    target_lyr.rollBack()
            with contextlib.suppress(Exception):
                setattr(target_lyr, "_pdn_lbl_sig", None)
                target_lyr.setLabelsEnabled(False)
            self.apply_flow_arrow_style(target_lyr)
            hgl_lyrs = QgsProject.instance().mapLayersByName("HGL_Profile_Line")
            if hgl_lyrs:
                h_lyr = hgl_lyrs[0]
                if _is_qgis_obj_alive(h_lyr) and h_lyr.isValid():
                    try:
                        if h_lyr.isEditable():
                            h_lyr.commitChanges()
                        h_pr = h_lyr.dataProvider()
                        if not h_pr.truncate():
                            h_pr.deleteFeatures(h_lyr.allFeatureIds())
                        h_lyr.updateExtents()
                        h_lyr.triggerRepaint()
                    except Exception as _ex:
                        QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        self._cached_calc_state = None
        if hasattr(self, "lbl_modifier_summary"):
            self.lbl_modifier_summary.setText(info_msg)
        self.log_info(info_msg)

    def _apply_input_only_labels(self, layer):
        """Shows ONLY input labels (Pipe Label, Diameter, and Node names) during non-dynamic edits."""
        if not _is_qgis_obj_alive(layer) or not layer.isValid():
            return
        with contextlib.suppress(Exception):
            setattr(layer, "_pdn_lbl_sig", None)
        f_lbl = self.resolve_actual_field_name(layer, "Label")
        f_dia = self.resolve_actual_field_name(layer, "Diameter (mm)")
        f_sn = self.resolve_actual_field_name(layer, "Start Node")
        f_en = self.resolve_actual_field_name(layer, "Stop Node")
        f_names = layer.fields().names()
        root_r = QgsRuleBasedLabeling.Rule(None)
        if f_lbl in f_names:
            expr_p = f"concat(\"{f_lbl}\", ' | D=', round(coalesce(\"{f_dia}\", 0), 0), 'mm')" if f_dia in f_names else f"\"{f_lbl}\""
            pal_p = self._build_pal_settings(expr_p, self.spn_pipe_font.value(), QColor(45, 45, 45), is_end_point=False)
            rp = QgsRuleBasedLabeling.Rule(pal_p)
            rp.setDescription("Input Pipe Label")
            root_r.appendChild(rp)
        if f_en in f_names:
            pal_n = self._build_pal_settings(f"\"{f_en}\"", self.spn_outlet_font.value(), QColor(140, 65, 5), is_end_point=True, quad_below=True)
            rn = QgsRuleBasedLabeling.Rule(pal_n)
            rn.setDescription("Input Node Label")
            root_r.appendChild(rn)
        layer.setLabeling(QgsRuleBasedLabeling(root_r))
        layer.setLabelsEnabled(True)
        layer.triggerRepaint()

    def _collect_pipe_layer_valves(self, pipe_layer, xform_pipe_to_work=None) -> list:
        """Reads all pipe-stored valves (Valve Type, Setting, Chainage) to send to server.py."""
        valves_out = []
        if not _is_qgis_obj_alive(pipe_layer) or not pipe_layer.isValid():
            return valves_out
        f_names = pipe_layer.fields().names()
        f_vt = self.resolve_actual_field_name(pipe_layer, "Valve Type")
        f_vs = self.resolve_actual_field_name(pipe_layer, "Valve Setting (m)")
        f_vc = self.resolve_actual_field_name(pipe_layer, "Valve Chainage (m)")
        f_lbl = self.resolve_actual_field_name(pipe_layer, "Label")
        if f_vt not in f_names:
            return valves_out
        for ft in pipe_layer.getFeatures():
            vt = self.safe_str(ft[f_vt], "").strip().upper()
            if not vt:
                continue
            v_set = self.safe_float(ft[f_vs], 0.0) if f_vs in f_names else 0.0
            v_ch = self.safe_float(ft[f_vc], None) if f_vc in f_names else None
            lbl = self.safe_str(ft[f_lbl], f"P_{ft.id()}") if f_lbl in f_names else f"P_{ft.id()}"
            geom = QgsGeometry(ft.geometry())
            if xform_pipe_to_work is not None:
                with contextlib.suppress(Exception):
                    geom.transform(xform_pipe_to_work)
            g_len = geom.length() if geom and not geom.isEmpty() else 0.0
            ch_use = max(0.0, min(g_len, float(v_ch))) if v_ch is not None else (0.5 * g_len)
            pt_g = geom.interpolate(ch_use) if g_len > 0 else None
            vx = round(pt_g.asPoint().x(), 3) if (pt_g and not pt_g.isEmpty()) else None
            vy = round(pt_g.asPoint().y(), 3) if (pt_g and not pt_g.isEmpty()) else None
            valves_out.append({
                "valve_id": f"{vt}_{lbl}",
                "valve_type": vt,
                "setting": float(v_set or 0.0),
                "pipe_label": lbl,
                "node_id": None,
                "x": vx,
                "y": vy
            })
        return valves_out

    def open_valve_panel_for_pipe_hit(self, hit_info: dict):
        """Populates the left-docked Valve Config panel when user clicks a pipe with Add Valve."""
        self._pending_valve_hit = hit_info
        p_lbl = hit_info.get("label", "Pipe")
        ch_m = round(float(hit_info.get("chainage_m", 0.0)), 2)
        self.lbl_vp_pipe.setText(f"{p_lbl} @ {ch_m} m")
        self.grp_valve_popup.setVisible(True)

    def apply_pending_valve_from_panel(self):
        """Writes 4 valve columns (no Valve Info) onto the clicked pipe and triggers dynamic cloud recalc."""
        hit = getattr(self, "_pending_valve_hit", None)
        if not hit:
            return
        active_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(active_lyr):
            return
        vt = self.cmb_vp_type.currentText().strip().upper()
        v_set = float(self.spn_vp_setting.value())
        ch_m = round(float(hit.get("chainage_m", 0.0)), 2)
        fid = int(hit["fid"])
        p_lbl = hit.get("label", f"P_{fid}")

        def _ensure_and_set_valve(lyr, target_fid, target_lbl):
            if not _is_qgis_obj_alive(lyr):
                return
            needed = [
                ("Valve Type", "string"),
                ("Valve Setting (m)", "double"),
                ("Valve Chainage (m)", "double"),
                ("Valve Loss (m)", "double"),
            ]
            f_names = lyr.fields().names()
            to_add = [_make_qgs_field(cn, ck) for cn, ck in needed if self.resolve_actual_field_name(lyr, cn) not in f_names]
            was_ed = lyr.isEditable()
            if to_add:
                if was_ed:
                    lyr.commitChanges()
                lyr.dataProvider().addAttributes(to_add)
                lyr.updateFields()
                if was_ed:
                    lyr.startEditing()
            if not lyr.isEditable():
                lyr.startEditing()
            i_vt = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Valve Type"))
            i_vs = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Valve Setting (m)"))
            i_vc = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Valve Chainage (m)"))
            i_vl = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Valve Loss (m)"))
            i_lbl = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Label"))
            same_as_active = (lyr.id() == active_lyr.id())
            for ft in lyr.getFeatures():
                if (same_as_active and int(ft.id()) == target_fid) or (i_lbl >= 0 and self.safe_str(ft[i_lbl], "").strip().upper() == target_lbl.strip().upper()):
                    if i_vt >= 0: lyr.changeAttributeValue(ft.id(), i_vt, vt)
                    if i_vs >= 0: lyr.changeAttributeValue(ft.id(), i_vs, round(v_set, 3))
                    if i_vc >= 0: lyr.changeAttributeValue(ft.id(), i_vc, ch_m)
                    if i_vl >= 0: lyr.changeAttributeValue(ft.id(), i_vl, 0.0)
            if not was_ed and not lyr.commitChanges():
                lyr.rollBack()

        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (_is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = {k: dict(v, verts=[list(pt) for pt in v.get("verts", [])]) for k, v in self._shifter_geom_overrides.items()}

        _ensure_and_set_valve(active_lyr, fid, p_lbl)
        if _is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id():
            _ensure_and_set_valve(base_lyr, fid, p_lbl)

        self._record_full_modifier_undo_entry(
            f"Add Valve ({vt} on {p_lbl})",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before,
            dynamic_recalc=True, recalc_action_type="valve_add"
        )
        self.grp_valve_popup.setVisible(False)
        self._pending_valve_hit = None
        self._cached_calc_state = None
        self._sync_valve_info_and_table_config(active_lyr)
        self.apply_flow_arrow_style(active_lyr)
        with contextlib.suppress(Exception):
            setattr(active_lyr, "_pdn_lbl_sig", None)
        self.apply_unified_single_layer_labels(active_lyr)
        self._schedule_interactive_cloud_recalc(
            action_type="valve_add",
            use_cached_network=False,
            strict_gatekeeper=True,
            modifier_action=f"Add {vt} on {p_lbl} ({v_set:g}m)"
        )

    def remove_valve_from_pipe(self, pipe_info: dict):
        """Clears valve attributes from a pipe; if no valves remain in the network, drops the 4 valve columns."""
        active_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(active_lyr):
            return
        fid = int(pipe_info["fid"])
        p_lbl = pipe_info.get("label", f"P_{fid}")
        v_cols = ("Valve Type", "Valve Setting (m)", "Valve Chainage (m)", "Valve Loss (m)")

        def _clear_and_prune(lyr):
            if not _is_qgis_obj_alive(lyr):
                return
            f_names = lyr.fields().names()
            i_lbl = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Label"))
            i_vt = lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, "Valve Type"))
            idxs = [lyr.fields().indexFromName(self.resolve_actual_field_name(lyr, c)) for c in v_cols if self.resolve_actual_field_name(lyr, c) in f_names]
            idxs = [i for i in idxs if i >= 0]
            if not idxs:
                return
            was_ed = lyr.isEditable()
            if not was_ed:
                lyr.startEditing()
            any_remaining = False
            same_as_active = (lyr.id() == active_lyr.id())
            for ft in lyr.getFeatures():
                is_tgt = (same_as_active and int(ft.id()) == fid) or (i_lbl >= 0 and self.safe_str(ft[i_lbl], "").strip().upper() == p_lbl.strip().upper())
                if is_tgt:
                    for ic in idxs:
                        lyr.changeAttributeValue(ft.id(), ic, NULL)
                elif i_vt >= 0 and self.safe_str(ft[i_vt], "").strip():
                    any_remaining = True
            if not was_ed and not lyr.commitChanges():
                lyr.rollBack()
            if not any_remaining:
                if lyr.isEditable():
                    lyr.commitChanges()
                lyr.dataProvider().deleteAttributes(sorted(idxs, reverse=True))
                lyr.updateFields()
                if was_ed:
                    lyr.startEditing()

        base_lyr = self.cmb_pipes.currentLayer()
        active_before = self._capture_full_layer_state(active_lyr)
        base_before = (
            self._capture_full_layer_state(base_lyr)
            if (_is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id())
            else None
        )
        dia_ov_before = dict(self.map_click_dia_overrides)
        geom_ov_before = {k: dict(v, verts=[list(pt) for pt in v.get("verts", [])]) for k, v in self._shifter_geom_overrides.items()}

        _clear_and_prune(active_lyr)
        self._sync_valve_info_and_table_config(active_lyr)
        if _is_qgis_obj_alive(base_lyr) and base_lyr.id() != active_lyr.id():
            _clear_and_prune(base_lyr)
            self._sync_valve_info_and_table_config(base_lyr)

        self._record_full_modifier_undo_entry(
            f"Remove Valve ({p_lbl})",
            active_lyr, base_lyr, active_before, base_before, dia_ov_before, geom_ov_before,
            dynamic_recalc=True, recalc_action_type="valve_remove"
        )
        self._cached_calc_state = None
        self.apply_flow_arrow_style(active_lyr)
        self._schedule_interactive_cloud_recalc(
            action_type="valve_remove",
            use_cached_network=False,
            strict_gatekeeper=True,
            modifier_action=f"Remove Valve on {p_lbl}"
        )

    def generate_nodes_point_layer(self):
        """Creates a Point Vector Layer of all Junctions & Outlets, turned OFF by default and with zero labeling."""
        pipe_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(pipe_lyr) or not pipe_lyr.isValid():
            self.log_error("Run hydraulic calculation first so node results are available.")
            return
        crs_auth = pipe_lyr.crs().authid() or "EPSG:32643"
        node_lyr_name = f"PDN_Nodes_{pipe_lyr.name()}"
        vl = QgsVectorLayer(f"Point?crs={crs_auth}", node_lyr_name, "memory")
        pr = vl.dataProvider()
        pr.addAttributes([
            _make_qgs_field("Node_ID", "string"),
            _make_qgs_field("Node_Type", "string"),
            _make_qgs_field("Elev_m", "double"),
            _make_qgs_field("HGL_m", "double"),
            _make_qgs_field("Pressure_m", "double"),
            _make_qgs_field("Demand_Lps", "double"),
            _make_qgs_field("Chak_Name", "string"),
            _make_qgs_field("Chak_Area_Ha", "double"),
        ])
        vl.updateFields()

        f_names = pipe_lyr.fields().names()
        def _fld(logical):
            nm = self.resolve_actual_field_name(pipe_lyr, logical)
            return nm if nm in f_names else None

        f_sn, f_en = _fld("Start Node"), _fld("Stop Node")
        f_es, f_ee = _fld("Start Elev (m)"), _fld("Stop Elev (m)")
        f_hs, f_he = _fld("HGL (Start) (m)"), _fld("HGL (Stop) (m)")
        f_ps, f_pe = _fld("Pressure (Start) (m)"), _fld("Pressure (Stop) (m)")
        f_nt, f_dem, f_cn, f_ca = _fld("Node_Type"), _fld("Demand (L/s)"), _fld("Chak Name"), _fld("Chak Area (Ha)")

        seen = {}
        for ft in pipe_lyr.getFeatures():
            g = ft.geometry()
            if not g or g.isEmpty():
                continue
            pts = [QgsPointXY(v.x(), v.y()) for v in g.vertices()]
            if len(pts) < 2:
                continue
            # Start node
            sn = self.safe_str(ft[f_sn], "") if f_sn else ""
            if sn and sn not in seen:
                seen[sn] = (
                    pts[0], "Source" if sn.upper().startswith("SRC") else "Junction",
                    self.safe_float(ft[f_es], 0.0) if f_es else 0.0,
                    self.safe_float(ft[f_hs], 0.0) if f_hs else 0.0,
                    self.safe_float(ft[f_ps], 0.0) if f_ps else 0.0,
                    0.0, "", 0.0
                )
            # Stop node
            en = self.safe_str(ft[f_en], "") if f_en else ""
            if en:
                nt = self.safe_str(ft[f_nt], "Junction") if f_nt else "Junction"
                seen[en] = (
                    pts[-1], nt,
                    self.safe_float(ft[f_ee], 0.0) if f_ee else 0.0,
                    self.safe_float(ft[f_he], 0.0) if f_he else 0.0,
                    self.safe_float(ft[f_pe], 0.0) if f_pe else 0.0,
                    self.safe_float(ft[f_dem], 0.0) if (f_dem and nt == "Outlet") else 0.0,
                    self.safe_str(ft[f_cn], "") if (f_cn and nt == "Outlet") else "",
                    self.safe_float(ft[f_ca], 0.0) if (f_ca and nt == "Outlet") else 0.0
                )

        feats = []
        for nid, rec in seen.items():
            nf = QgsFeature(vl.fields())
            nf.setGeometry(QgsGeometry.fromPointXY(rec[0]))
            nf.setAttributes([nid, rec[1], rec[2], rec[3], rec[4], rec[5], rec[6], rec[7]])
            feats.append(nf)
        pr.addFeatures(feats)
        vl.updateExtents()
        vl.setLabelsEnabled(False)
        QgsProject.instance().addMapLayer(vl)
        # Turn OFF layer visibility in the layer tree by default
        root = QgsProject.instance().layerTreeRoot()
        node_tree = root.findLayer(vl.id()) if root else None
        if node_tree is not None:
            node_tree.setItemVisibilityChecked(False)
        self.log_info(f"📍 Created '{node_lyr_name}' with {len(feats)} nodes (hidden & unlabeled by default).")

    def recalculate_modified_network(self):
        """
        Re-calculates the live modified network (from Tab 8 non-dynamic tools OR native QGIS
        digitization tools). Assigns minimum catalog diameter to any pipe missing a diameter,
        validates alignment on cloud, and shows full results or clears calculation attributes on failure.
        """
        active_lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(active_lyr) or not active_lyr.isValid():
            self.log_error("Select a Pipe Alignment layer first.")
            return
        # Ensure any newly drawn lines without diameter get minimum catalog diameter
        min_dia = self.get_min_catalog_dia()
        f_names = active_lyr.fields().names()
        f_dia = self.resolve_actual_field_name(active_lyr, "Diameter (mm)")
        u_dia = self.cmb_pipe_dia_field.currentField() if hasattr(self, "cmb_pipe_dia_field") else ""
        f_lbl = self.resolve_actual_field_name(active_lyr, "Label")
        u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
        if f_dia in f_names:
            d_idx = active_lyr.fields().indexFromName(f_dia)
            ud_idx = active_lyr.fields().indexFromName(u_dia) if (u_dia and u_dia in f_names) else -1
            was_ed = active_lyr.isEditable()
            if not was_ed:
                active_lyr.startEditing()
            for ft in active_lyr.getFeatures():
                cur_d = self.safe_float(ft[d_idx], None)
                if (cur_d is None or cur_d <= 10.0) and ud_idx >= 0:
                    cur_d = self.safe_float(ft[ud_idx], None)
                flbl = self.safe_str(ft[f_lbl], "") if f_lbl in f_names else ""
                if not flbl and u_lbl and u_lbl in f_names:
                    flbl = self.safe_str(ft[u_lbl], "")
                lu = flbl.strip().upper()
                if (cur_d is None or cur_d <= 10.0) and lu:
                    cur_d = self.map_click_dia_overrides.get(lu) or self.custom_label_dia_map.get(lu)
                if cur_d is None or float(cur_d) <= 10.0:
                    active_lyr.changeAttributeValue(ft.id(), d_idx, min_dia)
                elif self.safe_float(ft[d_idx], None) is None or self.safe_float(ft[d_idx], 0.0) <= 10.0:
                    active_lyr.changeAttributeValue(ft.id(), d_idx, float(cur_d))
            if not was_ed and not active_lyr.commitChanges():
                active_lyr.rollBack()
        self._cached_calc_state = None
        self._auto_verify_limits_after_calc = False
        self.start_async_calculation(
            action_type="hydraulic_calc",
            use_cached_network=False,
            strict_gatekeeper=True,
            modifier_action="Re-Calculate Modified Network"
        )

    def activate_click_inspect_tool(self):
        """Activates the Tab 10 Click-to-Inspect / Rename Label map tool."""
        self.deactivate_all_modifier_tools()
        ifc = _get_iface(self)
        if ifc is None or ifc.mapCanvas() is None:
            return
        canvas = ifc.mapCanvas()
        tool = ClickInspectLabelMapTool(canvas, self)
        self._click_inspect_tool = tool
        canvas.setMapTool(tool)

    def populate_inspector_for_click(self, kind: str, data: dict):
        """Populates Tab 10 Sub-section 1 (Editable Label) and Sub-section 2 (Read-Only Results)."""
        self._inspected_target = {"kind": kind, "data": data}
        self.lbl_insp_kind.setText(kind)
        if kind in ("Pipe", "Junction"):
            self.txt_insp_label.setEnabled(True)
            self.btn_insp_save_label.setEnabled(True)
            self.txt_insp_label.setText(str(data.get("editable_label", "")))
            edit_tip = f"Edit {kind} label and click Apply Label Change."
            self.txt_insp_label.setToolTip(edit_tip)
            self.btn_insp_save_label.setToolTip(edit_tip)
        else:
            # Sources, Outlets, and Valves are strictly read-only in Tab 7
            self.txt_insp_label.setEnabled(False)
            self.btn_insp_save_label.setEnabled(False)
            self.txt_insp_label.setText(str(data.get("editable_label", kind)))
            if kind == "Source":
                ro_tip = "Sources are read-only here because they are controlled by the Source Points layer (Pipes and Junctions remain editable)."
            elif kind == "Outlet":
                ro_tip = "Outlets are read-only here because they are controlled by the Chak Polygons layer (Pipes and Junctions remain editable)."
            else:
                ro_tip = "Valves are read-only here. Use Tab 6 (Alignment Modifier) to edit or remove valves."
            self.txt_insp_label.setToolTip(ro_tip)
            self.btn_insp_save_label.setToolTip(ro_tip)

        rows = data.get("results", [])
        self.tbl_insp_results.setRowCount(len(rows))
        for r_i, (k_txt, v_txt) in enumerate(rows):
            self.tbl_insp_results.setItem(r_i, 0, QTableWidgetItem(str(k_txt)))
            self.tbl_insp_results.setItem(r_i, 1, QTableWidgetItem(str(v_txt)))
        self.tbl_insp_results.resizeColumnToContents(0)

    def _make_unique_name_with_suffix(self, desired: str, existing_upper: set) -> str:
        base = desired.strip()
        if not base:
            base = "Item"
        if base.upper() not in existing_upper:
            return base
        n = 1
        while f"{base}({n})".upper() in existing_upper:
            n += 1
        return f"{base}({n})"

    def apply_inspected_label_change(self):
        """Saves unique Pipe or Node label immediately into pipe layer attributes and refreshes map labels."""
        tgt = getattr(self, "_inspected_target", None)
        if not tgt:
            return
        lyr = self.get_active_pipe_layer()
        if not _is_qgis_obj_alive(lyr) or not lyr.isValid():
            return
        kind = tgt["kind"]
        data = tgt["data"]
        if kind not in ("Pipe", "Junction"):
            return
        new_raw = self.txt_insp_label.text().strip()
        if not new_raw:
            self.log_error("Label cannot be empty.")
            return
        f_names = lyr.fields().names()
        f_lbl = self.resolve_actual_field_name(lyr, "Label")
        f_sn = self.resolve_actual_field_name(lyr, "Start Node")
        f_en = self.resolve_actual_field_name(lyr, "Stop Node")

        was_ed = lyr.isEditable()
        if not was_ed:
            lyr.startEditing()

        final_node = new_raw
        i_sn = lyr.fields().indexFromName(f_sn) if f_sn in f_names else -1
        i_en = lyr.fields().indexFromName(f_en) if f_en in f_names else -1
        u_lbl = self.cmb_pipe_id.currentField() if hasattr(self, "cmb_pipe_id") else ""
        i_ulbl = lyr.fields().indexFromName(u_lbl) if (u_lbl and u_lbl in f_names) else -1

        if kind == "Pipe" and (f_lbl in f_names or i_ulbl >= 0):
            fid = int(data["fid"])
            old_lbl = str(data.get("editable_label", "")).strip()
            i_lbl = lyr.fields().indexFromName(f_lbl) if f_lbl in f_names else i_ulbl
            existing = {self.safe_str(ft[i_lbl], "").strip().upper() for ft in lyr.getFeatures() if int(ft.id()) != fid}
            final_lbl = self._make_unique_name_with_suffix(new_raw, existing)
            if i_lbl >= 0:
                lyr.changeAttributeValue(fid, i_lbl, final_lbl)
            if i_ulbl >= 0 and i_ulbl != i_lbl:
                lyr.changeAttributeValue(fid, i_ulbl, final_lbl)
            old_up, new_up = old_lbl.upper(), final_lbl.upper()
            if old_up and old_up != new_up:
                if old_up in self.map_click_dia_overrides:
                    self.map_click_dia_overrides[new_up] = self.map_click_dia_overrides.pop(old_up)
                if old_up in self.custom_label_dia_map:
                    self.custom_label_dia_map[new_up] = self.custom_label_dia_map.pop(old_up)
                if old_up in self._shifter_geom_overrides:
                    self._shifter_geom_overrides[new_up] = self._shifter_geom_overrides.pop(old_up)
                base_lyr = self.cmb_pipes.currentLayer() if hasattr(self, "cmb_pipes") else None
                if _is_qgis_obj_alive(base_lyr) and base_lyr.isValid() and base_lyr.id() != lyr.id():
                    b_fn = base_lyr.fields().names()
                    b_fl = self.resolve_actual_field_name(base_lyr, "Label")
                    bi_fl = base_lyr.fields().indexFromName(b_fl) if b_fl in b_fn else -1
                    bi_ul = base_lyr.fields().indexFromName(u_lbl) if (u_lbl and u_lbl in b_fn) else -1
                    if bi_fl >= 0 or bi_ul >= 0:
                        was_be = base_lyr.isEditable()
                        if not was_be:
                            base_lyr.startEditing()
                        for bft in base_lyr.getFeatures():
                            b_cur = self.safe_str(bft[bi_fl], "") if bi_fl >= 0 else ""
                            if not b_cur and bi_ul >= 0:
                                b_cur = self.safe_str(bft[bi_ul], "")
                            if b_cur.strip().upper() == old_up:
                                if bi_fl >= 0:
                                    base_lyr.changeAttributeValue(bft.id(), bi_fl, final_lbl)
                                if bi_ul >= 0 and bi_ul != bi_fl:
                                    base_lyr.changeAttributeValue(bft.id(), bi_ul, final_lbl)
                        if not was_be and not base_lyr.commitChanges():
                            base_lyr.rollBack()
            self.txt_insp_label.setText(final_lbl)
            data["editable_label"] = final_lbl
        elif kind == "Junction" and i_sn >= 0 and i_en >= 0:
            old_node = str(data.get("editable_label", "")).strip()
            existing = set()
            for ft in lyr.getFeatures():
                s_v = self.safe_str(ft[i_sn], "").strip()
                e_v = self.safe_str(ft[i_en], "").strip()
                if s_v and s_v.upper() != old_node.upper():
                    existing.add(s_v.upper())
                if e_v and e_v.upper() != old_node.upper():
                    existing.add(e_v.upper())
            final_node = self._make_unique_name_with_suffix(new_raw, existing)
            for ft in lyr.getFeatures():
                if self.safe_str(ft[i_sn], "").strip().upper() == old_node.upper():
                    lyr.changeAttributeValue(ft.id(), i_sn, final_node)
                if self.safe_str(ft[i_en], "").strip().upper() == old_node.upper():
                    lyr.changeAttributeValue(ft.id(), i_en, final_node)
            self.txt_insp_label.setText(final_node)
            data["editable_label"] = final_node

        if not was_ed and not lyr.commitChanges():
            lyr.rollBack()
        self._cached_calc_state = None
        lyr.triggerRepaint()
        self.log_info(f"Updated {kind} label to '{self.txt_insp_label.text()}'.")




# ==============================================================================
# Regarding Copyright and Strict Warning - The cloud computation API, backend
# algorithms, and user credentials are proprietary services. Sharing API
# credentials, automated abuse, or unauthorized access to the cloud backend is
# prohibited and may result in account suspension and legal action.
# (Plugin client: Copyright (C) 2026 IrriPDN — GNU GPL v2 or later | irripdn@gmail.com)
# ==============================================================================
class PasswordResetDialog(QDialog):
    """Allows registered users to reset their password via 6-digit Email OTP."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PDN Hydraulic Cloud — Reset Password (OTP)")
        self.resize(380, 240)
        self._bg_tasks = []
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.ed_uid = QLineEdit()
        self.ed_otp = QLineEdit()
        self.ed_otp.setPlaceholderText("6-digit OTP from registered email")
        self.ed_new_pw = QLineEdit()
        self.ed_new_pw.setEchoMode(_QLE_PASSWORD)
        self.btn_send = QPushButton("Send Reset OTP")
        self.btn_send.clicked.connect(self._send_otp)
        uid_row = QHBoxLayout()
        uid_row.addWidget(self.ed_uid, stretch=1)
        uid_row.addWidget(self.btn_send)
        form.addRow("User ID:", uid_row)
        form.addRow("Email OTP:", self.ed_otp)
        form.addRow("New Password:", self.ed_new_pw)
        lay.addLayout(form)
        self.lbl_msg = QLabel("")
        self.lbl_msg.setWordWrap(True)
        self.lbl_msg.setStyleSheet("font-size: 10px; font-weight: bold; color: #1565c0;")
        lay.addWidget(self.lbl_msg)
        btns = QHBoxLayout()
        self.btn_ok = QPushButton("Verify OTP & Reset")
        self.btn_ok.setStyleSheet("background-color: #0F9D58; color: white; font-weight: bold; padding: 6px;")
        btn_c = QPushButton("Close")
        self.btn_ok.clicked.connect(self._verify_reset)
        btn_c.clicked.connect(self.reject)
        btns.addWidget(self.btn_ok)
        btns.addWidget(btn_c)
        lay.addLayout(btns)

    def _send_otp(self):
        uid = self.ed_uid.text().strip()
        if not uid:
            self.lbl_msg.setText("Enter your User ID first.")
            return
        self.btn_send.setEnabled(False)
        self.lbl_msg.setText("Sending password reset OTP...")
        t = _CloudJsonPostTask("Send Reset OTP", "/api/v1/auth/reset-password/send-otp", {"user_id": uid}, self._on_sent)
        self._bg_tasks.append(t)
        QgsApplication.taskManager().addTask(t)

    def _on_sent(self, ok, data, err):
        if not _is_qgis_obj_alive(self):
            return
        self.btn_send.setEnabled(True)
        self.lbl_msg.setText(data.get("message", "OTP sent.") if ok else f"Error: {err}")

    def _verify_reset(self):
        payload = {"user_id": self.ed_uid.text().strip(), "otp": self.ed_otp.text().strip(), "new_password": self.ed_new_pw.text().strip()}
        self.btn_ok.setEnabled(False)
        self.lbl_msg.setText("Verifying OTP and updating password...")
        t = _CloudJsonPostTask("Verify Reset OTP", "/api/v1/auth/reset-password/verify", payload, self._on_verified)
        self._bg_tasks.append(t)
        QgsApplication.taskManager().addTask(t)

    def _on_verified(self, ok, data, err):
        if not _is_qgis_obj_alive(self):
            return
        self.btn_ok.setEnabled(True)
        if ok:
            self.lbl_msg.setText(data.get("message", "Password updated!"))
            self.accept()
        else:
            self.lbl_msg.setText(f"Reset failed: {err}")


class StartupAuthDialog(QDialog):
    """Startup Login or Register prompt shown only when no saved local credentials exist."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PDN Hydraulic Cloud (IrriPDN) — Welcome")
        self.resize(410, 360)
        self.logged_uid = ""
        self.logged_key = ""
        lay = QVBoxLayout(self)
        lbl = QLabel(
            "<b>Welcome to PDN Hydraulic Cloud — by IrriPDN</b><br>"
            "Log in with your existing account or register a new account. "
            "Your credentials will be saved locally so you won't need to log in every time."
        )
        lbl.setWordWrap(True)
        lay.addWidget(lbl)

        form = QFormLayout()
        self.ed_uid = QLineEdit()
        self.ed_key = QLineEdit()
        self.ed_key.setEchoMode(_QLE_PASSWORD)
        form.addRow("User ID:", self.ed_uid)
        form.addRow("Password / Key:", self.ed_key)
        lay.addLayout(form)

        self.chk_agree = QCheckBox("I agree that network vectors & elevations are sent solely for cloud hydraulic computation and not stored.")
        self.chk_agree.setChecked(True)
        lay.addWidget(self.chk_agree)

        btn_row = QHBoxLayout()
        self.btn_login = QPushButton("Log In & Remember")
        self.btn_login.setStyleSheet("background-color: #0F9D58; color: white; font-weight: bold; padding: 6px;")
        self.btn_reg = QPushButton("Register New Account")
        self.btn_reg.setStyleSheet("background-color: #1565c0; color: white; font-weight: bold; padding: 6px;")
        self.btn_forgot = QPushButton("Forgot Password (OTP)")
        self.btn_forgot.setStyleSheet("color: #c62828; font-size: 10px; padding: 4px;")
        self.btn_forgot.clicked.connect(lambda: PasswordResetDialog(self).exec())
        btn_row.addWidget(self.btn_login)
        btn_row.addWidget(self.btn_reg)
        lay.addLayout(btn_row)
        lay.addWidget(self.btn_forgot)

        self.lbl_err = QLabel("")
        self.lbl_err.setStyleSheet("color: #c62828; font-size: 10px; font-weight: bold;")
        lay.addWidget(self.lbl_err)

        lbl_prem = QLabel(
            "<b>Organization: IrriPDN</b><br>"
            "Contact below to get premium services.<br>"
            "Mob No.: <b>9172577696</b><br>"
            "Primary Email: <b>irripdn@gmail.com</b> | Secondary Email: vaishnavizende06@gmail.com"
        )
        lbl_prem.setWordWrap(True)
        lbl_prem.setTextInteractionFlags(getattr(Qt, "TextSelectableByMouse", getattr(getattr(Qt, "TextInteractionFlag", None), "TextSelectableByMouse", 1)))
        lbl_prem.setStyleSheet(
            "font-size: 9px; color: #263238; background: #eef6ff; "
            "border: 1px solid #bbdefb; border-radius: 4px; padding: 5px;"
        )
        lay.addWidget(lbl_prem)

        self.btn_login.clicked.connect(self._do_login)
        self.btn_reg.clicked.connect(self._do_register)

    def _do_login(self):
        if not self.chk_agree.isChecked():
            self.lbl_err.setText("Please accept the User Agreement to continue.")
            return
        uid = self.ed_uid.text().strip()
        key = self.ed_key.text().strip()
        if not uid or not key:
            self.lbl_err.setText("Please enter both User ID and Password / Key.")
            return
        self.logged_uid = uid
        self.logged_key = key
        self.accept()

    def _do_register(self):
        dlg = UserRegistrationDialog(self)
        if dlg.exec() == getattr(QDialog, "Accepted", 1) and dlg.registered_uid:
            self.logged_uid = dlg.registered_uid
            self.logged_key = dlg.registered_pwd or ""
            self.accept()


USER_AGREEMENT_TEXT = (
    "USER AGREEMENT & CLOUD DATA NOTICE\n\n"
    "1. Hydraulic Solver Scope: This hydraulic solver performs steady-state, demand-driven simulation "
    "of branched pressurized distribution networks, computing demands from the provided duty and Chak area "
    "(or polygon geometry) and pipe head loss using the Modified Hazen-Williams equation.\n\n"
    "2. Cloud Computation & Zero Network Storage: Network vector geometry, endpoint elevations, pipe "
    "diameters, chak areas, and valve settings are transmitted securely over HTTPS solely for cloud "
    "hydraulic computation and are NOT stored, archived, or shared after computation.\n\n"
    "3. Account & Usage Logging: Your User ID, IP address, run timestamp, pipe/chak counts, and "
    "request status are recorded for licensing, security, and quota management.\n\n"
    "4. Plugin Client (main_plugin.py): Copyright © 2026 IrriPDN. This QGIS plugin client is licensed "
    "under GNU GPL v2 or later.\n\n"
    "5. Cloud Service & API (server.py): The cloud computation API, backend algorithms, and user "
    "credentials are proprietary services. Sharing API credentials, automated abuse, or unauthorized "
    "access to the cloud backend is prohibited and may result in account suspension and legal action.\n\n"
    "6. Organization & Premium Services Contact:\n"
    "Organization: IrriPDN\n"
    "Contact below to get premium services.\n"
    "Mob No.: 9172577696\n"
    "Primary Email: irripdn@gmail.com\n"
    "Secondary Email: vaishnavizende06@gmail.com"
)


class UserAgreementDialog(QDialog):
    """Short User Agreement dialog informing users about cloud-only hydraulic computation & terms."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PDN Hydraulic Cloud — User Agreement")
        self.resize(480, 420)
        lay = QVBoxLayout(self)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(USER_AGREEMENT_TEXT)
        lay.addWidget(txt)
        self.chk_agree = QCheckBox("I have read and agree to the User Agreement above.")
        lay.addWidget(self.chk_agree)
        btn_row = QHBoxLayout()
        self.btn_ok = QPushButton("Accept & Continue")
        self.btn_ok.setEnabled(False)
        btn_cancel = QPushButton("Decline")
        self.chk_agree.toggled.connect(self.btn_ok.setEnabled)
        self.btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(self.btn_ok)
        btn_row.addWidget(btn_cancel)
        lay.addLayout(btn_row)


class UserRegistrationDialog(QDialog):
    """User Registration dialog with Email OTP verification and mandatory User Agreement."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PDN Hydraulic Cloud — Register Account")
        self.resize(480, 620)
        self.registered_uid = ""
        self.registered_pwd = None
        self._bg_tasks = []
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.ed_uid = QLineEdit()
        self.ed_pwd = QLineEdit()
        self.ed_pwd.setEchoMode(_QLE_PASSWORD)
        self.ed_org = QLineEdit()
        self.ed_use = QLineEdit()
        self.ed_wa = QLineEdit()
        self.ed_ref = QLineEdit()
        self.ed_ref.setPlaceholderText("Optional: Referrer's User ID")
        self.ed_email = QLineEdit()
        self.ed_otp = QLineEdit()
        self.ed_otp.setPlaceholderText("Enter 6-digit OTP from email")

        email_row = QHBoxLayout()
        email_row.addWidget(self.ed_email, stretch=1)
        self.btn_send_otp = QPushButton("Send OTP")
        self.btn_send_otp.clicked.connect(self._on_send_otp)
        email_row.addWidget(self.btn_send_otp)

        form.addRow("Unique User ID*:", self.ed_uid)
        form.addRow("Password*:", self.ed_pwd)
        form.addRow("Organization:", self.ed_org)
        form.addRow("Use Case:", self.ed_use)
        form.addRow("WhatsApp Number:", self.ed_wa)
        form.addRow("Referred By (User ID):", self.ed_ref)
        form.addRow("Email Address*:", email_row)
        form.addRow("Email OTP*:", self.ed_otp)
        lay.addLayout(form)

        lbl_validity = QLabel(
            "<b>Validity Notice:</b> New account validity is for <b>3 months</b> from the date of registration."
        )
        lbl_validity.setWordWrap(True)
        lbl_validity.setStyleSheet("font-size: 10px; color: #b71c1c; background: #ffebee; padding: 6px; border: 1px solid #ef9a9a; border-radius: 3px;")
        lay.addWidget(lbl_validity)

        lbl_terms_hdr = QLabel("<b>User Agreement &amp; Cloud Data Notice:</b>")
        lbl_terms_hdr.setStyleSheet("font-size: 10px; color: #263238; margin-top: 4px;")
        lay.addWidget(lbl_terms_hdr)

        txt_terms = QTextEdit()
        txt_terms.setReadOnly(True)
        txt_terms.setPlainText(USER_AGREEMENT_TEXT)
        txt_terms.setMinimumHeight(135)
        txt_terms.setStyleSheet("font-size: 10px; color: #37474f; background: #f5f5f5; border: 1px solid #cfd8dc;")
        lay.addWidget(txt_terms)

        self.chk_agree = QCheckBox("I agree to the User Agreement and Cloud Computation terms.")
        lay.addWidget(self.chk_agree)

        self.lbl_msg = QLabel("")
        self.lbl_msg.setWordWrap(True)
        self.lbl_msg.setStyleSheet("font-size: 10px; font-weight: bold; color: #1565c0;")
        lay.addWidget(self.lbl_msg)

        btns = QHBoxLayout()
        self.btn_reg = QPushButton("Verify OTP & Register")
        self.btn_reg.setEnabled(False)
        self.btn_reg.setStyleSheet("background-color: #0F9D58; color: white; font-weight: bold; padding: 6px;")
        btn_close = QPushButton("Close")
        self.chk_agree.toggled.connect(self.btn_reg.setEnabled)
        self.btn_reg.clicked.connect(self._on_register)
        btn_close.clicked.connect(self.reject)
        btns.addWidget(self.btn_reg)
        btns.addWidget(btn_close)
        lay.addLayout(btns)

    def _on_send_otp(self):
        email = self.ed_email.text().strip()
        uid = self.ed_uid.text().strip()
        if "@" not in email:
            self.lbl_msg.setText("Please enter a valid email address.")
            return
        self.btn_send_otp.setEnabled(False)
        self.lbl_msg.setText("Sending verification OTP to email...")
        task = _CloudJsonPostTask("Send Registration OTP", "/api/v1/register/send-otp", {"user_id": uid, "email": email, "device_id": _compute_stable_device_identity()[0]}, self._on_otp_done)
        self._bg_tasks.append(task)
        QgsApplication.taskManager().addTask(task)

    def _on_otp_done(self, ok, data, err):
        if not _is_qgis_obj_alive(self):
            return
        self.btn_send_otp.setEnabled(True)
        self.lbl_msg.setText(data.get("message", "OTP sent!") if ok else f"OTP error: {err}")

    def _on_register(self):
        if not self.chk_agree.isChecked():
            self.lbl_msg.setText("You must accept the User Agreement.")
            return
        payload = {
            "user_id": self.ed_uid.text().strip(),
            "password": self.ed_pwd.text().strip(),
            "organization": self.ed_org.text().strip(),
            "use_case": self.ed_use.text().strip(),
            "whatsapp": self.ed_wa.text().strip(),
            "referred_by": self.ed_ref.text().strip(),
            "email": self.ed_email.text().strip(),
            "otp": self.ed_otp.text().strip(),
            "agreement_accepted": True,
            "device_id": _compute_stable_device_identity()[0],
            "device_info": _compute_stable_device_identity()[1]
        }
        self.btn_reg.setEnabled(False)
        self.lbl_msg.setText("Verifying OTP and creating account...")
        task = _CloudJsonPostTask("Register Account", "/api/v1/register/verify", payload, self._on_reg_done)
        self._bg_tasks.append(task)
        QgsApplication.taskManager().addTask(task)

    def _on_reg_done(self, ok, data, err):
        if not _is_qgis_obj_alive(self):
            return
        self.btn_reg.setEnabled(self.chk_agree.isChecked())
        if ok:
            self.registered_uid = self.ed_uid.text().strip()
            self.registered_pwd = self.ed_pwd.text().strip()
            self.accept()
        else:
            self.lbl_msg.setText(f"Registration failed: {err}")


class ClickInspectLabelMapTool(QgsMapTool):
    """Map tool for Tab 10: Click any Pipe, Junction, Outlet, or Valve to inspect results or edit label."""
    def __init__(self, canvas, dlg):
        super().__init__(canvas)
        self.canvas = canvas
        self.dlg = dlg
        self.setCursor(_QT_CROSS_CURSOR)

    def canvasReleaseEvent(self, event):
        if event.button() != _QT_LEFT_BTN:
            return
        lyr = self.dlg.get_active_pipe_layer()
        if not _is_qgis_obj_alive(lyr) or not lyr.isValid():
            self.dlg.log_error("No active Pipe Alignment layer found.")
            return
        pt_map = self.toMapCoordinates(event.pos())
        proj = QgsProject.instance()
        xf = QgsCoordinateTransform(self.canvas.mapSettings().destinationCrs(), lyr.crs(), proj) if self.canvas.mapSettings().destinationCrs() != lyr.crs() else None
        pt_lyr = xf.transform(pt_map) if xf else pt_map
        tol_map = self.canvas.mapUnitsPerPixel() * 14.0
        if xf is not None:
            pt_map_off = QgsPointXY(pt_map.x() + tol_map, pt_map.y())
            pt_lyr_off = xf.transform(pt_map_off)
            tol = max(math.hypot(pt_lyr_off.x() - pt_lyr.x(), pt_lyr_off.y() - pt_lyr.y()), 1e-6)
        else:
            tol = tol_map
        rect = QgsRectangle(pt_lyr.x() - tol, pt_lyr.y() - tol, pt_lyr.x() + tol, pt_lyr.y() + tol)
        pt_g = QgsGeometry.fromPointXY(pt_lyr)

        best_ft, best_d = None, float("inf")
        for ft in lyr.getFeatures(QgsFeatureRequest().setFilterRect(rect)):
            if not ft.hasGeometry() or ft.geometry().isEmpty():
                continue
            d = ft.geometry().distance(pt_g)
            if d < best_d:
                best_d, best_ft = d, ft
        if best_ft is None or best_d > tol:
            return

        f_names = lyr.fields().names()
        def _v(logical, default="-"):
            nm = self.dlg.resolve_actual_field_name(lyr, logical)
            if nm not in f_names:
                return default
            val = best_ft[nm]
            return default if (val is None or val == NULL or str(val).strip() == "") else val

        g = best_ft.geometry()
        verts = [QgsPointXY(v.x(), v.y()) for v in g.vertices()]
        # 1. Check Valve hit first
        v_type = str(_v("Valve Type", "")).strip()
        if v_type:
            v_ch = self.dlg.safe_float(_v("Valve Chainage (m)", 0.0), 0.0)
            vp = g.interpolate(v_ch)
            if vp and not vp.isEmpty() and vp.distance(pt_g) <= tol * 0.9:
                self.dlg.populate_inspector_for_click("Valve", {
                    "fid": int(best_ft.id()),
                    "editable_label": f"{v_type} on {_v('Label')}",
                    "results": [
                        ("Pipe Label", _v("Label")),
                        ("Valve Type", v_type),
                        ("Valve Setting (m)", _v("Valve Setting (m)")),
                        ("Valve Chainage (m)", _v("Valve Chainage (m)")),
                        ("Valve Loss (m)", _v("Valve Loss (m)")),
                        ("Flow (L/s)", _v("Flow (L/s)")),
                    ]
                })
                return

        # 2. Check Stop/Start Node hit (Junction or Outlet)
        if len(verts) >= 2:
            d_end = math.hypot(verts[-1].x() - pt_lyr.x(), verts[-1].y() - pt_lyr.y())
            d_start = math.hypot(verts[0].x() - pt_lyr.x(), verts[0].y() - pt_lyr.y())
            if d_end <= tol * 0.85 and d_end <= d_start:
                ntype = str(_v("Node_Type", "Junction"))
                if ntype.lower() == "outlet":
                    res = [
                        ("Node_Type", "Outlet"),
                        ("Pressure (m)", _v("Pressure (Stop) (m)")),
                        ("HGL (m)", _v("HGL (Stop) (m)")),
                        ("Elev (m)", _v("Stop Elev (m)")),
                        ("Demand (L/s)", _v("Demand (L/s)")),
                        ("Chak Name", _v("Chak Name")),
                        ("Chak Area (Ha)", _v("Chak Area (Ha)")),
                    ]
                    self.dlg.populate_inspector_for_click("Outlet", {"fid": int(best_ft.id()), "editable_label": _v("Stop Node", ""), "results": res})
                else:
                    res = [
                        ("Node_Type", "Junction"),
                        ("Pressure (m)", _v("Pressure (Stop) (m)")),
                        ("HGL (m)", _v("HGL (Stop) (m)")),
                        ("Elev (m)", _v("Stop Elev (m)")),
                    ]
                    self.dlg.populate_inspector_for_click("Junction", {"fid": int(best_ft.id()), "editable_label": _v("Stop Node", ""), "results": res})
                return
            if d_start <= tol * 0.85:
                sn_str = str(_v("Start Node", ""))
                is_src = sn_str.upper().startswith("SRC")
                if not is_src:
                    src_lyr_chk = self.dlg.cmb_sources.currentLayer() if hasattr(self.dlg, "cmb_sources") else None
                    if _is_qgis_obj_alive(src_lyr_chk):
                        xf_chk = QgsCoordinateTransform(lyr.crs(), src_lyr_chk.crs(), QgsProject.instance()) if lyr.crs() != src_lyr_chk.crs() else None
                        pt_chk = xf_chk.transform(verts[0]) if xf_chk else verts[0]
                        g_chk = QgsGeometry.fromPointXY(pt_chk)
                        for _sf in src_lyr_chk.getFeatures():
                            if _sf.hasGeometry() and not _sf.geometry().isEmpty() and _sf.geometry().distance(g_chk) <= tol:
                                is_src = True
                                break
                res = [
                    ("Node_Type", "Source" if is_src else "Junction"),
                    ("Pressure (m)", _v("Pressure (Start) (m)")),
                    ("HGL (m)", _v("HGL (Start) (m)")),
                    ("Elev (m)", _v("Start Elev (m)")),
                ]
                self.dlg.populate_inspector_for_click(
                    "Source" if is_src else "Junction",
                    {
                        "fid": int(best_ft.id()),
                        "editable_label": sn_str,
                        "start_hgl": self.dlg.safe_float(_v("HGL (Start) (m)", 258.0), 258.0),
                        "start_pt": verts[0],
                        "results": res
                    }
                )
                return

        # 3. Default: Pipe body hit (16 exact result fields)
        pipe_res = [
            ("Start Node", _v("Start Node")),
            ("Stop Node", _v("Stop Node")),
            ("Length (m)", _v("Length (Scaled) (m)")),
            ("Flow (L/s)", _v("Flow (L/s)")),
            ("Dia. (mm)", _v("Diameter (mm)")),
            ("Pipe Spec.", _v("Pipe Spec.")),
            ("Headloss (m)", _v("Headloss (m)")),
            ("HGL (Start) (m)", _v("HGL (Start) (m)")),
            ("HGL (Stop) (m)", _v("HGL (Stop) (m)")),
            ("Press. (Start) (m)", _v("Press. (Start) (m)")),
            ("Press. (Stop) (m)", _v("Press. (Stop) (m)")),
            ("Velocity (m/s)", _v("Velocity (m/s)")),
            ("HL_Grd.(m/km)", _v("HL_Grd.(m/km)")),
            ("Cr", _v("Cr")),
            ("Start Elev (m)", _v("Start Elev (m)")),
            ("Stop Elev (m)", _v("Stop Elev (m)")),
        ]
        self.dlg.populate_inspector_for_click("Pipe", {"fid": int(best_ft.id()), "editable_label": _v("Label", ""), "results": pipe_res})


class CloudPDNHydraulicDockWidget(QDockWidget):
    """Compact Left-Docked QDockWidget hosting CloudPDNHydraulicClientDialog."""
    def __init__(self, parent=None):
        super().__init__("IrriPDN — Hydraulic & Alignment Panel", parent)
        self.setObjectName("PDN_Hydraulic_Alignment_Left_Dock")
        self.setAllowedAreas(_QT_LEFT_DOCK | _QT_RIGHT_DOCK)
        self.setFeatures(
            _DOCK_CLOSABLE |
            _DOCK_MOVABLE |
            _DOCK_FLOATABLE
        )
        self.client_panel = CloudPDNHydraulicClientDialog(self)
        self.client_panel.dock_widget = self
        self.setWidget(self.client_panel)
        self.setMinimumWidth(240)
        self.setMaximumWidth(16777215)
        self.resize(330, 720)

    def closeEvent(self, event):
        try:
            self.client_panel.closeEvent(event)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        super().closeEvent(event)


def launch_pdn_left_dock(iface_obj=None):
    global _ACTIVE_IFACE
    if iface_obj is not None:
        _ACTIVE_IFACE = iface_obj
    ifc = _get_iface()
    main_win = ifc.mainWindow() if ifc is not None else None
    if main_win is not None:
        retired = getattr(ifc, "_pdn_retired_docks", None)
        if not isinstance(retired, list):
            retired = []
            with contextlib.suppress(Exception):
                setattr(ifc, "_pdn_retired_docks", retired)
        for existing in main_win.findChildren(QDockWidget, "PDN_Hydraulic_Alignment_Left_Dock"):
            with contextlib.suppress(Exception):
                existing.hide()
                existing.setObjectName("PDN_Hydraulic_Alignment_Left_Dock_Retired")
                main_win.removeDockWidget(existing)
                retired.append(existing)
                if len(retired) > 5:
                    retired.pop(0)
        dock = CloudPDNHydraulicDockWidget(main_win)
        main_win.addDockWidget(_QT_LEFT_DOCK, dock)
        # Tabify with existing Left dock panels (Layers / Browser) for full vertical height
        try:
            anchor_dock = None
            left_docks = [
                dw for dw in main_win.findChildren(QDockWidget)
                if dw is not dock
                and not dw.isFloating()
                and dw.isVisible()
                and main_win.dockWidgetArea(dw) == _QT_LEFT_DOCK
                and "PDN_Hydraulic_Alignment_Left_Dock" not in (dw.objectName() or "")
            ]
            for pref in ("Layers", "Browser", "Browser2"):
                for dw in left_docks:
                    if dw.objectName() == pref or dw.windowTitle().strip().lower() == pref.lower():
                        anchor_dock = dw
                        break
                if anchor_dock is not None:
                    break
            if anchor_dock is None and left_docks:
                anchor_dock = left_docks[0]
            if anchor_dock is not None:
                main_win.tabifyDockWidget(anchor_dock, dock)
        except Exception as _ex:
            QgsMessageLog.logMessage(str(_ex), LOG_TAG, _MSG_WARN)
        dock.show()
        dock.raise_()
        QTimer.singleShot(0, lambda d=dock: d.raise_() if _is_qgis_obj_alive(d) else None)
        cp = dock.client_panel
        if not cp.txt_user_id.text().strip() or not cp.txt_api_key.text().strip():
            auth_dlg = StartupAuthDialog(main_win)
            if auth_dlg.exec() == getattr(QDialog, "Accepted", 1) and auth_dlg.logged_uid:
                cp.txt_user_id.setText(auth_dlg.logged_uid)
                cp.txt_api_key.setText(auth_dlg.logged_key)
                QSettings("PDNCloud", "HydraulicClient").setValue("agreement_accepted", True)
                cp.save_current_settings()
        return cp
    panel = CloudPDNHydraulicClientDialog()
    panel.show()
    return panel


class PDNHydraulicCloudPlugin:
    """Official QGIS Plugin lifecycle class compatible with QGIS 3.28+ (Qt5) and QGIS 4.x (Qt6)."""
    def __init__(self, iface_obj):
        global _ACTIVE_IFACE
        self.iface = iface_obj
        _ACTIVE_IFACE = iface_obj
        self.action = None
        self.dock = None
        self.menu_name = "&IrriPDN"

    def initGui(self):
        _icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.png")
        if os.path.exists(_icon_path):
            from qgis.PyQt.QtGui import QIcon as _QIcon
            self.action = QAction(_QIcon(_icon_path), "IrriPDN", self.iface.mainWindow())
        else:
            self.action = QAction("IrriPDN", self.iface.mainWindow())
        self.action.setToolTip("Open IrriPDN — Hydraulic & Alignment Panel")
        self.action.triggered.connect(self.run)
        self.iface.addToolBarIcon(self.action)
        _pm = self.iface.pluginMenu() if hasattr(self.iface, "pluginMenu") else None
        if _pm is not None:
            _pm.addAction(self.action)
        else:
            self.iface.addPluginToMenu(self.menu_name, self.action)

    def run(self, checked=False):
        if self.dock is not None and _is_qgis_obj_alive(self.dock):
            self.dock.setVisible(True)
            self.dock.show()
            self.dock.raise_()
            QTimer.singleShot(0, lambda d=self.dock: d.raise_() if _is_qgis_obj_alive(d) else None)
            return
        panel = launch_pdn_left_dock(self.iface)
        self.dock = getattr(panel, "dock_widget", None)

    def unload(self):
        global _ACTIVE_IFACE
        if self.action is not None:
            with contextlib.suppress(Exception):
                _pm = self.iface.pluginMenu() if hasattr(self.iface, "pluginMenu") else None
                if _pm is not None:
                    _pm.removeAction(self.action)
                self.iface.removePluginMenu(self.menu_name, self.action)
            with contextlib.suppress(Exception):
                self.iface.removeToolBarIcon(self.action)
            self.action = None
        if self.dock is not None and _is_qgis_obj_alive(self.dock):
            with contextlib.suppress(Exception):
                if hasattr(self.dock, "client_panel") and self.dock.client_panel is not None:
                    self.dock.client_panel.stop_active_process()
                    self.dock.client_panel.deactivate_all_modifier_tools()
                    self.dock.client_panel.clear_highlight()
                self.dock.close()
                self.iface.mainWindow().removeDockWidget(self.dock)
                self.dock.deleteLater()
            self.dock = None
        retired = getattr(self.iface, "_pdn_retired_docks", None)
        if isinstance(retired, list):
            for rd in retired:
                if _is_qgis_obj_alive(rd):
                    with contextlib.suppress(Exception):
                        rd.close()
                        rd.deleteLater()
            retired.clear()
        with contextlib.suppress(Exception):
            canvas = self.iface.mapCanvas() if self.iface is not None else None
            if canvas is not None:
                _cleanup_items = getattr(canvas, "_pdn_session_items", None)
                if isinstance(_cleanup_items, dict):
                    for _ci in _cleanup_items.values():
                        with contextlib.suppress(Exception):
                            canvas.scene().removeItem(_ci)
                    _cleanup_items.clear()
        _ACTIVE_IFACE = None


def classFactory(iface):
    """Standard QGIS Plugin entry point required by QGIS Plugin Repository."""
    return PDNHydraulicCloudPlugin(iface)


if __name__ in ("__main__", "__console__"):
    from qgis.utils import iface as _console_iface
    _qgis_cloud_dlg = launch_pdn_left_dock(_console_iface)
