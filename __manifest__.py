# -*- coding: utf-8 -*-
{
    "name": "Elks Newsletter — Care & Share Newsletter Builder",
    "version": "19.0.1.1",
    "category": "Elks Lodge/Communications",
    "summary": "Build and print Grand Lodge-style Care-Share newsletters "
               "with structured sections, officer photos, and PDF output.",
    "description": """
Elks Newsletter Module
=======================

Provides a structured newsletter builder for Elks Lodge communications.
Staff select a month, add reusable content sections (officer messages,
events, charity reports, calendars, ads), attach photos, and generate
a print-ready PDF in the Grand Lodge "Care — Share" newsletter format.

Features
--------
* Monthly newsletter records with volume/issue tracking
* 16+ section types: ER Message, Secretary, Events, Charity, Calendar, etc.
* Officer photo auto-fill from res.partner records
* Drag-and-drop section ordering via sequence field
* Grand Lodge-inspired two-column PDF layout with masthead
* Duplicate-from-previous-month workflow
* Draft → Review → Published → Archived lifecycle
""",
    "author": "Danny Santiago",
    "website": "https://dannysantiago.info",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "elkscontacts",
        "elksfrs",
    ],
    "data": [
        "security/elksnewsletter_groups.xml",
        "security/ir.model.access.csv",
        "report/newsletter_report.xml",
        "views/newsletter_views.xml",
        "views/newsletter_section_views.xml",
        "views/elksnewsletter_menus.xml",
    ],
    "installable": True,
    "application": True,
}
