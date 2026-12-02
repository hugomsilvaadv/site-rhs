"""Lower page (sectors 02–09): Sentinel, available now, and the PAM back-office, in development. EN/ES from one
source; static, no backend.

Every Sentinel claim maps to a screen of the Sentinel demo (the reviewed inventory of its menu); the back-office
section only lists areas that exist in the back-office code, and says they are in development. Each product
image is assets/product/<screen>.webp, imported from the reviewed demo screenshots (tools/capture/import.mjs).
Until that file exists as a real capture (never a registered "Screenshot pending" placeholder), the page leaves
the image out and the section stands on its text and diagrams; rendering again after the import shows it.
"""
import functools
import hashlib
import json
import struct
from html import escape as esc
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
CONTACT = 'sales@rhs-labs.com'
# The owner's WhatsApp Business number (+55 31 99587-1227) and the company page (RHS-076). Plain links: no script,
# no tracking.
WHATSAPP = '5531995871227'
WHATSAPP_DISPLAY = '+55 31 99587-1227'
LINKEDIN = 'https://www.linkedin.com/company/145373465'
# The registered placeholders (tools/capture/placeholders.json): a file that still matches one is never shown.
PLACEHOLDERS = json.loads((ROOT / 'tools/capture/placeholders.json').read_text(encoding='utf-8'))['files']

SHAPES = {
 'brand': '<path d="m12 3-9 17h18Z"/><circle cx="12" cy="3" r="2"/><circle cx="3" cy="20" r="2"/><circle cx="21" cy="20" r="2"/>',
 'core': '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
 'payments': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18M7 15h5"/>',
 'network': '<path d="m12 4-8 15h16ZM12 4v11M4 19l8-4 8 4"/><circle cx="12" cy="4" r="2"/><circle cx="4" cy="19" r="2"/><circle cx="20" cy="19" r="2"/><circle cx="12" cy="15" r="2"/>',
 'fraud': '<path d="m12 3 8 3v6c0 5-8 9-8 9S4 17 4 12V6Z"/><path d="m9 12 2 2 4-4"/>',
 'search': '<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/>',
 'record': '<path d="M6 3h9l4 4v14H6ZM14 3v5h5M9 12h7M9 16h7"/>',
 'check': '<path d="m5 12 5 5L20 6"/>',
 'person': '<circle cx="12" cy="7" r="4"/><path d="M5 21v-3a7 7 0 0 1 14 0v3Z"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20v-1.5a6.5 6.5 0 0 1 13 0V20"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 13.6a6.5 6.5 0 0 1 3.5 5.9V20"/>',
 'layers': '<path d="m2 7 10-5 10 5-10 5ZM3 12l9 5 9-5M3 17l9 5 9-5"/>',
 'settings': '<path d="m9 3-1 3-3 1 1 3-2 2 2 2-1 3 3 1 1 3h6l1-3 3-1-1-3 2-2-2-2 1-3-3-1-1-3Z"/><circle cx="12" cy="12" r="3"/>',
 'arrow': '<path d="M5 19 19 5M5 5h14v14"/>',
 'chart': '<path d="M3 21h18M6 17v-6m6 6V5m6 12v-8"/>',
 'gift': '<rect x="3" y="8" width="18" height="13" rx="2"/><path d="M12 8v13M3 12.5h18M12 8S10.5 3.5 8 4.4 8.6 8 12 8Zm0 0s1.5-4.5 4-3.6S15.4 8 12 8Z"/>',
 'scale': '<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 7a4 4 0 0 0 6 0Zm14 0-3 7a4 4 0 0 0 6 0Z"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
 'key': '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M16 7l3 3M14 9l2 2"/>',
 'api': '<path d="m8 8-5 4 5 4M16 8l5 4-5 4M14 4l-4 16"/>',
 'server': '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
 'id': '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.6-1.6 1.7-2.4 3-2.4s2.4.8 3 2.4M15 10h3M15 13h3"/>',
 'mask': '<path d="M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6 0 10 7 10 7a17 17 0 0 1-3.2 3.9M6.6 6.6A17 17 0 0 0 2 12s4 7 10 7a9.7 9.7 0 0 0 4.4-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
 'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
 'upload': '<path d="M12 16V4M7 9l5-5 5 5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
 'download': '<path d="M12 4v12M7 11l5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
 'gauge': '<path d="M4 18a8 8 0 1 1 16 0M12 18l4-6"/>',
 'eyes': '<path d="m3 12 4 4 7-8M10 16l1 1 10-11"/>',
 'chat': '<path d="M4 5h16v11H9l-5 4Z"/>',
 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9Z"/>',
 'tag': '<path d="M3 12V4h8l10 10-8 8Z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
 'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'sliders': '<path d="M4 6h10M4 12h16M4 18h7"/><circle cx="17" cy="6" r="2"/><circle cx="14" cy="18" r="2"/>',
 'case': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
 'bell': '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4Z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
 'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'flag': '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
 'pulse': '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
 'list': '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
 'chevron': '<path d="m6 9 6 6 6-6"/>',
 'whatsapp': '<path d="M4.5 19.5 5.6 16A8 8 0 1 1 8.2 18.6Z"/><path d="M9.3 8.6c-.3 1.4.4 3.1 1.8 4.4s3 2 4.3 1.7l.6-1.5-1.8-1-1 .8a4.6 4.6 0 0 1-2.5-2.5l.8-1-.9-1.8Z"/>',
 'copy': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
}


def icon(name, cls=''):
 return f'<svg class="rhs-icon {cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{SHAPES[name]}</svg>'


def kicker(n, text):
 return f'<span class="rhs-kicker"><b>{n:02d}</b> {text}</span>'


def intro(n, data, cta=None, cta_text=None):
 head, title, text = data[:3]
 link = f'<a class="btn rhs-cta" href="{cta}">{cta_text or data[3]} {icon("arrow")}</a>' if cta else ''
 return f'<div class="rhs-sector-copy">{kicker(n, head)}<h2>{title}</h2><p>{text}</p>{link}</div>'

def icon(name, cls=''):
 return f'<svg class="rhs-icon {cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{SHAPES[name]}</svg>'


def kicker(n, text):
 return f'<span class="rhs-kicker"><b>{n:02d}</b> {text}</span>'


def status(t, state):
 """Availability chip: Sentinel is available now; the PAM back-office is in development."""
 return f'<span class="rhs-status rhs-status-{state}">{t["status"][state]}</span>'


def intro(n, data, cta=None, cta_text=None, chip=''):
 head, title, text = data[:3]
 link = f'<a class="btn rhs-cta" href="{cta}">{cta_text or data[3]} {icon("arrow")}</a>' if cta else ''
 return f'<div class="rhs-sector-copy">{kicker(n, head)}{chip}<h2>{title}</h2><p>{text}</p>{link}</div>'


# Shared, language-independent structure. Text lives in COPY, aligned by position.
# Since RHS-077 every product image has a phone image below 768 px (a phone capture or a readable crop); Connections
# left the tour for a section of its own.
TOUR = [  # Sentinel areas: tab key, icon, main capture, phone image, icons of the listed screens
 {'key': 'transactions', 'icon': 'payments', 'shot': 'sentinel-transactions', 'phone': 'sentinel-withdrawals-mobile', 'more': '#how', 'screens': ['list', 'record', 'users']},
 {'key': 'alerts', 'icon': 'bell', 'shot': 'sentinel-alerts', 'phone': 'sentinel-alerts-mobile', 'more': None, 'screens': ['bell', 'case', 'pulse']},
 {'key': 'rules', 'icon': 'sliders', 'shot': 'sentinel-rules', 'phone': 'callout-rules-phone', 'more': None, 'screens': ['layers', 'settings', 'chart', 'eyes']},
 {'key': 'customers', 'icon': 'person', 'shot': 'sentinel-customer', 'phone': 'sentinel-customer-mobile', 'more': '#security', 'screens': ['users', 'person', 'search']},
]
FLOW = ['event', 'score', 'recommendation', 'alert', 'review', 'decision']
FLOW_OPTIONAL = ['alert', 'review']  # they depend on the operator's alert triggers and on its team; the decision is always the operator's
HOW_ICONS = ['gauge', 'sliders', 'bell', 'check']  # cards in the order of the flow
# How it works shows the bands of the risk policy (a crop of Rules); the withdrawal detail is a case of "Problems we solve".
HOW_SHOT, HOW_PHONE = 'callout-risk-policy', 'callout-risk-policy-phone'
# Problems we solve (RHS-077): each case, its crop and its phone image, in the order of COPY[...]['problems']['cases'].
PROBLEM_SHOTS = [('callout-multi-account', 'callout-multi-account-phone'), ('callout-pix-payer', 'callout-pix-payer-phone'),
                 ('callout-coordination', None), ('callout-withdrawal', 'callout-withdrawal-phone'),
                 ('callout-alert-queue', 'sentinel-alerts-mobile')]
CONNECTIONS_SHOT, CONNECTIONS_PHONE = 'sentinel-connections', 'callout-connections-phone'
SECURITY_SHOT = 'callout-roles'  # the top of the permission matrix, medium size beside the access points (RHS-078)
MODULE_CARDS = [('fraud', 'fraud', '#platform', 'available'), ('core', 'core', '#back-office', 'development'),
                ('payments', 'payments', '#back-office', 'development'), ('intelligence', 'chart', '#back-office', 'development')]
BACKOFFICE_ICONS = ['users', 'payments', 'scale', 'gift', 'chart', 'settings']
PILOT_ICONS = ['search', 'sliders', 'api', 'users']
PRINCIPLE_ICONS = ['layers', 'sliders', 'fraud']
SHOTS = [spec['shot'] for spec in TOUR] + [HOW_SHOT, SECURITY_SHOT, CONNECTIONS_SHOT] + [shot for shot, _ in PROBLEM_SHOTS]
# Since RHS-075 the customer capture shows an OpenStreetMap map. The credit inside the image is too small to read on
# the page (and the badge covers part of it), so the footer gives it while the page shows that capture.
MAP_SHOT = 'sentinel-customer'

COPY = {
'en': {
 'status': {'available': 'Available', 'development': 'In development'},
 'trust': {'label': 'Sentinel at a glance', 'items': ['Built for regulated betting operators', 'Your team decides', 'Role-based access and activity log', 'Synthetic demo data']},
 'problems': {'head': ['PROBLEMS WE SOLVE', 'What Sentinel helps<br><em>your team catch.</em>', 'Each case shows a real Sentinel screen from the demo, with synthetic data.'],
  'cases': [['One person, many accounts.', 'Sentinel links accounts that share a device, browser, cookie or IP address, or that take turns on the same device, and gives each customer a multi-account verdict with a confidence level.', 'Sentinel: shared browser and device signals of a customer next to the multi-account verdict, Strong signs of MA, with 90% confidence, in synthetic data.'],
            ['The same Pix payer behind several accounts.', 'Connections also links accounts that share the same Pix payer, next to device, device hand-off, browser, cookie and IP address, and groups linked accounts into persons.', 'Sentinel: persons grouped from linked accounts and the link types, Pix payer first, in synthetic data.'],
            ['Linked accounts betting together.', 'For a group of linked accounts, Sentinel rates how coordinated the group is and flags opposite bets across the linked accounts; the customer file shows the bets of the account and its group.', 'Sentinel: group coordination under the multi-account verdict and a label that lists opposite bets across linked accounts, in synthetic data.'],
            ['Risky withdrawals, before you pay them out.', 'Each withdrawal gets a risk score from the rules that fired and a recommendation from your risk policy: approve, verify, send to the manual queue or reject. Sentinel does not block or pay withdrawals; you decide in your own platform.', 'Sentinel: a withdrawal with a risk score of 100 and the note that the operator\'s points limit matched Reject, in synthetic data.'],
            ['A review queue your team can work through.', 'Alerts open on the triggers you set, with a deadline, an assignee and a status. Analysts follow your review steps and can label an outcome as fraud or legitimate, and the activity log records who opened which transaction or customer file.', 'Sentinel: the alert queue with filters by trigger and assignee, amounts, deadlines and status, in synthetic data.']]},
 'connections': {'head': ['CONNECTIONS', 'See the network<br><em>behind an account.</em>', 'The Connections screen draws the links between accounts as a graph, read from left to right.'],
  'bullets': ['Linked accounts grouped into persons, each with a group ID, the number of accounts and the strength of the link.',
              'Links by Pix payer, device, device hand-off, browser, cookie and IP address, filtered by strength and period.',
              'Tools to isolate one person, show what links the accounts and export.'],
  'alt': 'Sentinel: Connections, with linked accounts grouped into persons, with synthetic data.'},
 'tour': {'head': ['SENTINEL', 'From the risk score<br><em>to your team\'s review.</em>', 'Sentinel scores your transactions for risk, shows which accounts share signals, alerts your team to what needs a look and keeps each customer\'s record in one file.'],
  'tablist': 'Sentinel areas', 'screens': 'Screens in this area',
  'tabs': [
   {'label': 'Transactions', 'title': 'See the risk of each transaction.',
    'bullets': ['A risk level and score for each event, with the account, amount, lifetime value and time.',
                'Filters by event type, such as withdrawals, and a column picker for what your team needs to see.',
                'A withdrawal\'s detail shows the rules that fired and Sentinel\'s recommendation.'],
    'screens': [['Transactions', 'Events and their risk'], ['Transaction detail', 'Rules that fired and the recommendation'], ['Customers', 'The account list']],
    'more': 'How a withdrawal is handled', 'alt': 'Sentinel: transaction list with risk levels and scores, with synthetic data.'},
   {'label': 'Alerts', 'title': 'Alerts with review steps you set up.',
    'bullets': ['An alert queue, with alerts such as a withdrawal with a high score.',
                'An alert\'s detail shows the event data and your team\'s review steps.',
                'The alert triggers have their own screen, When to alert.'],
    'screens': [['Alerts', 'The alert queue'], ['Alert detail', 'Event data and review steps'], ['When to alert', 'Alert triggers']],
    'more': '', 'alt': 'Sentinel: alert queue with synthetic alerts.'},
   {'label': 'Rules', 'title': 'Rules with ready-made packages.',
    'bullets': ['Ready-made packages to start from, and basic rules by category, multi-accounting included.',
                'Advanced rules, in categories such as devices, IP addresses and multi-accounting, and a performance view of the rules.',
                'An Approvals screen that shows the changes proposed through the API and who proposed them.'],
    'screens': [['Basic rules', 'Packages and categories'], ['Advanced rules', 'The full rule editor'], ['Performance', 'How the rules perform'], ['Approvals', 'Changes proposed through the API']],
    'more': '', 'alt': 'Sentinel: basic rules, with ready-made packages such as Essential.'},
   {'label': 'Customers', 'title': 'One file for each customer.',
    'bullets': ['The customer record: status, KYC, key dates, balance, lifetime value and country.',
                'A timeline of deposits and withdrawals, the bets, and the history of actions on the account.',
                'Search from any screen with Ctrl+K.'],
    'screens': [['Customers', 'The account list'], ['Customer file', 'Record, timeline, bets and history'], ['Global search', 'Ctrl+K from any screen']],
    'more': 'Access and integration', 'alt': 'Sentinel: the record of a synthetic customer, with status, KYC, balance and lifetime value.'},
  ]},
 'how': {'head': ['HOW IT WORKS', 'Sentinel recommends.<br><em>You decide.</em>', 'Each withdrawal gets a risk score and a recommendation: approve, verify, send to the manual queue or reject. Sentinel does not block or pay withdrawals; you approve or reject them in your own platform. When a withdrawal needs a look, your team reviews it with the rules that fired and can label the outcome.'],
  'flow_title': 'A withdrawal, step by step',
  'flow': {'event': 'Withdrawal', 'score': 'Risk score', 'recommendation': 'Recommen&shy;dation', 'alert': 'Alert', 'review': 'Review', 'decision': 'Your decision'},
  'flow_note': 'Dashed: optional steps.',
  'items': [['Risk score', 'Each event gets a risk level and a score: the sum of the points of the rules that fired, listed on its detail.'],
            ['Your risk policy', 'Your policy turns the score into a recommendation: approve, verify, send to the manual queue or reject.'],
            ['Alerts and review', 'Alert triggers you set open alerts with a deadline; your team follows the review steps you define.'],
            ['Label and verdict', 'Your team can label an outcome as fraud or legitimate, which shows how accurate the rules are; a withdrawal\'s detail also shows the customer\'s multi-account verdict.']],
  'alt': 'Sentinel: the decision bands of a risk policy, from approve to reject, with synthetic data.'},
 'security': {'head': ['ACCESS & INTEGRATION', 'Access by role.<br><em>Activity on record.</em>', 'Your team works through roles built from a permission matrix, and the activity log keeps each person\'s sign-ins and the screens they opened. Integration settings cover API keys, webhooks and field mapping.'],
  'facts_title': 'Security and data handling',
  'facts': ['Roles and permissions: Administrator and Fraud analyst built in, and roles you create from a permission matrix.',
            'An activity log of who did what: sign-ins, screens and customer files opened, list changes and new alert triggers.',
            'Production and Sandbox environments, with API keys you create and revoke and can limit to your IP addresses.',
            'Webhooks to your systems, with a delivery report and a signing secret.',
            'Sign-in controls: sign-out after an idle time and an optional list of allowed IP addresses.',
            'A separate permission to erase personal data, held by administrators by default.',
            'An emergency pause for the SDK: your pages stop sending data to Sentinel in seconds and keep working.'],
  'arch': [['Your platform', 'Sends its transactions'], ['Sentinel', 'Scores, recommends and alerts'], ['Your team', 'Reviews and labels'], ['Webhooks', 'From Sentinel to your systems']], 'arch_title': 'How a transaction travels',
  'alt': 'Sentinel: the permission matrix by role.'},
 'modules': {'head': ['MODULES', 'Sentinel, available.<br><em>The PAM back-office, in development.</em>', 'Fraud, which is Sentinel as described above, is available. Core, Payments and Intelligence make up the PAM back-office, in development.'],
  'cards': [['Fraud', 'Transaction risk, multi-account signals, alerts, rules, recommendations on withdrawals and the activity log.'],
            ['Core', 'Player search, Player 360, KYC, responsible gaming, compliance, engagement and administration.'],
            ['Payments', 'Withdrawal approvals by role and limit, cashier limits, unmatched payments, bulk balance adjustments and the ledger.'],
            ['Intelligence', 'Reports and segments: the balance owed to players, margins, negative balances, blocks and whether scheduled jobs ran.']],
  'link': 'See {name}'},
 'backoffice': {'head': ['THE PAM BACK-OFFICE', 'Player accounts,<br><em>payments and compliance.</em>', 'RHS Labs is building the player account management back-office that completes Sentinel. These areas are in development and not yet available.'],
  'items': [['Player accounts', 'Player search with combinable criteria, bulk blocks and releases, and Player 360: summary, KYC, payments, wallet, risk, limits, games and history.'],
            ['Payments', 'A withdrawal queue with approval limits by role and player category, cashier limits, unmatched payments and bulk balance adjustments.'],
            ['Compliance', 'An audit report with an integrity check, responsible gaming, a KYC queue, data-subject requests and policy versions.'],
            ['Engagement', 'Segments, a VIP portfolio and service tickets.'],
            ['Reports', 'The operator\'s financial summary, margins, negative balances, active blocks, payout times and whether scheduled jobs ran.'],
            ['Administration', 'Staff roles built from granular permissions, approval limits, tags and handling-time targets.']]},
 'pilot': {'head': ['GETTING STARTED', 'From the first call<br><em>to day-to-day review.</em>', 'We set Sentinel up with your team, starting from the risks of your operation and the transactions you want to watch.'],
  'steps': [['Discovery', 'We map your operation, the transactions to score and your team\'s roles.'],
            ['Rules and alerts', 'We choose a starting package, agree with you on the alert triggers and go over your risk policy together.'],
            ['Connection', 'Your platform connects to Sentinel; we set up the API keys, webhooks and field mapping with you.'],
            ['Supported operation', 'Your team reviews with our support, with regular rule reviews.']],
  'cta': 'Discuss a pilot'},
 'about': {'head': ['ABOUT RHS LABS', 'Software for regulated<br>betting operations.', 'RHS Labs builds Sentinel, risk and fraud control for regulated betting operators, and is building its PAM back-office. Both are designed around accountable work: roles, review and a record of the team\'s activity.', 'See how to get started'],
  'principles': [['Real workflows first', 'Screens follow how risk, payments and compliance teams work.'], ['Your decision', 'Sentinel scores and recommends; approving or rejecting a withdrawal stays with you.'], ['Accountable by default', 'Built in: roles and an activity log that records who did what.']],
  'brandline': 'Risk and fraud control <br>for regulated operators.'},
 'contact': {'head': ['GET IN TOUCH', 'See Sentinel with<br>your own use cases.', 'Tell us about your operation and jurisdiction. We will walk you through Sentinel with synthetic data and discuss a pilot.'],
  'sales': 'Talk to our team', 'salessub': 'A walkthrough of Sentinel for your team, with synthetic data.',
  'emailnote': 'The email buttons open your email application with a short template; without one, copy the address. WhatsApp opens a chat with our team. This website sends nothing itself; please do not include player personal data.'},
 'cta': {'demo': 'Request a demo', 'demo_short': 'Request a demo', 'pilot': 'Discuss a pilot', 'opens': '(opens your email application)',
  'mail': {'demo': ['Sentinel demo request', 'I would like a demo of RHS Labs Sentinel.'], 'pilot': ['Sentinel pilot program', 'We would like to discuss a Sentinel pilot.']},
  'fields': ['Company:', 'Jurisdiction(s):', 'Approximate volume (active players or monthly transactions):', 'Modules of interest (Fraud is available; Core, Payments and Intelligence are in development):'],
  'greeting': 'Hello RHS Labs team,', 'privacy': 'Please do not include player personal data in this email.',
  'whatsapp': 'WhatsApp', 'whatsapp_text': 'Hello RHS Labs, I\'d like to learn about Sentinel for my operation.', 'whatsapp_opens': '(opens WhatsApp)',
  'whatsapp_float': 'Talk to RHS Labs on WhatsApp',
  'copy': 'Copy email', 'copied': 'Copied', 'copy_done': 'Email address copied.', 'copy_failed': 'Could not copy. Please select the address.'},
 'faq': {'head': ['FAQ', 'Questions operators<br><em>ask before a pilot.</em>', 'Straight answers about how Sentinel works with your operation.'],
  'items': [['Does Sentinel block withdrawals?', 'No. Sentinel scores each withdrawal and recommends approve, verify, manual queue or reject; your team approves or rejects it in your own platform. Sentinel can also open an alert and notify your systems through webhooks.'],
            ['Is Sentinel set up for Brazil, and for other markets?', 'The demo is set up for Brazil, with Pix and CPF in its rules and search. Sentinel\'s screens are in English and Portuguese, and the currency and time zone are settings. Tell us your jurisdiction and we will go over how Sentinel fits it.'],
            ['How does Sentinel connect to my platform?', 'Your platform sends its events through the API, or through a native endpoint with a field mapping that translates your format on arrival. Sentinel\'s SDK on your pages adds device and browser signals, and webhooks send scores, recommendations, labels and alerts back to your systems. We set it up with you during the pilot.'],
            ['What data does my platform need to send?', 'The events you want scored, such as sign-ups, logins, deposits, withdrawals and bets, with the account, the amount and the other fields your rules use. The field mapping takes them in your own format; device and browser signals come from the SDK on your pages.'],
            ['Where is the data stored, and how is it handled (LGPD)?', 'Inside Sentinel, access depends on each person\'s role, the activity log records who did what, and a separate permission lets administrators erase personal data. Hosting and data-processing details are confirmed with you before any pilot.'],
            ['Can I adjust the rules and my risk policy?', 'The rules, yes: start from a ready-made package (Essential, Balanced or Strict), change each recipe\'s value, level and status, test it on past events, or write your own rules in the full editor. We go over the bands of your risk policy with you during setup.'],
            ['How does a pilot work?', 'We map your operation and the transactions to score, choose a starting package and the alert triggers with you, connect your platform, and then your team works day to day, with regular rule reviews.'],
            ['How much does it cost?', 'On request; scope and terms are confirmed in commercial discussions.']]},
 'footer': {'tagline': 'Risk and fraud control for regulated operators.', 'nav': ['Platform', 'How it works', 'Integration', 'Modules', 'Back-office', 'Pilot', 'Company', 'FAQ'], 'nav_label': 'Footer',
  'notice': {'available': 'Sentinel is available; scope and terms are confirmed in commercial discussions. The PAM back-office is in development.',
             'concept': 'The dashboards at the top of the page are concept illustrations with simulated data, not the current product.',
             'product': 'Product screens show synthetic demo data.',
             'map': 'Map in the customer screen: © OpenStreetMap contributors.'},
  'contact': 'Contact', 'location': 'Brazil', 'privacy_page': 'Privacy policy',
  'privacy': 'Privacy & inquiries', 'privacynote': 'This static website has no inquiry form or analytics tracker. Only your language preference is stored in this browser. Email links open your own email app; the WhatsApp links open WhatsApp, a third-party service run by Meta. Please do not share player personal data through either channel. Organizational and data-handling details are confirmed before any pilot.'},
},
'es': {
 'status': {'available': 'Disponible', 'development': 'En desarrollo'},
 'trust': {'label': 'Sentinel en pocas palabras', 'items': ['Pensado para operadores de apuestas regulados', 'Su equipo decide', 'Acceso por rol y registro de actividad', 'Datos de demostración sintéticos']},
 'problems': {'head': ['PROBLEMAS QUE RESOLVEMOS', 'Lo que Sentinel ayuda<br><em>a su equipo a detectar.</em>', 'Cada caso muestra una pantalla real de Sentinel en la demostración, con datos sintéticos.'],
  'cases': [['Una persona, muchas cuentas.', 'Sentinel vincula las cuentas que comparten dispositivo, navegador, cookie o dirección IP, o que se turnan en el mismo dispositivo, y da a cada cliente un veredicto de multicuenta con un nivel de confianza.', 'Sentinel: señales de navegador y dispositivo compartidos de un cliente junto al veredicto de multicuenta, Strong signs of MA, con 90 % de confianza, con datos sintéticos.'],
            ['El mismo pagador de Pix detrás de varias cuentas.', 'Connections también vincula las cuentas que comparten el mismo pagador de Pix, además de dispositivo, cuentas que se turnan en un mismo dispositivo, navegador, cookie y dirección IP, y agrupa las cuentas vinculadas en personas.', 'Sentinel: personas agrupadas a partir de cuentas vinculadas y los tipos de vínculo, con el pagador de Pix primero, con datos sintéticos.'],
            ['Cuentas vinculadas que apuestan juntas.', 'Para un grupo de cuentas vinculadas, Sentinel mide cuán coordinado está el grupo y señala las apuestas opuestas entre las cuentas vinculadas; la ficha del cliente muestra las apuestas de la cuenta y de su grupo.', 'Sentinel: la coordinación del grupo bajo el veredicto de multicuenta y una etiqueta que señala apuestas opuestas entre cuentas vinculadas, con datos sintéticos.'],
            ['Retiros de riesgo, antes de pagarlos.', 'Cada retiro recibe una puntuación de riesgo de las reglas que se activaron y una recomendación de su política de riesgo: aprobar, verificar, enviar a la cola manual o rechazar. Sentinel no bloquea ni paga retiros; usted decide en su propia plataforma.', 'Sentinel: un retiro con puntuación de riesgo 100 y la nota de que el límite de puntos del operador llegó a Reject, con datos sintéticos.'],
            ['Una cola de revisión que su equipo puede gestionar.', 'Las alertas se abren con los disparadores que usted define, con plazo, responsable y estado. Los analistas siguen sus pasos de revisión y pueden etiquetar un resultado como fraude o legítimo, y el registro de actividad guarda quién abrió qué transacción o ficha de cliente.', 'Sentinel: la cola de alertas con filtros por disparador y responsable, montos, plazos y estado, con datos sintéticos.']]},
 'connections': {'head': ['CONNECTIONS', 'Vea la red<br><em>detrás de una cuenta.</em>', 'La pantalla Connections dibuja los vínculos entre cuentas como un grafo, que se lee de izquierda a derecha.'],
  'bullets': ['Cuentas vinculadas agrupadas en personas, cada una con un identificador de grupo, el número de cuentas y la fuerza del vínculo.',
              'Vínculos por pagador de Pix, dispositivo, cuentas que se turnan en un mismo dispositivo, navegador, cookie y dirección IP, con filtros por fuerza y período.',
              'Herramientas para aislar a una persona, mostrar qué vincula las cuentas y exportar.'],
  'alt': 'Sentinel: Connections, con cuentas vinculadas agrupadas en personas, con datos sintéticos.'},
 'tour': {'head': ['SENTINEL', 'De la puntuación de riesgo<br><em>a la revisión de su equipo.</em>', 'Sentinel puntúa el riesgo de sus transacciones, muestra qué cuentas comparten señales, avisa a su equipo de lo que requiere atención y reúne el registro de cada cliente en una sola ficha.'],
  'tablist': 'Áreas de Sentinel', 'screens': 'Pantallas de esta área',
  'tabs': [
   {'label': 'Transacciones', 'title': 'Vea el riesgo de cada transacción.',
    'bullets': ['Un nivel y una puntuación de riesgo por evento, con la cuenta, el monto, el valor de vida del cliente y la hora.',
                'Filtros por tipo de evento, como los retiros, y un selector de columnas para mostrar lo que su equipo necesita.',
                'El detalle de un retiro muestra las reglas que se activaron y la recomendación de Sentinel.'],
    'screens': [['Transacciones', 'Eventos y su riesgo'], ['Detalle de la transacción', 'Reglas activadas y la recomendación'], ['Clientes', 'La lista de cuentas']],
    'more': 'Cómo se trata un retiro', 'alt': 'Sentinel: lista de transacciones con niveles y puntuaciones de riesgo, con datos sintéticos.'},
   {'label': 'Alertas', 'title': 'Alertas con pasos que usted define.',
    'bullets': ['Una cola de alertas, con alertas como un retiro con una puntuación alta.',
                'El detalle de una alerta muestra los datos del evento y los pasos de revisión de su equipo.',
                'Los disparadores de alertas tienen su propia pantalla, Cuándo alertar.'],
    'screens': [['Alertas', 'La cola de alertas'], ['Detalle de la alerta', 'Datos del evento y pasos de revisión'], ['Cuándo alertar', 'Disparadores de alertas']],
    'more': '', 'alt': 'Sentinel: cola de alertas con alertas sintéticas.'},
   {'label': 'Reglas', 'title': 'Reglas con paquetes listos para usar.',
    'bullets': ['Paquetes listos para usar como punto de partida y reglas básicas por categoría, incluida la de multicuenta.',
                'Reglas avanzadas, en categorías como dispositivos, direcciones IP y multicuenta, y una vista del desempeño de las reglas.',
                'Una pantalla de Aprobaciones que muestra los cambios propuestos a través de la API y quién los propuso.'],
    'screens': [['Reglas básicas', 'Paquetes y categorías'], ['Reglas avanzadas', 'El editor completo de reglas'], ['Desempeño', 'Resultados de las reglas'], ['Aprobaciones', 'Cambios propuestos a través de la API']],
    'more': '', 'alt': 'Sentinel: reglas básicas, con paquetes listos para usar, como Essential.'},
   {'label': 'Clientes', 'title': 'Una ficha para cada cliente.',
    'bullets': ['El registro del cliente: estado, KYC, fechas clave, saldo, valor de vida del cliente y país.',
                'Una línea de tiempo de depósitos y retiros, las apuestas y el historial de acciones en la cuenta.',
                'Busque desde cualquier pantalla con Ctrl+K.'],
    'screens': [['Clientes', 'La lista de cuentas'], ['Ficha del cliente', 'Registro, línea de tiempo, apuestas e historial'], ['Búsqueda global', 'Ctrl+K desde cualquier pantalla']],
    'more': 'Acceso e integración', 'alt': 'Sentinel: el registro de un cliente sintético, con estado, KYC, saldo y valor de vida del cliente.'},
  ]},
 'how': {'head': ['CÓMO FUNCIONA', 'Sentinel recomienda.<br><em>Usted decide.</em>', 'Cada retiro recibe una puntuación de riesgo y una recomendación: aprobar, verificar, enviar a la cola manual o rechazar. Sentinel no bloquea ni paga retiros; usted los aprueba o rechaza en su propia plataforma. Cuando un retiro requiere atención, su equipo lo revisa con las reglas que se activaron y puede etiquetar el resultado.'],
  'flow_title': 'Un retiro, paso a paso',
  'flow': {'event': 'Retiro', 'score': 'Puntuación de riesgo', 'recommendation': 'Recomen&shy;dación', 'alert': 'Alerta', 'review': 'Revisión', 'decision': 'Su decisión'},
  'flow_note': 'Línea discontinua: pasos opcionales.',
  'items': [['Puntuación de riesgo', 'Cada evento recibe un nivel y una puntuación de riesgo: la suma de los puntos de las reglas que se activaron, listadas en su detalle.'],
            ['Su política de riesgo', 'Su política convierte la puntuación en una recomendación: aprobar, verificar, enviar a la cola manual o rechazar.'],
            ['Alertas y revisión', 'Los disparadores que usted define abren alertas con un plazo; su equipo sigue los pasos de revisión que usted define.'],
            ['Etiqueta y veredicto', 'Su equipo puede etiquetar un resultado como fraude o legítimo, lo que muestra cuán precisas son las reglas; el detalle de un retiro muestra también el veredicto de multicuenta del cliente.']],
  'alt': 'Sentinel: los rangos de decisión de una política de riesgo, de aprobar a rechazar, con datos sintéticos.'},
 'security': {'head': ['ACCESO E INTEGRACIÓN', 'Acceso por rol.<br><em>Actividad registrada.</em>', 'Su equipo trabaja con roles formados por una matriz de permisos, y el registro de actividad guarda los inicios de sesión de cada persona y las pantallas que abrió. La configuración de integración incluye claves de API, webhooks y mapeo de campos.'],
  'facts_title': 'Seguridad y tratamiento de datos',
  'facts': ['Roles y permisos: Administrator y Fraud analyst de serie, y los roles que usted crea a partir de una matriz de permisos.',
            'Un registro de actividad de quién hizo qué: inicios de sesión, pantallas y fichas de clientes abiertas, cambios en las listas y nuevos disparadores de alertas.',
            'Entornos Production y Sandbox, con claves de API que usted crea y revoca y que puede limitar a sus direcciones IP.',
            'Webhooks hacia sus sistemas, con un informe de entregas y un secreto de firma.',
            'Controles de acceso: cierre de sesión tras un tiempo de inactividad y una lista opcional de direcciones IP permitidas.',
            'Un permiso aparte para borrar datos personales, que tienen los administradores por defecto.',
            'Una pausa de emergencia del SDK: sus páginas dejan de enviar datos a Sentinel en segundos y siguen funcionando.'],
  'arch': [['Su plataforma', 'Envía sus transacciones'], ['Sentinel', 'Puntúa, recomienda y alerta'], ['Su equipo', 'Revisa y etiqueta'], ['Webhooks', 'Desde Sentinel hacia sus sistemas']], 'arch_title': 'El recorrido de una transacción',
  'alt': 'Sentinel: la matriz de permisos por rol.'},
 'modules': {'head': ['MÓDULOS', 'Sentinel, disponible.<br><em>El back-office PAM, en desarrollo.</em>', 'Fraud, que es Sentinel tal como se describe arriba, está disponible. Core, Payments e Intelligence forman el back-office PAM, en desarrollo.'],
  'cards': [['Fraud', 'Riesgo de las transacciones, señales de multicuenta, alertas, reglas, recomendaciones sobre los retiros y registro de actividad.'],
            ['Core', 'Búsqueda de jugadores, Player 360, KYC, juego responsable, cumplimiento, relación con el jugador y administración.'],
            ['Payments', 'Aprobación de retiros por rol y límite, límites de caja, pagos no conciliados, ajustes en lote y libro de movimientos.'],
            ['Intelligence', 'Informes y segmentos: el saldo adeudado a los jugadores, márgenes, saldos negativos, bloqueos y estado de las tareas programadas.']],
  'link': 'Ver {name}'},
 'backoffice': {'head': ['EL BACK-OFFICE PAM', 'Cuentas de jugadores,<br><em>pagos y cumplimiento.</em>', 'RHS Labs está desarrollando el back-office de gestión de cuentas de jugadores que completa Sentinel. Estas áreas están en desarrollo y todavía no están disponibles.'],
  'items': [['Cuentas de jugadores', 'Búsqueda de jugadores con criterios combinables, bloqueos y desbloqueos masivos, y Player 360: resumen, KYC, pagos, billetera, riesgo, límites, juego e historial.'],
            ['Pagos', 'Una cola de retiros con límites de aprobación por rol y categoría de jugador, límites de caja, pagos no conciliados y ajustes en lote.'],
            ['Cumplimiento', 'Un informe de auditoría con verificación de integridad, juego responsable, una cola KYC, solicitudes de titulares de datos y versiones de políticas.'],
            ['Relación con el jugador', 'Segmentos, una cartera VIP y tickets de atención.'],
            ['Informes', 'El resumen financiero del operador, márgenes, saldos negativos, bloqueos activos, tiempos de pago y estado de las tareas programadas.'],
            ['Administración', 'Roles del equipo formados por permisos granulares, límites de aprobación, etiquetas y objetivos de tiempo de atención.']]},
 'pilot': {'head': ['CÓMO EMPEZAR', 'De la primera llamada<br><em>a la revisión en el día a día.</em>', 'Configuramos Sentinel con su equipo, a partir de los riesgos de su operación y de las transacciones que quiere vigilar.'],
  'steps': [['Descubrimiento', 'Mapeamos su operación, las transacciones que se van a puntuar y los roles de su equipo.'],
            ['Reglas y alertas', 'Elegimos un paquete inicial, acordamos con usted los disparadores de alertas y repasamos juntos su política de riesgo.'],
            ['Conexión', 'Su plataforma se conecta a Sentinel; configuramos con usted las claves de API, los webhooks y el mapeo de campos.'],
            ['Operación acompañada', 'Su equipo revisa con el apoyo del nuestro, con revisiones periódicas de las reglas.']],
  'cta': 'Conversar sobre un piloto'},
 'about': {'head': ['ACERCA DE RHS LABS', 'Software para operaciones<br>de apuestas reguladas.', 'RHS Labs desarrolla Sentinel, control de riesgo y fraude para operadores de apuestas regulados, y está construyendo el back-office PAM. Ambos están diseñados en torno a un trabajo trazable: roles, revisión y un registro de la actividad del equipo.', 'Cómo empezar'],
  'principles': [['Primero, los flujos reales', 'Las pantallas siguen la forma de trabajar de los equipos de riesgo, pagos y cumplimiento.'], ['Su decisión', 'Sentinel puntúa y recomienda; aprobar o rechazar un retiro queda en sus manos.'], ['Trazable por defecto', 'Integrados: roles y un registro de actividad que guarda quién hizo qué.']],
  'brandline': 'Control de riesgo y fraude <br>para operadores regulados.'},
 'contact': {'head': ['CONTACTO', 'Vea Sentinel con<br>sus propios casos de uso.', 'Cuéntenos sobre su operación y su jurisdicción. Le mostraremos Sentinel con datos sintéticos y conversaremos sobre un piloto.'],
  'sales': 'Hable con nuestro equipo', 'salessub': 'Un recorrido por Sentinel para su equipo, con datos sintéticos.',
  'emailnote': 'Los botones de correo abren su aplicación de correo con una breve plantilla; si no tiene una, copie la dirección. WhatsApp abre una conversación con nuestro equipo. Este sitio no envía nada por sí mismo; no incluya datos personales de jugadores.'},
 'cta': {'demo': 'Solicitar una demostración', 'demo_short': 'Solicitar demo', 'pilot': 'Conversar sobre un piloto', 'opens': '(abre su aplicación de correo)',
  'mail': {'demo': ['Solicitud de demostración de Sentinel', 'Me gustaría ver una demostración de RHS Labs Sentinel.'], 'pilot': ['Programa piloto de Sentinel', 'Nos gustaría conversar sobre un piloto de Sentinel.']},
  'fields': ['Empresa:', 'Jurisdicción(es):', 'Volumen aproximado (jugadores activos o transacciones mensuales):', 'Módulos de interés (Fraud está disponible; Core, Payments e Intelligence están en desarrollo):'],
  'greeting': 'Hola, equipo de RHS Labs:', 'privacy': 'Por favor, no incluya datos personales de jugadores en este correo.',
  'whatsapp': 'WhatsApp', 'whatsapp_text': 'Hola, RHS Labs. Me gustaría conocer Sentinel para mi operación.', 'whatsapp_opens': '(abre WhatsApp)',
  'whatsapp_float': 'Hable con RHS Labs por WhatsApp',
  'copy': 'Copiar correo', 'copied': 'Copiado', 'copy_done': 'Dirección de correo copiada.', 'copy_failed': 'No se pudo copiar. Seleccione la dirección.'},
 'faq': {'head': ['PREGUNTAS FRECUENTES', 'Lo que preguntan los operadores<br><em>antes de un piloto.</em>', 'Respuestas directas sobre cómo Sentinel trabaja con su operación.'],
  'items': [['¿Sentinel bloquea los retiros?', 'No. Sentinel puntúa cada retiro y recomienda aprobar, verificar, enviar a la cola manual o rechazar; su equipo lo aprueba o lo rechaza en su propia plataforma. Sentinel también puede abrir una alerta y avisar a sus sistemas por webhooks.'],
            ['¿Sentinel está preparado para Brasil y para otros mercados?', 'La demostración está preparada para Brasil, con Pix y CPF en sus reglas y su búsqueda. Las pantallas de Sentinel están en inglés y portugués, y la moneda y el huso horario son configurables. Cuéntenos su jurisdicción y veremos con usted cómo se adapta Sentinel.'],
            ['¿Cómo se conecta Sentinel a mi plataforma?', 'Su plataforma envía sus eventos por la API o por un endpoint nativo con un mapeo de campos que traduce su formato al llegar. El SDK de Sentinel en sus páginas suma señales de dispositivo y navegador, y los webhooks devuelven puntuaciones, recomendaciones, etiquetas y alertas a sus sistemas. Lo configuramos con usted durante el piloto.'],
            ['¿Qué datos debe enviar mi plataforma?', 'Los eventos que quiere puntuar, como registros, inicios de sesión, depósitos, retiros y apuestas, con la cuenta, el monto y los demás campos que usan sus reglas. El mapeo de campos los recibe en su propio formato; las señales de dispositivo y navegador vienen del SDK en sus páginas.'],
            ['¿Dónde se guardan los datos y cómo se tratan (LGPD)?', 'Dentro de Sentinel, el acceso depende del rol de cada persona, el registro de actividad guarda quién hizo qué y un permiso aparte permite a los administradores borrar datos personales. Los detalles de alojamiento y de tratamiento de datos se confirman con usted antes de cualquier piloto.'],
            ['¿Puedo ajustar las reglas y mi política de riesgo?', 'Las reglas, sí: parta de un paquete listo para usar (Essential, Balanced o Strict), cambie el valor, el nivel y el estado de cada receta, pruébela con eventos pasados o escriba sus propias reglas en el editor completo. Repasamos con usted los rangos de su política de riesgo durante la configuración.'],
            ['¿Cómo funciona un piloto?', 'Mapeamos su operación y las transacciones que se van a puntuar, elegimos con usted un paquete inicial y los disparadores de alertas, conectamos su plataforma y luego su equipo trabaja en el día a día, con revisiones periódicas de las reglas.'],
            ['¿Cuánto cuesta?', 'A consultar; el alcance y las condiciones se confirman en las conversaciones comerciales.']]},
 'footer': {'tagline': 'Control de riesgo y fraude para operadores regulados.', 'nav': ['Plataforma', 'Cómo funciona', 'Integración', 'Módulos', 'Back-office', 'Piloto', 'Empresa', 'Preguntas frecuentes'], 'nav_label': 'Pie de página',
  'notice': {'available': 'Sentinel está disponible; el alcance y las condiciones se confirman en las conversaciones comerciales. El back-office PAM está en desarrollo.',
             'concept': 'Los paneles de la parte superior son ilustraciones conceptuales con datos simulados, no el producto actual.',
             'product': 'Las pantallas del producto muestran datos sintéticos de demostración.',
             'map': 'Mapa de la pantalla del cliente: © colaboradores de OpenStreetMap.'},
  'contact': 'Contacto', 'location': 'Brasil', 'privacy_page': 'Política de privacidad',
  'privacy': 'Privacidad y consultas', 'privacynote': 'Este sitio estático no tiene formularios de consulta ni herramientas de analítica. Solo guarda su preferencia de idioma en este navegador. Los enlaces de correo abren su propia aplicación de correo; los de WhatsApp abren WhatsApp, un servicio de terceros operado por Meta. Por favor, no comparta datos personales de jugadores por ninguno de los dos canales. Los detalles organizativos y de tratamiento de datos se confirman antes de cualquier piloto.'},
},
'pt': {
 'status': {'available': 'Disponível', 'development': 'Em desenvolvimento'},
 'trust': {'label': 'O Sentinel em resumo', 'items': ['Feito para operadoras de apostas reguladas', 'Sua equipe decide', 'Acesso por perfil e registro de atividades', 'Dados sintéticos na demonstração']},
 'problems': {'head': ['PROBLEMAS QUE RESOLVEMOS', 'O que o Sentinel ajuda<br><em>sua equipe a identificar.</em>', 'Cada caso mostra uma tela real do Sentinel na demonstração, com dados sintéticos.'],
  'cases': [['Uma pessoa, várias contas.', 'O Sentinel vincula contas que compartilham dispositivo, navegador, cookie ou endereço IP, ou que se revezam no mesmo dispositivo, e atribui a cada cliente um veredito de multicontas, com grau de confiança.', 'Sentinel: sinais de navegador e de dispositivo compartilhados de um cliente ao lado do veredito de multicontas, Strong signs of MA, com 90% de confiança, em dados sintéticos.'],
            ['O mesmo pagador Pix por trás de várias contas.', 'A tela de vínculos (Connections) também vincula as contas que têm o mesmo pagador Pix, além de dispositivo, revezamento de contas no mesmo dispositivo, navegador, cookie e endereço IP, e agrupa as contas vinculadas por pessoa.', 'Sentinel: pessoas agrupadas a partir de contas vinculadas e os tipos de vínculo, com o pagador Pix em primeiro, em dados sintéticos.'],
            ['Contas vinculadas que apostam juntas.', 'Para um grupo de contas vinculadas, o Sentinel avalia o quanto o grupo age de forma coordenada e sinaliza apostas opostas entre as contas; a ficha do cliente mostra as apostas da conta e do grupo.', 'Sentinel: a coordenação do grupo abaixo do veredito de multicontas e a etiqueta (Label) que lista apostas opostas entre contas vinculadas, em dados sintéticos.'],
            ['Saques de risco, antes de você pagar.', 'Cada saque recebe um score de risco, calculado a partir das regras acionadas, e uma recomendação definida pela sua política de risco: aprovar, verificar, encaminhar para análise manual ou rejeitar. O Sentinel não bloqueia nem paga saques; quem decide é você, na sua própria plataforma.', 'Sentinel: um saque com score de risco 100 e a nota de que o limite de pontos da operadora levou a Reject, em dados sintéticos.'],
            ['Uma fila de análise que sua equipe acompanha.', 'Os alertas são abertos pelos gatilhos que você define, com prazo, responsável e status. Os analistas seguem as etapas de análise que você define e podem classificar um caso como fraude ou legítimo, e o registro de atividades guarda quem abriu cada transação ou ficha de cliente.', 'Sentinel: a fila de alertas com filtros por gatilho e por responsável, valores, prazos e status, em dados sintéticos.']]},
 'connections': {'head': ['VÍNCULOS ENTRE CONTAS', 'Veja a rede<br><em>por trás de uma conta.</em>', 'A tela de vínculos (Connections) desenha as relações entre as contas como um grafo, lido da esquerda para a direita.'],
  'bullets': ['Contas vinculadas agrupadas por pessoa, cada uma com um ID de grupo, o número de contas e a força do vínculo.',
              'Vínculos por pagador Pix, dispositivo, revezamento de contas no mesmo dispositivo, navegador, cookie e endereço IP, filtrados por força e por período.',
              'Ferramentas para isolar uma pessoa, mostrar o que vincula as contas e exportar.'],
  'alt': 'Sentinel: a tela de vínculos (Connections), com contas vinculadas agrupadas por pessoa, em dados sintéticos.'},
 'tour': {'head': ['SENTINEL', 'Do score de risco<br><em>à análise da sua equipe.</em>', 'O Sentinel atribui um score de risco a cada transação, mostra quais contas compartilham sinais, avisa sua equipe do que precisa de atenção e reúne o histórico de cada cliente numa ficha só.'],
  'tablist': 'Áreas do Sentinel', 'screens': 'Telas desta área',
  'tabs': [
   {'label': 'Transações', 'title': 'Veja o risco de cada transação.',
    'bullets': ['Um nível e um score de risco para cada evento, com a conta, o valor, o LTV do cliente e o horário.',
                'Filtros por tipo de evento, como saques, e um seletor de colunas para o que sua equipe precisa ver.',
                'O detalhe de um saque mostra as regras acionadas e a recomendação do Sentinel.'],
    'screens': [['Transações', 'Eventos e o risco de cada um'], ['Detalhe da transação', 'Regras acionadas e a recomendação'], ['Clientes', 'A lista de contas']],
    'more': 'Como um saque é tratado', 'alt': 'Sentinel: lista de transações com níveis e scores de risco, com dados sintéticos.'},
   {'label': 'Alertas', 'title': 'Alertas com as etapas de análise que você define.',
    'bullets': ['Uma fila de alertas, por exemplo de saques com score alto.',
                'O detalhe de um alerta mostra os dados do evento e as etapas de análise da sua equipe.',
                'Os gatilhos de alerta têm uma tela própria, Quando alertar (When to alert).'],
    'screens': [['Alertas', 'A fila de alertas'], ['Detalhe do alerta', 'Dados do evento e etapas de análise'], ['Quando alertar', 'Gatilhos de alerta']],
    'more': '', 'alt': 'Sentinel: fila de alertas com alertas sintéticos.'},
   {'label': 'Regras', 'title': 'Regras com pacotes prontos.',
    'bullets': ['Pacotes prontos para começar e regras básicas por categoria, inclusive de multicontas.',
                'Regras avançadas, em categorias como dispositivos, endereços IP e multicontas, e uma visão do desempenho das regras.',
                'Uma tela de Aprovações (Approvals) que mostra as mudanças propostas pela API e quem as propôs.'],
    'screens': [['Regras básicas', 'Pacotes e categorias'], ['Regras avançadas', 'O editor completo de regras'], ['Desempenho', 'Como as regras se saem'], ['Aprovações', 'Mudanças propostas pela API']],
    'more': '', 'alt': 'Sentinel: regras básicas, com pacotes prontos, como o Essential.'},
   {'label': 'Clientes', 'title': 'Uma ficha para cada cliente.',
    'bullets': ['O cadastro do cliente: status, KYC, datas importantes, saldo, LTV e país.',
                'Uma linha do tempo de depósitos e saques, as apostas e o histórico de ações na conta.',
                'Busca a partir de qualquer tela com Ctrl+K.'],
    'screens': [['Clientes', 'A lista de contas'], ['Ficha do cliente', 'Cadastro, linha do tempo, apostas e histórico'], ['Busca global', 'Ctrl+K em qualquer tela']],
    'more': 'Acesso e integração', 'alt': 'Sentinel: o cadastro de um cliente sintético, com status, KYC, saldo e LTV.'},
  ]},
 'how': {'head': ['COMO FUNCIONA', 'O Sentinel recomenda.<br><em>Você decide.</em>', 'Cada saque recebe um score de risco e uma recomendação: aprovar, verificar, encaminhar para análise manual ou rejeitar. O Sentinel não bloqueia nem paga saques; você aprova ou rejeita na sua própria plataforma. Quando um saque precisa de atenção, sua equipe analisa com as regras acionadas e pode classificar o caso.'],
  'flow_title': 'Um saque, passo a passo',
  'flow': {'event': 'Saque', 'score': 'Score de risco', 'recommendation': 'Recomen&shy;dação', 'alert': 'Alerta', 'review': 'Análise', 'decision': 'Sua decisão'},
  'flow_note': 'Tracejado: etapas opcionais.',
  'items': [['Score de risco', 'Cada evento recebe um nível e um score de risco: a soma dos pontos das regras acionadas, listadas no detalhe.'],
            ['Sua política de risco', 'Sua política transforma o score numa recomendação: aprovar, verificar, encaminhar para análise manual ou rejeitar.'],
            ['Alertas e análise', 'Os gatilhos que você define abrem alertas com prazo; sua equipe segue as etapas de análise que você definir.'],
            ['Classificação e veredito', 'Sua equipe pode classificar um caso como fraude ou legítimo, o que mostra a precisão das regras; o detalhe de um saque também mostra o veredito de multicontas do cliente.']],
  'alt': 'Sentinel: as faixas de decisão de uma política de risco, de aprovar a rejeitar, com dados sintéticos.'},
 'security': {'head': ['ACESSO E INTEGRAÇÃO', 'Acesso por perfil.<br><em>Atividade registrada.</em>', 'Sua equipe trabalha com perfis montados a partir de uma matriz de permissões, e o registro de atividades guarda os acessos de cada pessoa e as telas que ela abriu. As configurações de integração incluem chaves de API, webhooks e mapeamento de campos.'],
  'facts_title': 'Segurança e tratamento de dados',
  'facts': ['Perfis e permissões: os perfis de administrador (Administrator) e de analista de fraude (Fraud analyst) já vêm prontos, e você cria outros a partir de uma matriz de permissões.',
            'Um registro de atividades de quem fez o quê: acessos, telas e fichas de clientes abertas, mudanças nas listas e novos gatilhos de alerta.',
            'Ambientes de produção e de sandbox, com chaves de API que você cria e revoga e pode limitar aos seus endereços IP.',
            'Webhooks para seus sistemas, com relatório de entregas e chave secreta de assinatura.',
            'Controles de acesso: encerramento automático da sessão por inatividade e uma lista opcional de endereços IP permitidos.',
            'Uma permissão específica para eliminar dados pessoais, que por padrão fica com os administradores.',
            'Uma pausa de emergência do SDK: suas páginas param de enviar dados ao Sentinel em segundos e continuam funcionando.'],
  'arch': [['Sua plataforma', 'Envia as transações'], ['Sentinel', 'Avalia, recomenda e alerta'], ['Sua equipe', 'Analisa e classifica'], ['Webhooks', 'Do Sentinel para seus sistemas']], 'arch_title': 'O caminho de uma transação',
  'alt': 'Sentinel: a matriz de permissões por perfil.'},
 'modules': {'head': ['MÓDULOS', 'Sentinel, disponível.<br><em>O back-office PAM, em desenvolvimento.</em>', 'O módulo Fraud, que é o Sentinel descrito acima, está disponível. Core, Payments e Intelligence formam o back-office PAM, em desenvolvimento.'],
  'cards': [['Fraud', 'Risco das transações, sinais de multicontas, alertas, regras, recomendações sobre saques e o registro de atividades.'],
            ['Core', 'Busca de jogadores, Player 360, KYC, jogo responsável, compliance, engajamento e administração.'],
            ['Payments', 'Aprovação de saques por perfil e limite, limites do caixa, pagamentos não conciliados, ajustes de saldo em lote e o livro-razão.'],
            ['Intelligence', 'Relatórios e segmentos: o saldo devido aos jogadores, margens, saldos negativos, bloqueios e a execução das rotinas agendadas.']],
  'link': 'Ver {name}'},
 'backoffice': {'head': ['O BACK-OFFICE PAM', 'Contas de jogadores,<br><em>pagamentos e compliance.</em>', 'A RHS Labs está construindo o back-office de gestão de contas de jogadores (PAM) que completa o Sentinel. Estas áreas estão em desenvolvimento e ainda não estão disponíveis.'],
  'items': [['Contas de jogadores', 'Busca de jogadores com critérios combináveis, bloqueios e liberações em lote, e o Player 360: resumo, KYC, pagamentos, carteira, risco, limites, jogos e histórico.'],
            ['Pagamentos', 'Uma fila de saques com limites de aprovação por perfil e por categoria de jogador, limites do caixa, pagamentos não conciliados e ajustes de saldo em lote.'],
            ['Compliance', 'Um relatório de auditoria com verificação de integridade, jogo responsável, uma fila de KYC, solicitações de titulares de dados e versões de políticas.'],
            ['Engajamento', 'Segmentos, uma carteira VIP e chamados de atendimento.'],
            ['Relatórios', 'O resumo financeiro da operadora, margens, saldos negativos, bloqueios ativos, tempos de pagamento e a execução das rotinas agendadas.'],
            ['Administração', 'Perfis da equipe montados a partir de permissões detalhadas, limites de aprovação, tags e metas de tempo de atendimento.']]},
 'pilot': {'head': ['COMO COMEÇAR', 'Da primeira conversa<br><em>à análise do dia a dia.</em>', 'Configuramos o Sentinel com sua equipe, a partir dos riscos da sua operação e das transações que você quer acompanhar.'],
  'steps': [['Diagnóstico', 'Mapeamos sua operação, as transações a avaliar e os perfis da sua equipe.'],
            ['Regras e alertas', 'Escolhemos um pacote inicial, combinamos com você os gatilhos de alerta e repassamos juntos sua política de risco.'],
            ['Conexão', 'Sua plataforma se conecta ao Sentinel; configuramos com você as chaves de API, os webhooks e o mapeamento de campos.'],
            ['Operação assistida', 'Sua equipe faz as análises com o nosso suporte, e as regras passam por revisões periódicas.']],
  'cta': 'Conversar sobre um piloto'},
 'about': {'head': ['SOBRE A RHS LABS', 'Software para operações<br>de apostas reguladas.', 'A RHS Labs desenvolve o Sentinel, controle de risco e fraude para operadoras de apostas reguladas, e está construindo o back-office PAM. Os dois são pensados para um trabalho rastreável: perfis, análise e registro da atividade da equipe.', 'Veja como começar'],
  'principles': [['Primeiro, o trabalho real', 'As telas seguem o jeito de trabalhar das equipes de risco, pagamentos e compliance.'], ['A decisão é sua', 'O Sentinel avalia e recomenda; aprovar ou rejeitar um saque continua com você.'], ['Rastreável por padrão', 'Já vem com perfis e um registro de atividades que guarda quem fez o quê.']],
  'brandline': 'Controle de risco e fraude <br>para operadoras reguladas.'},
 'contact': {'head': ['FALE CONOSCO', 'Veja o Sentinel aplicado<br>aos casos da sua operação.', 'Conte como é sua operação e em que mercados atua. Apresentamos o Sentinel com dados sintéticos e conversamos sobre um piloto.'],
  'sales': 'Fale com a nossa equipe', 'salessub': 'Uma apresentação do Sentinel para sua equipe, com dados sintéticos.',
  'emailnote': 'Os botões de e-mail abrem seu aplicativo de e-mail com um modelo curto; se preferir, copie o endereço. O WhatsApp abre uma conversa com a nossa equipe. O site não envia nenhuma mensagem por conta própria; não inclua dados pessoais de jogadores.'},
 'cta': {'demo': 'Solicitar uma demonstração', 'demo_short': 'Solicitar demo', 'pilot': 'Conversar sobre um piloto', 'opens': '(abre seu aplicativo de e-mail)',
  'mail': {'demo': ['Pedido de demonstração do Sentinel', 'Gostaria de uma demonstração do Sentinel da RHS Labs.'], 'pilot': ['Programa piloto do Sentinel', 'Gostaríamos de conversar sobre um piloto do Sentinel.']},
  'fields': ['Empresa:', 'Mercado(s) em que opera:', 'Volume aproximado (jogadores ativos ou transações por mês):', 'Módulos de interesse (Fraud está disponível; Core, Payments e Intelligence estão em desenvolvimento):'],
  'greeting': 'Olá, equipe da RHS Labs,', 'privacy': 'Por favor, não inclua dados pessoais de jogadores neste e-mail.',
  'whatsapp': 'WhatsApp', 'whatsapp_text': 'Olá, RHS Labs. Gostaria de conhecer o Sentinel para a minha operação.', 'whatsapp_opens': '(abre o WhatsApp)',
  'whatsapp_float': 'Fale com a RHS Labs no WhatsApp',
  'copy': 'Copiar e-mail', 'copied': 'Copiado', 'copy_done': 'Endereço de e-mail copiado.', 'copy_failed': 'Não foi possível copiar. Selecione o endereço.'},
 'faq': {'head': ['PERGUNTAS FREQUENTES', 'O que as operadoras<br><em>perguntam antes de um piloto.</em>', 'Respostas diretas sobre como o Sentinel funciona com sua operação.'],
  'items': [['O Sentinel bloqueia saques?', 'Não. O Sentinel atribui um score a cada saque e recomenda aprovar, verificar, encaminhar para análise manual ou rejeitar; sua equipe aprova ou rejeita na sua própria plataforma. O Sentinel também pode abrir um alerta e avisar seus sistemas por webhooks.'],
            ['O Sentinel está preparado para o Brasil e para outros mercados?', 'A demonstração está preparada para o Brasil, com Pix e CPF nas regras e na busca. As telas do Sentinel estão em inglês e em português, e a moeda e o fuso horário são configuráveis. Conte qual é sua jurisdição e vemos com você como o Sentinel se aplica.'],
            ['Como o Sentinel se conecta à minha plataforma?', 'Sua plataforma envia os eventos pela API, ou por um endpoint que recebe os dados no seu próprio formato, com um mapeamento de campos que os converte na chegada. O SDK do Sentinel nas suas páginas acrescenta sinais de dispositivo e de navegador, e os webhooks devolvem scores, recomendações, classificações e alertas aos seus sistemas. Fazemos essa configuração com você durante o piloto.'],
            ['Quais dados a minha plataforma precisa enviar?', 'Os eventos que você quer avaliar, como cadastros, logins, depósitos, saques e apostas, com a conta, o valor e os demais campos que suas regras usam. O mapeamento de campos recebe os dados no seu próprio formato; os sinais de dispositivo e de navegador vêm do SDK nas suas páginas.'],
            ['Onde os dados ficam guardados e como são tratados (LGPD)?', 'Dentro do Sentinel, o acesso depende do perfil de cada pessoa, o registro de atividades guarda quem fez o quê e uma permissão específica permite aos administradores eliminar dados pessoais. Os detalhes de hospedagem e de tratamento de dados são confirmados com você antes de qualquer piloto.'],
            ['Posso ajustar as regras e a minha política de risco?', 'As regras, sim: comece por um pacote pronto (Essential, Balanced ou Strict), mude o valor, o nível e o status de cada regra do pacote, teste em eventos passados ou escreva suas próprias regras no editor completo. Repassamos com você as faixas da sua política de risco durante a configuração.'],
            ['Como funciona um piloto?', 'Mapeamos sua operação e as transações a avaliar, escolhemos com você um pacote inicial e os gatilhos de alerta, conectamos sua plataforma e, a partir daí, sua equipe trabalha no dia a dia, com revisões periódicas das regras.'],
            ['Quanto custa?', 'Sob consulta; escopo e condições são confirmados na negociação comercial.']]},
 'footer': {'tagline': 'Controle de risco e fraude para operadoras reguladas.', 'nav': ['Plataforma', 'Como funciona', 'Integração', 'Módulos', 'Back-office', 'Piloto', 'Empresa', 'Perguntas frequentes'], 'nav_label': 'Rodapé',
  'notice': {'available': 'O Sentinel está disponível; escopo e condições são confirmados na negociação comercial. O back-office PAM está em desenvolvimento.',
             'concept': 'Os painéis no topo da página são ilustrações conceituais com dados simulados, não o produto atual.',
             'product': 'As telas do produto mostram dados sintéticos da demonstração.',
             'map': 'Mapa na tela do cliente: © colaboradores do OpenStreetMap.'},
  'contact': 'Contato', 'location': 'Brasil', 'privacy_page': 'Política de privacidade',
  'privacy': 'Privacidade e contatos', 'privacynote': 'Este site não tem formulário de contato nem ferramenta de analytics (rastreamento de visitas). Só a sua preferência de idioma fica guardada neste navegador. Os links de e-mail abrem seu próprio aplicativo de e-mail; os de WhatsApp abrem o WhatsApp, um serviço de terceiros operado pela Meta. Por favor, não compartilhe dados pessoais de jogadores por nenhum dos dois canais. Os detalhes organizacionais e de tratamento de dados são confirmados antes de qualquer piloto.'},
},
}
FOOTER_LINKS = ['#platform', '#how', '#security', '#modules', '#back-office', '#pilot', '#company', '#faq']


def check_structure():
 """The language-independent lists and every language's copy line up item by item (zip would hide a gap)."""
 pairs = lambda c: [(TOUR, c['tour']['tabs']), (PROBLEM_SHOTS, c['problems']['cases']), (HOW_ICONS, c['how']['items']),
                    (MODULE_CARDS, c['modules']['cards']), (BACKOFFICE_ICONS, c['backoffice']['items']),
                    (PILOT_ICONS, c['pilot']['steps']), (PRINCIPLE_ICONS, c['about']['principles']), (FOOTER_LINKS, c['footer']['nav'])]
 for code, c in COPY.items():
  for spec, copy in pairs(c):
   if len(spec) != len(copy):
    raise ValueError(f'{code}: {len(copy)} copy items for {len(spec)} structure items')
  for spec, tab in zip(TOUR, c['tour']['tabs']):
   if len(spec['screens']) != len(tab['screens']) or bool(spec['more']) != bool(tab['more']):
    raise ValueError(f'{code}: tour area {spec["key"]} does not match its structure')
  if sorted(c['how']['flow']) != sorted(FLOW):
   raise ValueError(f'{code}: flow steps do not match')


DESKTOP_FILE = (3200, 2000)  # 1600×1000 CSS px at 2×: placeholder and capture share it
PHONE_FILE = (780, 1688)     # 390×844 at 2×


def mailto(lang, kind):
 """Pre-filled e-mail (subject and a short template); no form, no backend. Line breaks are CRLF (RFC 6068)."""
 c = COPY[lang]['cta']
 subject, opening = c['mail'][kind]
 body = '\r\n'.join([c['greeting'], '', opening, '', *c['fields'], '', c['privacy']])
 return f'mailto:{CONTACT}?subject={quote(subject, safe="")}&body={quote(body, safe="")}'


def cta_link(lang, kind, cls='btn rhs-cta', arrow=True):
 c = COPY[lang]['cta']
 return f'<a class="{cls}" href="{esc(mailto(lang, kind))}" data-cta="{kind}">{c[kind]}<span class="rhs-sr"> {c["opens"]}</span>{" " + icon("arrow") if arrow else ""}</a>'


def whatsapp_href(lang):
 """WhatsApp click-to-chat with a greeting in the page's language: a plain link, no script, no tracking (RHS-076)."""
 return f'https://wa.me/{WHATSAPP}?text={quote(COPY[lang]["cta"]["whatsapp_text"], safe="")}'


def whatsapp_link(lang, cls='btn rhs-cta rhs-cta-alt rhs-cta-whatsapp'):
 c = COPY[lang]['cta']
 return f'<a class="{cls}" href="{esc(whatsapp_href(lang))}" target="_blank" rel="noopener noreferrer" data-cta="whatsapp">{icon("whatsapp")}{c["whatsapp"]}<span class="rhs-sr"> {c["whatsapp_opens"]}</span></a>'


def copy_button(lang):
 """Fallback for visitors without an email app: copies the address. site.js shows it (it needs the clipboard)."""
 c = COPY[lang]['cta']
 return f'<button type="button" class="rhs-copy" data-copy="{CONTACT}" data-label="{esc(c["copy"])}" data-done="{esc(c["copied"])}" hidden>{icon("copy")}<span>{c["copy"]}</span></button>'


def product_src(name):
 return f'/assets/product/{name}.webp'


def captured(name):
 """True once assets/product/<name>.webp is a real capture, no longer the registered placeholder."""
 rel = f'assets/product/{name}.webp'
 path = ROOT / rel
 return path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() != PLACEHOLDERS.get(rel)


DERIVED_FILE = ROOT / 'tools/capture/derived.json'  # smaller copies and readable crops (tools/capture/derive.mjs, RHS-077)
DERIVED = json.loads(DERIVED_FILE.read_text(encoding='utf-8'))['files'] if DERIVED_FILE.exists() else {}
# Layout widths for `sizes`: below 768 px every image spans the column (16 px gutters).
PHONE_SIZES = 'calc(100vw - 32px)'
TOUR_SIZES = '(max-width: 767px) calc(100vw - 32px), (max-width: 1100px) 90vw, 740px'
WIDE_SIZES = '(max-width: 767px) calc(100vw - 32px), (max-width: 1280px) 92vw, 1180px'
CASE_SIZES = '(max-width: 767px) calc(100vw - 32px), (max-width: 1100px) 60vw, 660px'
ROLES_SIZES = '(max-width: 900px) 92vw, 680px'


def webp_size(path):
 """Width and height of a WebP file from its RIFF header (VP8X, VP8L or VP8), without decoding it."""
 head = path.read_bytes()[:30]
 chunk = head[12:16]
 if chunk == b'VP8X':
  return 1 + int.from_bytes(head[24:27], 'little'), 1 + int.from_bytes(head[27:30], 'little')
 if chunk == b'VP8L':
  bits = struct.unpack('<I', head[21:25])[0]
  return 1 + (bits & 0x3fff), 1 + ((bits >> 14) & 0x3fff)
 return struct.unpack('<H', head[26:28])[0] & 0x3fff, struct.unpack('<H', head[28:30])[0] & 0x3fff


@functools.lru_cache(maxsize=None)
def file_hash(rel):
 return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def fresh(info):
 """A derived image counts only while its capture is real and unchanged since the derivation; after a new import
 the page leaves it out until tools/capture/derive.mjs runs again (tests/product-images.cjs fails meanwhile)."""
 source = info['source']
 return (ROOT / source).exists() and captured(Path(source).stem) and file_hash(source) == info['sourceSha256']


def sources(name):
 """(url, width, height) of every size of a capture or a crop, smallest first: its derived copies and, for a
 capture that is not a placeholder, the file itself."""
 found = []
 for rel, info in DERIVED.items():
  stem = rel.rsplit('/', 1)[-1][:-len('.webp')]
  base, _, width = stem.rpartition('-')
  if base == name and width.isdigit() and fresh(info):
   found.append(('/' + rel, info['width'], info['height']))
 if name.startswith('sentinel-') and captured(name):
  found.append((product_src(name), *webp_size(ROOT / f'assets/product/{name}.webp')))
 return sorted(found, key=lambda item: item[1])


def picture(name, alt, sizes, phone=None, lazy=True):
 """A capture or a crop with every size in srcset. Below 768 px the phone image (a phone capture or a readable
 crop) takes its place; an image without one is hidden on phones (site.css, .rhs-no-phone), never shown unreadable."""
 main = sources(name)
 srcset = lambda items: ', '.join(f'{url} {width}w' for url, width, _ in items)
 largest = main[-1]
 fallback = next((item for item in main if item[1] >= 1200), largest)
 source = ''
 if phone and sources(phone):
  small = sources(phone)
  source = f'<source media="(max-width: 767px)" srcset="{srcset(small)}" sizes="{PHONE_SIZES}" width="{small[-1][1]}" height="{small[-1][2]}">'
 loading = ' loading="lazy"' if lazy else ''
 return f'<picture>{source}<img src="{fallback[0]}" srcset="{srcset(main)}" sizes="{sizes}" width="{largest[1]}" height="{largest[2]}" alt="{esc(alt)}"{loading} decoding="async"></picture>'


def callout(name, phone, alt, sizes=CASE_SIZES, phone_hidden=False):
 """A readable crop at most at its own size (2× pixels shown at 1×), and its phone crop below 768 px; a crop with
 no readable phone version is left out on phones (phone_hidden)."""
 width = sources(name)[-1][1] // 2
 phone_width = (sources(phone)[-1][1] // 2) if phone and sources(phone) else width
 cls = ' rhs-no-phone' if phone_hidden else ''
 return f'<figure class="rhs-callout{cls}" style="--w:{width}px;--pw:{round(phone_width * 1.25)}px">{picture(name, alt, sizes, phone=phone)}</figure>'


def frame(inner, cls='', phone=None):
 """The product frame. With a phone crop (not a phone capture), phones show the crop at most a little above its
 own size, so its text stays readable (--pw)."""
 style = ''
 if phone and phone.startswith('callout-') and sources(phone):
  cls += ' rhs-frame-crop'
  style = f' style="--pw:{round(sources(phone)[-1][1] / 2 * 1.25)}px"'
 return f'<figure class="rhs-frame {cls}"{style}><div class="rhs-frame-bar" aria-hidden="true"><i></i><i></i><i></i><span>RHS Labs <em>/ Sentinel</em></span></div><div class="rhs-frame-shot">{inner}</div></figure>'

def problems(t, n):
 """Problems we solve (RHS-077): each case, a sentence on how Sentinel helps and the crop that shows it."""
 c = t['problems']
 cases = []
 for i, ((shot, phone), (title, text, alt)) in enumerate(zip(PROBLEM_SHOTS, c['cases'])):
  figure = callout(shot, phone, alt) if sources(shot) else ''
  cases.append(f'<li class="rhs-case"><div class="rhs-case-copy"><span class="rhs-case-number" aria-hidden="true">{i + 1:02d}</span><h3>{title}</h3><p>{text}</p></div>{figure}</li>')
 return f'''<section id="problems" class="rhs-sector rhs-problems" data-sector="{n}" data-status="available"><div class="wrap"><div class="rhs-section-heading">{intro(n, c['head'])}</div><ol class="rhs-cases">{''.join(cases)}</ol></div></section>'''


def connections(t, n):
 """Connections, the screen with the most impact, on its own (RHS-077): the graph, wide, and three points."""
 c = t['connections']
 bullets = ''.join(f'<li>{icon("check")}<span>{b}</span></li>' for b in c['bullets'])
 shot = f'<div class="rhs-wide-shot">{frame(picture(CONNECTIONS_SHOT, c["alt"], WIDE_SIZES, phone=CONNECTIONS_PHONE), "rhs-frame-phone", CONNECTIONS_PHONE)}</div>' if captured(CONNECTIONS_SHOT) else ''
 return f'''<section id="connections" class="rhs-sector rhs-connections" data-sector="{n}" data-status="available"><span id="tour-connections" class="rhs-anchor"></span><div class="wrap"><div class="rhs-split"><div class="rhs-sector-copy">{kicker(n, c['head'][0])}<h2>{c['head'][1]}</h2><p>{c['head'][2]}</p></div><ul class="rhs-ticks rhs-connections-points">{bullets}</ul></div>{shot}</div></section>'''


def faq(t, n):
 """FAQ (RHS-077): an accordion that site.js closes; without the script every answer stays open."""
 c = t['faq']
 items = ''.join(f'<div class="rhs-faq-item"><h3><button type="button" class="rhs-faq-q" id="faq-q-{i}" aria-controls="faq-a-{i}" aria-expanded="true"><span>{q}</span>{icon("chevron")}</button></h3><div class="rhs-faq-a" id="faq-a-{i}" role="region" aria-labelledby="faq-q-{i}"><p>{a}</p></div></div>' for i, (q, a) in enumerate(c['items'], 1))
 return f'''<section id="faq" class="rhs-sector rhs-faq" data-sector="{n}"><div class="wrap rhs-split">{intro(n, c['head'])}<div class="rhs-faq-list">{items}</div></div></section>'''


def faq_jsonld(lang):
 """The same questions and answers as structured data (schema.org FAQPage)."""
 items = COPY[lang]['faq']['items']
 data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}
 return json.dumps(data, ensure_ascii=False).replace('</', '<\\/')


def tour(t, n):
 c = t['tour']
 tabs, panels = [], []
 for i, (spec, copy) in enumerate(zip(TOUR, c['tabs'])):
  key, on = spec['key'], i == 0
  tabs.append(f'<button type="button" role="tab" class="rhs-tour-tab" id="tour-tab-{key}" aria-controls="tour-{key}" aria-selected="{str(on).lower()}" tabindex="{0 if on else -1}">{icon(spec["icon"])}<span>{copy["label"]}</span></button>')
  bullets = ''.join(f'<li>{icon("check")}<span>{b}</span></li>' for b in copy['bullets'])
  more = f'<a class="rhs-more" href="{spec["more"]}">{copy["more"]} {icon("arrow")}</a>' if spec['more'] else ''
  screens = ''.join(f'<li>{icon(ic)}<b>{name}</b><small>{desc}</small></li>' for ic, (name, desc) in zip(spec['screens'], copy['screens']))
  phone = spec['phone'] if spec['phone'] and sources(spec['phone']) else None
  shot = frame(picture(spec['shot'], copy['alt'], TOUR_SIZES, phone=phone), ('rhs-frame-phone' if phone else 'rhs-no-phone'), phone) if captured(spec['shot']) else ''
  visual = shot + f'<div class="rhs-screens"><p class="rhs-screens-title" id="tour-screens-{key}">{c["screens"]}</p><ul aria-labelledby="tour-screens-{key}">{screens}</ul></div>'
  hidden = '' if on else ' hidden'
  panels.append(f'<div class="rhs-tour-panel" role="tabpanel" id="tour-{key}" aria-labelledby="tour-tab-{key}" tabindex="0"{hidden}><div class="rhs-tour-copy"><h3>{copy["title"]}</h3><ul class="rhs-ticks">{bullets}</ul>{more}</div><div class="rhs-tour-visual">{visual}</div></div>')
 return f'''<section id="platform" class="rhs-sector rhs-tour-sector" data-sector="{n}" data-status="available"><div class="wrap"><div class="rhs-section-heading">{intro(n, c['head'], chip=status(t, 'available'))}</div><div class="rhs-tour" data-tour><div class="rhs-tour-tabs" role="tablist" aria-label="{esc(c['tablist'])}">{''.join(tabs)}</div>{''.join(panels)}</div></div></section>'''


def how(t, n):
 c = t['how']
 steps = ''.join(f'<li class="rhs-flow-step{" rhs-flow-optional" if key in FLOW_OPTIONAL else ""}"><span>{c["flow"][key]}</span></li>' for key in FLOW)
 flow = f'<figure class="rhs-flow"><figcaption><b>{c["flow_title"]}</b></figcaption><ol class="rhs-flow-steps">{steps}</ol><p class="rhs-flow-note">{c["flow_note"]}</p></figure>'
 items = ''.join(f'<li><span class="rhs-mini-icon">{icon(ic)}</span><div><h3>{title}</h3><p>{text}</p></div></li>' for ic, (title, text) in zip(HOW_ICONS, c['items']))
 shot = f'<div class="rhs-wide-shot rhs-policy-shot">{callout(HOW_SHOT, HOW_PHONE, c["alt"], WIDE_SIZES)}</div>' if sources(HOW_SHOT) else ''
 return f'''<section id="how" class="rhs-sector rhs-payments-sector rhs-how" data-sector="{n}" data-status="available"><span id="payments" class="rhs-anchor"></span><div class="wrap"><div class="rhs-split">{intro(n, c['head'])}{flow}</div><ul class="rhs-capabilities">{items}</ul>{shot}</div></section>'''


def security(t, n):
 """Access and integration: the path of a transaction, the role matrix and the security facts the demo shows
 (RHS-079). Hosting, data location and encryption are not described: the demo does not show them."""
 c = t['security']
 facts = ''.join(f'<li>{icon("check")}<span>{fact}</span></li>' for fact in c['facts'])
 platform, sentinel, team, hooks = c['arch']
 arch = f'<figure class="rhs-arch"><figcaption>{c["arch_title"]}</figcaption><ol><li><b>{platform[0]}</b><small>{platform[1]}</small></li><li><b>{sentinel[0]}</b><small>{sentinel[1]}</small></li><li><b>{team[0]}</b><small>{team[1]}</small></li></ol><p class="rhs-arch-idp rhs-arch-out"><b>{hooks[0]}</b><small>{hooks[1]}</small></p></figure>'
 shot = callout(SECURITY_SHOT, None, c['alt'], ROLES_SIZES, phone_hidden=True) if sources(SECURITY_SHOT) else ''
 return f'''<section id="security" class="rhs-sector rhs-security" data-sector="{n}" data-status="available"><div class="wrap"><div class="rhs-split">{intro(n, c['head'])}<div class="rhs-security-visual">{arch}</div></div><div class="rhs-security-row">{shot}<div class="rhs-security-facts"><h3>{c['facts_title']}</h3><ul class="rhs-ticks rhs-security-list">{facts}</ul></div></div></div></section>'''


def modules(t, n):
 c = t['modules']
 cards = ''.join(f'<article class="rhs-product" data-status="{state}"><span class="rhs-icon-box">{icon(ic)}</span>{status(t, state)}<h3>{name}</h3><p>{text}</p><a class="rhs-card-link" href="{href}" aria-label="{esc(c["link"].format(name=name))}">{icon("arrow")}</a></article>' for (key, ic, href, state), (name, text) in zip(MODULE_CARDS, c['cards']))
 return f'''<section id="modules" class="rhs-sector rhs-products" data-sector="{n}"><span id="intelligence" class="rhs-anchor"></span><div class="wrap"><div class="rhs-products-heading">{intro(n, c['head'])}</div><div class="rhs-product-grid">{cards}</div></div></section>'''


def backoffice(t, n):
 c = t['backoffice']
 items = ''.join(f'<li><span class="rhs-mini-icon">{icon(ic)}</span><div><h3>{title}</h3><p>{text}</p></div></li>' for ic, (title, text) in zip(BACKOFFICE_ICONS, c['items']))
 head, title, text = c['head']
 copy = f'<div class="rhs-sector-copy">{kicker(n, head)}{status(t, "development")}<h2>{title}</h2><p>{text}</p></div>'
 return f'''<section id="back-office" class="rhs-sector rhs-compliance rhs-backoffice" data-sector="{n}" data-status="development"><div class="wrap rhs-split">{copy}<ul class="rhs-control-grid">{items}</ul></div></section>'''


def pilot(t, n):
 c = t['pilot']
 steps = ''.join(f'<li class="rhs-step"><span class="rhs-round-icon">{icon(ic)}</span><b class="rhs-step-number">0{i + 1}</b><h3>{title}</h3><p>{text}</p></li>' for i, (ic, (title, text)) in enumerate(zip(PILOT_ICONS, c['steps'])))
 return f'''<section id="pilot" class="rhs-sector rhs-process" data-sector="{n}"><span id="use-cases" class="rhs-anchor"></span><div class="wrap rhs-split"><div class="rhs-sector-copy">{kicker(n, c['head'][0])}<h2>{c['head'][1]}</h2><p>{c['head'][2]}</p><div class="rhs-cta-row">{cta_link(t['lang'], 'pilot')}{copy_button(t['lang'])}</div></div><ol class="rhs-steps">{steps}</ol></div></section>'''


def about(t, n):
 c = t['about']
 principles = ''.join(f'<div class="rhs-principle"><span>{icon(ic)}</span><div><h3>{title}</h3><p>{text}</p></div></div>' for ic, (title, text) in zip(PRINCIPLE_ICONS, c['principles']))
 return f'''<section id="company" class="rhs-sector rhs-about" data-sector="{n}"><div class="wrap rhs-about-grid">{intro(n, c['head'], '#pilot')}<div class="rhs-principles">{principles}</div><div class="rhs-flat-brand">{icon('brand')}<b>RHS Labs</b><p>{c['brandline']}</p></div></div></section>'''


def contact(t, n):
 c, lang = t['contact'], t['lang']
 return f'''<section id="contact" class="rhs-sector rhs-contact" data-sector="{n}"><div class="wrap rhs-split">{intro(n, c['head'])}<div class="rhs-sales-panel"><span class="rhs-icon-box">{icon('layers')}</span><div><h3>{c['sales']}</h3><p>{c['salessub']}</p><p class="rhs-sales-email-row"><a class="rhs-sales-email" href="mailto:{CONTACT}">{CONTACT}</a>{copy_button(lang)}</p></div><div class="rhs-cta-group">{cta_link(lang, 'demo')}{whatsapp_link(lang)}{cta_link(lang, 'pilot', 'btn rhs-cta rhs-cta-alt', arrow=False)}</div><small>{c['emailnote']}</small></div></div></section>'''


def footer(t, languages, notice, privacy_href=None):
 c = t['footer']
 links = ''.join(f'<a href="{href}">{label}</a>' for href, label in zip(FOOTER_LINKS, c['nav']))
 text = ' '.join(c['notice'][part] for part in notice)
 # Contact and company (RHS-079): legal name and CNPJ join once the owner provides them.
 contact = (f'<p class="rhs-footer-contact"><b>{c["contact"]}</b><a href="mailto:{CONTACT}">{CONTACT}</a>'
            f'<a href="{esc(whatsapp_href(t["lang"]))}" target="_blank" rel="noopener noreferrer" data-cta="whatsapp-footer">WhatsApp {WHATSAPP_DISPLAY}</a>'
            f'<a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn</a><span>{c["location"]}</span></p>')
 privacy_link = f'<a class="rhs-privacy-link" href="{privacy_href}">{c["privacy_page"]}</a>' if privacy_href else ''
 return f'''<footer class="rhs-footer"><div class="wrap"><div class="rhs-footer-top"><a href="#home" class="rhs-footer-brand">{icon('brand')}<b>RHS Labs <em>/ Sentinel</em></b></a><nav aria-label="{esc(c['nav_label'])}">{links}</nav><div class="rhs-languages">{languages}</div></div>{contact}<div class="rhs-footer-notes"><p data-notice="{' '.join(notice)}">{text}</p>{privacy_link}<details id="privacy"><summary>{c['privacy']}</summary><p>{c['privacynote']}</p></details></div></div></footer>'''


def trust(t):
 """The facts strip under the hero (RHS-079): only facts, no client logos."""
 items = ''.join(f'<li>{icon("check")}<span>{item}</span></li>' for item in t['trust']['items'])
 return f'<div class="rhs-trust"><ul class="wrap" aria-label="{esc(t["trust"]["label"])}">{items}</ul></div>'


def lower_page(lang, languages='', hero_kind='concept', privacy_href=None):
 """Sectors 02–09 and the footer. The single footer notice says what the page's images are."""
 check_structure()
 t = dict(COPY[lang], lang=lang)
 sectors = [problems(t, 2), tour(t, 3), connections(t, 4), how(t, 5), security(t, 6), modules(t, 7), backoffice(t, 8), pilot(t, 9), about(t, 10), faq(t, 11), contact(t, 12)]
 html = '\n'.join(sectors)
 shown = any(sources(name) for name in SHOTS)
 notice = ['available'] + (['concept'] if hero_kind == 'concept' else []) + (['product'] if shown or hero_kind == 'product' else []) + (['map'] if captured(MAP_SHOT) else [])
 cta = t['cta']
 # One status line for the copy buttons (aria-live) and the floating WhatsApp button, phones only (site.css).
 copy_status = f'<p class="rhs-sr" id="rhs-copy-status" role="status" aria-live="polite" data-done="{esc(cta["copy_done"])}" data-failed="{esc(cta["copy_failed"])}"></p>'
 float_whatsapp = f'<a class="rhs-wa-float" href="{esc(whatsapp_href(lang))}" target="_blank" rel="noopener noreferrer" data-cta="whatsapp-float" aria-label="{esc(cta["whatsapp_float"] + " " + cta["whatsapp_opens"])}">{icon("whatsapp")}</a>'
 return '<div class="rhs-content">\n' + trust(t) + '\n' + html + '\n' + footer(t, languages, notice, privacy_href) + '\n' + copy_status + float_whatsapp + '\n</div>'
