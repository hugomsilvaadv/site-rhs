// Sentinel screens for the website, taken from the RHS demo (fictitious data, confirmed by the owner on
// 2026-11-27) on the owner's computer, logged in by the owner. Personal data and the blocks the website does
// not show were hidden on the page before each screenshot; tools/capture/import.mjs never rewrites an image.
// On every screen the environment selector, the signed-in account and anyone from the team stay hidden, and so do
// country, regulator and place names. Each source PNG (as named in the capture folder) becomes
// assets/product/<name>.webp: desktop sources are 3200×2000 (1600×1000 at 2×), phone sources 780×1688 (390×844
// at 2×). `hero` marks the clean 1586×992 copy for the 3D orbit (assets/hero/<name>.webp), written before the
// badge.
export const DESKTOP = { width: 1600, height: 1000 };
export const MOBILE = { width: 390, height: 844 };
export const HERO = { width: 1586, height: 992 };

export const screens = [
  { name: 'sentinel-alerts', source: 'alerts.png', hero: true, route: 'Alerts › Alerts', review: 'Alert queue as it opens, multi-account alerts included; the Customer column (names) hidden; Portuguese alert names and the currency hidden where possible (decision t).' },
  { name: 'sentinel-alerts-mobile', source: 'alerts-mobile.png', viewport: 'mobile', route: 'Alerts › Alerts', review: 'Phone width; same hidden parts as the desktop alert queue.' },
  { name: 'sentinel-transactions', source: 'transactions.png', hero: true, route: 'Investigate › Transactions', review: 'Username column left out through the cols parameter; the Connections column shown when it fits; amounts and lifetime value visible, the currency hidden where possible (decision t).' },
  { name: 'sentinel-withdrawals', source: 'withdrawals-queue.png', route: 'Investigate › Transactions (Withdrawal filter)', review: 'Withdrawals with their risk; not an approval queue.' },
  { name: 'sentinel-withdrawals-mobile', source: 'withdrawals-queue-mobile.png', viewport: 'mobile', route: 'Investigate › Transactions (Withdrawal filter)', review: 'Phone width; Event, Risk and Amount only; the amount visible, the currency (BRL, R$) hidden where possible (decision t).' },
  { name: 'sentinel-transaction-detail', source: 'withdrawal-detail.png', route: 'Transaction detail', review: 'A withdrawal recommended for rejection: 100 points, the "Overall" gauge also at 100, so the badge, the gauge and the decision band agree (RHS-068; it replaces the 30-point withdrawal in the manual queue, whose badge and gauge diverged). The multi-account verdict and the shared signals show as counts; names, IP addresses, cookie and fingerprint values (hashes), device identifiers, places, the network operator and the map hidden. Since RHS-072, what is hidden shows as a gray mask, and the ID chip with its copy button, the separator before the amount and the currency are out of the layout, so the heading reads "Withdrawal 400.00".' },
  // sentinel-alert-detail (Alert detail, case-detail.png) is left out (RHS-069): it shows the codes and weights of the
  // rules, and the page never used it.
  { name: 'sentinel-rules', source: 'rules.png', hero: true, route: 'Rules › Basic', review: 'Top of the basic rules: packages and categories, multi-accounting included; any category naming a country or regulator hidden.' },
  { name: 'sentinel-approvals', source: 'approvals.png', route: 'Rules › Approvals', review: 'Empty state; the internal endpoint sentence hidden.' },
  { name: 'sentinel-roles', source: 'users.png', route: 'Team & access › Roles', review: 'Permission matrix by role, never the list of people.' },
  { name: 'sentinel-search', source: 'global-search.png', route: 'Global search (Ctrl+K)', review: 'Search for a neutral English term; no customer names in the results.' },
  { name: 'sentinel-customer', source: 'player-360-summary.png', route: 'Customer file › Record', review: 'Status, KYC, balance and lifetime value visible; name, e-mail, avatar initials, IP addresses, cookie and fingerprint values and the country value hidden; no "CPF" text or "Ver CPF" button. Since RHS-072, what is hidden shows as a gray mask (the map as a hatched box), and the e-mail chip and the currency are out of the layout.' },
  { name: 'sentinel-customer-mobile', source: 'player-360-summary-mobile.png', viewport: 'mobile', route: 'Customer file › Record', review: 'Phone width; same hidden parts and masks as the desktop customer file (RHS-072); status, KYC, balance and lifetime value in view.' },
  // Multi-account and device detection may be shown since 2026-11-27 (RHS-062). Personal data, IP addresses and
  // cookie or fingerprint values stay hidden.
  { name: 'sentinel-radar', source: 'radar.png', hero: true, route: 'Radar', review: 'Dashboard; no IP address, cookie or fingerprint value, personal data or place name visible; maps hidden.' },
  { name: 'sentinel-connections', source: 'connections.png', route: 'Investigate › Connections', review: 'The Table tab (RHS-073): each link with the account and the person by ID, strength, shared signals, date and stance; names in the Account and Person columns and in the persons list masked in gray, column labels kept; the note on counting IP addresses per provider (CGNAT) out of the layout; e-mails, IP addresses, cookie and fingerprint values and any place name hidden.' },
  { name: 'sentinel-customer-overview', source: 'customer-overview.png', route: 'Customer file › Overview', review: 'Fraud signals of one customer; name, e-mail, IP addresses, cookie and fingerprint values and any place name hidden; maps hidden.' },
  { name: 'sentinel-customer-links', source: 'customer-links.png', route: 'Customer file › Links', review: 'Linked accounts of one customer, still visible; names, e-mails, IP addresses, cookie and fingerprint values and any place name hidden.' },
];
