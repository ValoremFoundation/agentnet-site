"""Render the dated aggregate report; never infer a product sale or funnel."""
from datetime import date
from decimal import Decimal
from html import escape


def render_baseline(record):
    if record['coverage'] != 'reported_baseline':
        raise ValueError('Review changed commercial evidence coverage')
    stamp = date.fromisoformat(record['as_of'])
    if record['as_of'] != stamp.isoformat():
        raise ValueError('Expected an ISO calendar date')
    count = record['external_fulfilled']
    micros = record['verified_revenue_usd_micros']
    reference = record['reference']
    if count is not None and (type(count) is not int or count < 0):
        raise ValueError('Invalid fulfilled count')
    if micros is not None and type(micros) is not int:
        raise ValueError('Invalid revenue amount')
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError('Missing report provenance')
    count_text = 'Fulfilled count unknown' if count is None else f'{count:,} fulfilled'
    revenue = 'Revenue unknown' if micros is None else f'USD {Decimal(micros)/1000000:,.6f}'
    return (f'<article><small>Commercial data · {stamp}</small><h2>{count_text}</h2>'
            f'<p>Externally funded purchases in the reported baseline</p><b>{revenue}</b>'
            f'<p>Verified revenue in that report. {escape(reference)}</p>'
            '<p>Current conversion, revenue and contribution are unknown; this page does not measure visits, previews or purchases. '
            'Aggregate totals cannot establish a specific document_extract purchase.</p></article>')
