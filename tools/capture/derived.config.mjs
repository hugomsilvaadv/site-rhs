// Images derived from the imported captures (RHS-077), for the conversion pages: smaller copies of the screens the page
// shows (srcset), and readable crops ("callouts") of the parts that back a claim. Rectangles are [x, y, width, height]
// in CSS pixels of the capture (desktop 1600×1000, phone 390×844); a crop keeps the capture's 2× pixels and is never
// retouched. Each crop gets a band below it with the "PRODUCT UI · SYNTHETIC DATA" badge, so the badge covers nothing.
// Crops for phones ("-phone") stay at most ~480 CSS px wide, so their text is still at least 9 px on a 390 px screen.
// Regenerate after any import: node tools/capture/derive.mjs (CAPTURE_CHANNEL=msedge, as the import).

// [screen, widths below the file's own] — the file itself is the largest size of its srcset.
export const VARIANTS = [
  ['sentinel-transactions', [800, 1600]],
  ['sentinel-alerts', [800, 1600]],
  ['sentinel-rules', [800, 1600]],
  ['sentinel-customer', [800, 1600]],
  ['sentinel-connections', [800, 1600]],
  ['sentinel-withdrawals-mobile', [390]],
  ['sentinel-alerts-mobile', [390]],
  ['sentinel-customer-mobile', [390]],
];

// What each crop shows (the claim it backs is in tools/sections.py, next to the image).
export const CALLOUTS = [
  { name: 'callout-multi-account', screen: 'sentinel-customer-links', rect: [284, 340, 854, 585] }, // "Strong signs of multi-accounting", 90% confidence, and why: IP, cookie, fingerprint, hand-off, device
  { name: 'callout-multi-account-phone', screen: 'sentinel-customer-overview', rect: [1175, 92, 380, 348] }, // the verdict card
  { name: 'callout-pix-payer', screen: 'sentinel-connections', rect: [266, 150, 239, 595] }, // persons and the link types, Pix payer first
  { name: 'callout-pix-payer-phone', screen: 'sentinel-connections', rect: [266, 515, 239, 230] }, // the link types
  { name: 'callout-coordination', screen: 'sentinel-transaction-detail', rect: [1175, 245, 380, 525] }, // group coordination, the analyst's actions, the label with opposite bets (fits phones as is)
  { name: 'callout-withdrawal', screen: 'sentinel-transaction-detail', rect: [340, 85, 805, 685] }, // score 100, the reject band note, the fraud signals
  { name: 'callout-withdrawal-phone', screen: 'sentinel-transaction-detail', rect: [345, 555, 345, 215] }, // the score gauge
  { name: 'callout-alert-queue', screen: 'sentinel-alerts', rect: [750, 120, 815, 350] }, // filters, deadline, assignee and status
  { name: 'callout-connections-phone', screen: 'sentinel-connections', rect: [266, 150, 239, 350] }, // persons with group ID, accounts and strength
  { name: 'callout-rules-phone', screen: 'sentinel-rules', rect: [556, 384, 320, 188] }, // the Essential starter pack: level, who it is for, recipes
  { name: 'callout-risk-policy', screen: 'sentinel-rules', rect: [297, 170, 1243, 100] }, // the decision bands of the policy
  { name: 'callout-risk-policy-phone', screen: 'sentinel-rules', rect: [712, 212, 428, 50] },
  { name: 'callout-roles', screen: 'sentinel-roles', rect: [540, 145, 790, 625] }, // the permission matrix, Administrator and Fraud analyst side by side
];

export const BAND = 36; // CSS px below each crop, for the badge
export const SIZES = [800, 1600, 3200]; // srcset steps for crops, below their natural width
