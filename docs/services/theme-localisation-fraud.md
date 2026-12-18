# Week 43 · Localisation & fraud

<div class="gp-banner" markdown>
**Reach more people, and protect the business from abuse.** The apps and web learn Hindi and regional
languages, an accessibility audit fixes what blocks people from using them, and fraud rules stop coupon
abuse, COD refusals, and fake accounts.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP and new services) |
| **Service** | all apps, `identity-service`, `promotion-service` |
| **Build** | Week 43 |
| **Owns** | nothing new; adds translations, accessibility fixes, and risk rules |
| **Database** | identity and promotion databases (new migrations only) |
| **Depends on** | analytics (risk signals), payment (COD controls) |
| **Jira epic** | `TH-localisation-fraud` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| PLT-012 | Localisation infrastructure (i18n) | Given the apps, when a string is added, then it goes into a translation file (ARB for Flutter, `$localize` for Angular), and CI fails if any language is missing a key |
| CUS-012 | Choose language (English, Hindi, regional) | Given a customer picks Hindi, when they use the app, then all screens, notifications, and product names (where translated) appear in Hindi, falling back to English |
| ADM-023 | Fraud and risk rules (COD abuse, coupon abuse, fake accounts) | Given rules (COD refusal rate, coupons per device, accounts per device, order velocity), when an action breaks a rule, then it is blocked or flagged, and ops can review and override |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### i18n infrastructure
- Flutter `intl` + ARB files; Angular `$localize`; backend message templates per locale; CI check for missing keys.

**Features:** PLT-012

<div class="gp-done" markdown>**Done when:** CI fails a PR that adds an English string without the Hindi key.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Languages
- Hindi first, then one regional language per launch city; product name translations in catalog (optional per SKU).
- Language picker; notifications use the user's language.

**Features:** CUS-012

<div class="gp-done" markdown>**Done when:** a Hindi user sees Hindi screens and receives Hindi notifications.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Accessibility audit
- Screen readers (TalkBack, VoiceOver), contrast, tap target sizes, text scaling to 200%; fix every blocker.

<div class="gp-done" markdown>**Done when:** a TalkBack user can search, add to cart, and check out without help.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Fraud & risk rules
- Device fingerprint on login and checkout; rules engine with block / flag / step-up actions; ops review queue.
- Rules: COD off after 2 refusals, one new-user coupon per device, max accounts per device, order velocity.

**Features:** ADM-023

<div class="gp-done" markdown>**Done when:** a second new account on the same device can't use the new-user coupon, and the attempt appears in the review queue.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Release
- Release languages per city behind flags; tune fraud rules on a week of shadow mode (flag only) before blocking.

<div class="gp-done" markdown>**Done when:** shadow-mode results are reviewed and the false-positive rate is acceptable before blocking is turned on.</div>
</div>

## Jira

Epic `TH-localisation-fraud` · one story per feature · stories `TH-localisation-fraud-T1` … `T5` with
sub-tasks. Labels: `growth`, `svc-identity`, `svc-promotion`, `week-43`, `sprint-22`.
