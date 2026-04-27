from odoo import api, fields, models

SECTION_TYPES = [
    ('ger_message', 'Grand Exalted Ruler / Grand Lodge Message'),
    ('er_message', 'Exalted Ruler Message'),
    ('secretary_message', 'Secretary Message'),
    ('officer_message', 'Officer Message'),
    ('event_highlight', 'Event Highlight'),
    ('charity_report', 'Charity Report'),
    ('veterans', 'Veterans'),
    ('youth_programs', 'Youth Programs'),
    ('new_members', 'New Members'),
    ('calendar', 'Calendar'),
    ('lounge_house', 'Lounge / House Committee'),
    ('memorial', 'Memorial / Departed Members'),
    ('photo_feature', 'Photo Feature'),
    ('sidebar_notice', 'Sidebar Notice'),
    ('advertisement', 'Advertisement / Sponsor'),
    ('officer_roster', 'Roll Call of Officers'),
    ('custom', 'Custom Section'),
]

COLUMN_WIDTH = [
    ('full', 'Full Width'),
    ('half', 'Half (1 column)'),
    ('third', 'One-Third'),
    ('two_third', 'Two-Thirds'),
    ('sidebar', 'Sidebar Box'),
]

IMAGE_FIT = [
    ('square', 'Square'),
    ('portrait', 'Portrait'),
    ('landscape', 'Landscape'),
    ('original', 'Original'),
]


class ElksNewsletterSection(models.Model):
    _name = 'elks.newsletter.section'
    _description = 'Newsletter Section'
    _order = 'sequence, id'

    # ── Parent ────────────────────────────────────────────────────
    newsletter_id = fields.Many2one(
        'elks.newsletter',
        string='Newsletter',
        required=True,
        ondelete='cascade',
        index=True,
    )

    # ── Section identity ──────────────────────────────────────────
    section_type = fields.Selection(
        selection=SECTION_TYPES,
        string='Section Type',
        required=True,
        default='custom',
    )
    title = fields.Char(string='Title')
    subtitle = fields.Char(string='Subtitle')
    sequence = fields.Integer(
        string='Sort Order',
        default=10,
    )

    # ── Author / Officer ──────────────────────────────────────────
    author_partner_id = fields.Many2one(
        'res.partner',
        string='Author / Officer',
        help='Select a contact to auto-fill name, role, and photo.',
    )
    author_name = fields.Char(string='Author Name')
    author_role = fields.Char(
        string='Author Role',
        help='e.g. Exalted Ruler, Secretary, Leading Knight',
    )
    author_photo = fields.Binary(
        string='Author Photo',
        help='Auto-filled from the selected contact if available.',
    )
    show_author_photo = fields.Boolean(
        string='Show Author Photo',
        default=True,
    )

    # ── Content ───────────────────────────────────────────────────
    body = fields.Html(
        string='Body Text',
        sanitize_style=True,
    )

    # ── Images ────────────────────────────────────────────────────
    image = fields.Binary(string='Image')
    image_caption = fields.Char(string='Image Caption')
    image_fit = fields.Selection(
        selection=IMAGE_FIT,
        string='Image Fit',
        default='original',
    )

    # ── Layout ────────────────────────────────────────────────────
    column_width = fields.Selection(
        selection=COLUMN_WIDTH,
        string='Column Width',
        default='full',
    )
    page_placement = fields.Integer(
        string='Target Page',
        default=1,
        help='Suggested page number for placement (PDF will flow as needed).',
    )
    show_border = fields.Boolean(
        string='Show Border',
        default=False,
    )
    show_background = fields.Boolean(
        string='Shaded Background',
        default=False,
    )

    # ── Onchange: auto-fill from partner ──────────────────────────
    @api.onchange('author_partner_id')
    def _onchange_author_partner(self):
        partner = self.author_partner_id
        if partner:
            self.author_name = partner.name
            # Try officer photo first, then regular image
            if hasattr(partner, 'x_elks_officer_photo') and partner.x_elks_officer_photo:
                self.author_photo = partner.x_elks_officer_photo
            elif hasattr(partner, 'x_elks_member_photo') and partner.x_elks_member_photo:
                self.author_photo = partner.x_elks_member_photo
            elif partner.image_1920:
                self.author_photo = partner.image_1920
            # Try officer position for role
            if hasattr(partner, 'x_elks_officer_position') and partner.x_elks_officer_position:
                self.author_role = partner.x_elks_officer_position

    @api.onchange('section_type')
    def _onchange_section_type(self):
        """Pre-fill title based on section type."""
        type_titles = {
            'ger_message': 'Message from the Grand Exalted Ruler',
            'er_message': "Exalted Ruler's Message",
            'secretary_message': "Secretary's Message",
            'officer_message': 'Officer Message',
            'event_highlight': 'Event Highlight',
            'charity_report': 'Charity Report',
            'veterans': 'Veterans Programs',
            'youth_programs': 'Youth Programs',
            'new_members': 'New Members',
            'calendar': 'Calendar of Events',
            'lounge_house': 'Lounge & House Committee',
            'memorial': 'In Memoriam',
            'photo_feature': 'Photo Feature',
            'sidebar_notice': 'Notice',
            'advertisement': 'Sponsors',
            'officer_roster': 'Roll Call of Officers',
        }
        if self.section_type and not self.title:
            self.title = type_titles.get(self.section_type, '')
