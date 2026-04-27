from odoo import api, fields, models, _
from odoo.exceptions import UserError


class ElksNewsletter(models.Model):
    _name = 'elks.newsletter'
    _description = 'Elks Lodge Newsletter'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'year desc, month desc, id desc'

    # ── Identity ──────────────────────────────────────────────────
    name = fields.Char(
        string='Name',
        compute='_compute_name',
        store=True,
        readonly=False,
    )
    month = fields.Selection(
        selection=[
            ('01', 'January'), ('02', 'February'), ('03', 'March'),
            ('04', 'April'), ('05', 'May'), ('06', 'June'),
            ('07', 'July'), ('08', 'August'), ('09', 'September'),
            ('10', 'October'), ('11', 'November'), ('12', 'December'),
        ],
        string='Month',
        required=True,
        tracking=True,
    )
    year = fields.Integer(
        string='Year',
        required=True,
        default=lambda self: fields.Date.context_today(self).year,
        tracking=True,
    )
    volume = fields.Integer(string='Volume')
    issue_number = fields.Integer(string='Issue Number')

    # ── Lodge Info ────────────────────────────────────────────────
    lodge_name = fields.Char(
        string='Lodge Name',
        default='Lewiston Elks Lodge',
    )
    lodge_number = fields.Char(
        string='Lodge Number',
        default='896',
    )
    city_state = fields.Char(
        string='City / State',
        default='Lewiston, Idaho',
    )
    website = fields.Char(
        string='Website',
        default='www.lewistonelks896.com',
    )
    phone = fields.Char(
        string='Phone',
        default='(208) 743-5591',
    )
    tagline = fields.Char(
        string='Tagline',
        default='From our Home on the River',
    )

    # ── Branding ──────────────────────────────────────────────────
    logo_primary = fields.Binary(
        string='Primary Logo (Elks USA)',
        help='Main Elks USA logo for the masthead.',
    )
    logo_lodge = fields.Binary(
        string='Lodge Logo',
        help='Local lodge logo / crest.',
    )
    cover_image = fields.Binary(
        string='Cover Image',
        help='Optional header image for the masthead area.',
    )

    # ── Workflow ──────────────────────────────────────────────────
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('review', 'Ready for Review'),
            ('published', 'Published'),
            ('archived', 'Archived'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
    )
    published_date = fields.Date(
        string='Published Date',
        tracking=True,
    )

    # ── Content ───────────────────────────────────────────────────
    section_ids = fields.One2many(
        'elks.newsletter.section',
        'newsletter_id',
        string='Sections',
    )
    section_count = fields.Integer(
        compute='_compute_section_count',
    )
    notes = fields.Html(
        string='Internal Notes',
    )

    # ── Output ────────────────────────────────────────────────────
    pdf_file = fields.Binary(
        string='Generated PDF',
        attachment=True,
    )
    pdf_filename = fields.Char(
        string='PDF Filename',
    )

    # ── Office / Lounge hours (printed on page 1) ─────────────────
    office_hours = fields.Char(
        string='Office Hours',
        default='Tues-Fri 1:00 PM - 4:00 PM',
    )
    lounge_hours = fields.Char(
        string='Lounge Hours',
        default='Tue-Fri 4:30 PM - ?',
    )

    # ── SQL constraint ────────────────────────────────────────────
    _sql_constraints = [
        (
            'month_year_unique',
            'UNIQUE(month, year)',
            'A newsletter already exists for this month and year.',
        ),
    ]

    # ── Computes ──────────────────────────────────────────────────
    @api.depends('month', 'year', 'lodge_name', 'lodge_number')
    def _compute_name(self):
        month_names = dict(self._fields['month'].selection)
        for rec in self:
            if rec.month and rec.year:
                month_label = month_names.get(rec.month, '')
                lodge = rec.lodge_name or 'Elks Lodge'
                num = '#%s' % rec.lodge_number if rec.lodge_number else ''
                rec.name = '%s %s — %s %s Newsletter' % (
                    month_label, rec.year, lodge, num,
                )
            else:
                rec.name = 'New Newsletter'

    @api.depends('section_ids')
    def _compute_section_count(self):
        for rec in self:
            rec.section_count = len(rec.section_ids)

    # ── Workflow actions ──────────────────────────────────────────
    def action_submit_review(self):
        for rec in self:
            if not rec.section_ids:
                raise UserError(_(
                    'Add at least one section before submitting for review.'
                ))
            rec.state = 'review'

    def action_publish(self):
        for rec in self:
            rec.write({
                'state': 'published',
                'published_date': fields.Date.context_today(self),
            })

    def action_archive_newsletter(self):
        for rec in self:
            rec.state = 'archived'

    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'draft'

    # ── Utility actions ───────────────────────────────────────────
    def action_generate_pdf(self):
        """Trigger the PDF report and store the binary result."""
        self.ensure_one()
        report = self.env.ref(
            'elksnewsletter.action_report_newsletter_pdf_download'
        )
        pdf_content, _ = report._render_qweb_pdf(
            report.id, res_ids=[self.id],
        )
        month_names = dict(self._fields['month'].selection)
        filename = 'Newsletter_%s_%s.pdf' % (
            month_names.get(self.month, ''), self.year,
        )
        self.write({
            'pdf_file': __import__('base64').b64encode(pdf_content),
            'pdf_filename': filename,
        })
        return True

    def action_preview_pdf(self):
        """Preview the newsletter report (HTML)."""
        self.ensure_one()
        return self.env.ref(
            'elksnewsletter.action_report_newsletter_pdf'
        ).report_action(self)

    def action_download_pdf(self):
        """Download the newsletter as PDF."""
        self.ensure_one()
        return self.env.ref(
            'elksnewsletter.action_report_newsletter_pdf_download'
        ).report_action(self)

    def action_duplicate_previous(self):
        """Copy all sections from the prior month's newsletter."""
        self.ensure_one()
        # Find previous month
        prev_month = '%02d' % (int(self.month) - 1) if self.month != '01' else '12'
        prev_year = self.year if self.month != '01' else self.year - 1
        previous = self.search([
            ('month', '=', prev_month),
            ('year', '=', prev_year),
        ], limit=1)
        if not previous:
            raise UserError(_(
                'No newsletter found for %s/%s to duplicate from.'
            ) % (prev_month, prev_year))
        for section in previous.section_ids:
            section.copy({'newsletter_id': self.id})
        return True

    # ── Load branding from lodge settings if available ────────────
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        Settings = self.env.get('elks.lodge.settings')
        if Settings is not None:
            settings = Settings.sudo().search([], limit=1)
            if settings:
                for rec in records:
                    vals = {}
                    if not rec.logo_primary and settings.logo_primary:
                        vals['logo_primary'] = settings.logo_primary
                    if not rec.logo_lodge and settings.logo_lodge:
                        vals['logo_lodge'] = settings.logo_lodge
                    if settings.name and not rec.lodge_name:
                        vals['lodge_name'] = settings.name
                    if settings.lodge_number and not rec.lodge_number:
                        vals['lodge_number'] = settings.lodge_number
                    if vals:
                        rec.write(vals)
        return records
