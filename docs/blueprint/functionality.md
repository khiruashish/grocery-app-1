# Functionality Catalog

<div class="gp-banner" markdown>
**Every feature of a full grocery app (225 features)**, grouped by persona and module. Each feature has an
**ID**, a tag (**MVP** = needed for launch, **Later** = after launch), the **service** that owns it, and
**when** it's built: a **Day** in the [100-day plan](../plan/index.md) or a **Week** in the
[growth phase](../plan/phase-11-growth.md). The same IDs appear in the [Jira import](../jira/import.md),
so every feature becomes a ticket.
</div>

!!! tip "How to use this catalog"
    - On **Day 2–4**, go through it with your business partner and change tags to fit your business. Delete
      what you don't need, add what's missing, and keep the IDs stable.
    - Every user story in Jira references a feature ID, e.g. `CUS-002`, so you can always answer "is
      this feature done?"

| Prefix | Persona / area | Count |
|---|---|---|
| `CUS` | Customer (Flutter app + Angular web) | 127 |
| `SEL` | Seller (Angular seller portal) | 17 |
| `RID` | Rider (Flutter rider app) | 17 |
| `OPS` | Dark-store operations (admin console) | 16 |
| `ADM` | Admin & back-office (admin console) | 23 |
| `FIN` | Finance & compliance | 8 |
| `PLT` | Platform & cross-cutting | 17 |

## Personas

| Persona | App | Main goal |
|---|---|---|
| **Customer** | Flutter app (Android/iOS), Angular web | Find groceries fast, pay, and get them delivered on time |
| **Seller** | Angular seller portal | List products, manage stock and price, get paid |
| **Rider** | Flutter rider app | Pick up orders and deliver them, then see earnings |
| **Store / ops staff** | Angular admin console | Receive stock, pick and pack orders, run the dark store |
| **Admin** | Angular admin console | Catalog, pricing, offers, users, refunds, content |
| **Finance** | Angular admin console | Reconciliation, invoices, payouts, tax reports |
| **Support agent** | Angular admin console | Resolve complaints, issue refunds |

---

## Customer

### Onboarding & account

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-001 | Onboarding screens, location and notification permission prompts | MVP | mobile app | Day 82 |
| CUS-002 | Sign up / log in with mobile number + OTP | MVP | identity | Day 27 |
| CUS-003 | OTP autofill on Android (SMS Retriever API) | MVP | mobile app | Day 82 |
| CUS-004 | Email login / magic link | Later | identity | Week 21 |
| CUS-005 | Google and Apple sign-in | Later | identity | Week 21 |
| CUS-006 | Browse as a guest without logging in | MVP | gateway, catalog | Day 24 |
| CUS-007 | Profile: name, email, date of birth | MVP | identity | Day 28 |
| CUS-008 | Multiple addresses with a map pin and labels (Home / Work / Other) | MVP | identity | Day 28 |
| CUS-009 | Detect current location by GPS, with reverse geocoding | MVP | mobile app | Day 82 |
| CUS-010 | Delivery instructions per address (floor, gate code, leave at door) | MVP | identity | Day 28 |
| CUS-011 | Notification preferences (push / SMS / email / WhatsApp) | MVP | notification | Day 67 |
| CUS-012 | Choose language (English, Hindi, regional) | Later | all apps | Week 43 |
| CUS-013 | Light / dark theme | MVP | apps | Day 81 |
| CUS-014 | Delete account and download my data (DPDP Act) | MVP | identity | Day 93 |
| CUS-015 | Active sessions, log out of all devices | MVP | identity | Day 28 |
| CUS-016 | Referral code: invite friends, both get a reward | Later | promotion | Week 26 |
| CUS-017 | Consent capture: terms, privacy, marketing opt-in | MVP | identity | Day 28 |

### Location & serviceability

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-020 | Check whether a pincode / location is serviceable | MVP | serviceability | Day 34 |
| CUS-021 | Show the ETA on home ("delivery in 15 min") | MVP | serviceability | Day 34 |
| CUS-022 | Switch address and reload the store-specific catalog | MVP | apps | Day 72 |
| CUS-023 | "We're not in your area yet — notify me" waitlist | Later | serviceability | Week 26 |
| CUS-024 | Store-closed / outside-hours banner with the next available slot | MVP | serviceability | Day 35 |

### Home & discovery

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-030 | Home banners and carousels | MVP | catalog | Day 31 |
| CUS-031 | Category grid and sub-category navigation | MVP | catalog | Day 31 |
| CUS-032 | Deals of the day / offers zone | Later | promotion | Week 22 |
| CUS-033 | "Buy again": previously ordered items | MVP | order | Day 52 |
| CUS-034 | Recently viewed products | Later | recommendation | Week 26 |
| CUS-035 | Personalised recommendations on home | Later | recommendation | Week 35 |
| CUS-036 | Trending / bestsellers near you | Later | recommendation | Week 35 |
| CUS-037 | Recipes and shoppable content | Later | recipe | Week 37 |
| CUS-038 | Festival and seasonal collections (Diwali, Holi, monsoon) | Later | catalog (CMS) | Week 27 |

### Search

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-040 | Text search with typo tolerance and Hinglish synonyms (atta/aata, dahi/curd) | MVP | search | Day 68 |
| CUS-041 | Autocomplete suggestions | MVP | search | Day 69 |
| CUS-042 | Recent and popular searches | MVP | apps | Day 84 |
| CUS-043 | Filters: brand, price, discount, veg/non-veg, organic, pack size | MVP | search | Day 69 |
| CUS-044 | Sort: relevance, price, discount, popularity | MVP | search | Day 69 |
| CUS-045 | Voice search | Later | apps, search | Week 33 |
| CUS-046 | Barcode scan to find a product | Later | apps, search | Week 33 |
| CUS-047 | Image search ("photo of the pack") | Later | search | Week 33 |
| CUS-048 | No-results fallback: did-you-mean and similar items | MVP | search | Day 69 |
| CUS-049 | "Request a product" when it isn't sold | Later | catalog | Week 26 |

### Product

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-050 | Product detail: image gallery with zoom, description | MVP | catalog | Day 31 |
| CUS-051 | Pack sizes / variants (500 g, 1 kg, 5 kg) | MVP | catalog | Day 30 |
| CUS-052 | MRP, selling price, % off, unit price (₹/kg, ₹/L) | MVP | pricing | Day 37 |
| CUS-053 | Nutrition, ingredients, allergens, veg/non-veg mark, FSSAI licence | MVP | catalog | Day 29 |
| CUS-054 | Legal Metrology info: manufacturer, origin, net quantity, shelf life | MVP | catalog | Day 29 |
| CUS-055 | Stock status and max quantity per order | MVP | inventory | Day 41 |
| CUS-056 | "Notify me when back in stock" | Later | notification | Week 26 |
| CUS-057 | Similar products / substitutes when out of stock | Later | recommendation | Week 35 |
| CUS-058 | Frequently bought together | Later | recommendation | Week 35 |
| CUS-059 | Ratings and reviews with photos | Later | review-rating | Week 24 |
| CUS-060 | Product questions and answers | Later | review-rating | Week 24 |
| CUS-061 | Share a product (deep link) | MVP | apps | Day 88 |
| CUS-062 | Wishlist / favourites | Later | cart | Week 26 |
| CUS-063 | Shopping lists (e.g. "monthly ration") with one-tap add-all | Later | cart | Week 26 |
| CUS-064 | Price-drop alerts | Later | notification | Week 26 |
| CUS-065 | Combo packs and bundles | Later | catalog, promotion | Week 22 |
| CUS-066 | Tiered pricing ("buy 3, save more") | Later | promotion | Week 22 |
| CUS-067 | Loose items sold by weight (approximate weight, final price adjusted) | Later | pricing, fulfillment | Week 30 |

### Cart

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-070 | Add / update / remove with a quantity stepper | MVP | cart | Day 44 |
| CUS-071 | Cart saved across devices | MVP | cart | Day 43 |
| CUS-072 | Guest cart merged into the user cart on login | MVP | cart | Day 45 |
| CUS-073 | Live price and stock re-check in the cart | MVP | cart | Day 44 |
| CUS-074 | Bill details: item total, savings, GST, delivery, handling and small-cart fees | MVP | pricing | Day 37 |
| CUS-075 | Minimum order value and free-delivery nudge ("add ₹40 more") | MVP | pricing | Day 38 |
| CUS-076 | Save for later | MVP | cart | Day 43 |
| CUS-077 | Cart rules: max lines, max quantity per SKU | MVP | cart | Day 43 |
| CUS-078 | Apply a coupon; suggest the best coupon | Later | promotion | Week 22 |
| CUS-079 | Abandoned-cart reminder | Later | notification | Week 27 |

### Checkout

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-080 | Choose / add a delivery address at checkout | MVP | apps | Day 76 |
| CUS-081 | Delivery mode: instant (10–30 min) or scheduled | MVP | serviceability | Day 35 |
| CUS-082 | Slot picker with live capacity | MVP | serviceability | Day 35 |
| CUS-083 | Contactless delivery option | MVP | identity, delivery | Day 28 |
| CUS-084 | Tip the rider | Later | payment | Week 23 |
| CUS-085 | Order summary and place order | MVP | checkout | Day 56 |
| CUS-086 | Double-tap-safe ordering (idempotent) | MVP | checkout | Day 55 |
| CUS-087 | Price-changed / out-of-stock warnings at checkout | MVP | checkout | Day 55 |
| CUS-088 | Send as a gift / deliver to someone else | Later | checkout | Week 26 |
| CUS-089 | Split shipments for multi-seller orders | Later | checkout, order | Week 28 |

### Payments

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-090 | UPI (intent, collect, QR) | MVP | payment | Day 47 |
| CUS-091 | Debit and credit cards | MVP | payment | Day 47 |
| CUS-092 | Net banking | MVP | payment | Day 47 |
| CUS-093 | Cash on delivery, with an order-value limit | MVP | payment | Day 49 |
| CUS-094 | Third-party wallets (Paytm, PhonePe, Amazon Pay) via the gateway | MVP | payment | Day 47 |
| CUS-095 | Saved, tokenised payment methods | Later | payment | Week 23 |
| CUS-096 | App wallet balance and cashback | Later | wallet-ledger | Week 23 |
| CUS-097 | Gift cards | Later | wallet-ledger | Week 23 |
| CUS-098 | Pay later / BNPL (Simpl, LazyPay) | Later | payment | Week 23 |
| CUS-099 | Split payment (wallet + UPI) | Later | payment, wallet-ledger | Week 23 |
| CUS-100 | Retry a failed payment without re-entering the order | MVP | checkout | Day 58 |
| CUS-101 | Automatic refund on cancellation or failure | MVP | payment | Day 49 |
| CUS-102 | Payment status reconciliation (stuck "pending" payments) | MVP | payment | Day 48 |

### Orders & tracking

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-110 | Order confirmation screen + push/SMS | MVP | order, notification | Day 57 |
| CUS-111 | Live order status timeline | MVP | order | Day 53 |
| CUS-112 | Live rider tracking on a map | MVP | delivery | Day 63 |
| CUS-113 | Call / chat the rider through a masked number | Later | delivery | Week 25 |
| CUS-114 | Delivery OTP | MVP | delivery | Day 64 |
| CUS-115 | Order history and order detail | MVP | order | Day 52 |
| CUS-116 | GST tax-invoice PDF download | MVP | order | Day 52 |
| CUS-117 | Reorder a previous order | MVP | order, cart | Day 52 |
| CUS-118 | Cancel the order before packing starts | MVP | order | Day 52 |
| CUS-119 | Add items to a placed order (before packing) | Later | order | Week 30 |
| CUS-120 | Approve or reject item substitutions during picking | Later | fulfillment | Week 30 |
| CUS-121 | Partial fulfilment with automatic partial refund | MVP | order, payment | Day 79 |
| CUS-122 | Rate the delivery and the rider | Later | review-rating | Week 24 |
| CUS-123 | Report a missing / damaged / wrong item | Later | returns | Week 24 |

### Returns & support

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-130 | Return / replacement request with a photo | Later | returns | Week 24 |
| CUS-131 | Refund to the original method or to the wallet | Later | returns, wallet-ledger | Week 24 |
| CUS-132 | Help centre / FAQ | Later | support | Week 25 |
| CUS-133 | In-app support chat | Later | support | Week 25 |
| CUS-134 | Raise a ticket linked to an order | Later | support | Week 25 |
| CUS-135 | Request a call-back | Later | support | Week 25 |
| CUS-136 | WhatsApp order updates and support | Later | notification, support | Week 27 |

### Subscriptions, membership & loyalty

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-140 | Daily subscriptions (milk, bread, eggs) with a morning slot | Later | subscription | Week 34 |
| CUS-141 | Vacation mode: pause or skip deliveries | Later | subscription | Week 34 |
| CUS-142 | Prepaid subscription balance | Later | subscription, wallet-ledger | Week 34 |
| CUS-143 | Membership plan (free delivery, extra discounts) | Later | loyalty | Week 36 |
| CUS-144 | Loyalty points: earn and redeem | Later | loyalty | Week 36 |
| CUS-145 | Tiers and badges | Later | loyalty | Week 36 |
| CUS-146 | Scratch cards / gamified rewards | Later | loyalty | Week 36 |

### Notifications

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-150 | Order status push and SMS | MVP | notification | Day 66 |
| CUS-151 | Offer / campaign push | Later | notification | Week 27 |
| CUS-152 | In-app notification inbox | Later | notification | Week 27 |
| CUS-153 | Email receipts | MVP | notification | Day 67 |

### Business customers (B2B)

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| CUS-160 | Business account with a GSTIN, and GST input-credit invoices | Later | identity, order | Week 42 |
| CUS-161 | Bulk orders with quantity pricing | Later | pricing, promotion | Week 42 |
| CUS-162 | Credit terms / pay by invoice | Later | payment | Week 42 |

---

## Seller

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| SEL-001 | Seller registration | Later | seller | Week 28 |
| SEL-002 | KYC: PAN, GSTIN, bank-account check, FSSAI licence | Later | seller | Week 28 |
| SEL-003 | Seller agreement and commission plan | Later | seller | Week 28 |
| SEL-004 | Dashboard: sales, orders, ratings | Later | seller, analytics | Week 29 |
| SEL-005 | List products by mapping to a catalog SKU, or request a new product | Later | catalog, seller | Week 28 |
| SEL-006 | Bulk listing by CSV/Excel | Later | catalog | Week 29 |
| SEL-007 | Price management and bulk price update | Later | pricing | Week 29 |
| SEL-008 | Stock updates and an inventory sync API | Later | inventory | Week 29 |
| SEL-009 | Order management: accept, mark ready to ship | Later | order, fulfillment | Week 29 |
| SEL-010 | Handle returns | Later | returns | Week 29 |
| SEL-011 | Settlement statements and payouts | Later | settlement | Week 31 |
| SEL-012 | Commission and TCS/TDS reports | Later | settlement | Week 31 |
| SEL-013 | Invoices and credit notes | Later | settlement | Week 31 |
| SEL-014 | Seller performance: fill rate, cancellations, ratings | Later | seller | Week 29 |
| SEL-015 | Sponsored products / ads | Later | promotion | Week 42 |
| SEL-016 | Seller support tickets | Later | support | Week 29 |
| SEL-017 | Multiple users per seller, with roles | Later | identity, seller | Week 29 |

## Rider

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| RID-001 | Rider onboarding: documents (DL, RC, Aadhaar), background check | Later | delivery | Week 32 |
| RID-002 | Log in and go online/offline | MVP | delivery | Day 61 |
| RID-003 | Book shifts | Later | delivery | Week 32 |
| RID-004 | New-task alert (loud push + in-app) | MVP | delivery, notification | Day 89 |
| RID-005 | Accept / reject a task | MVP | delivery | Day 63 |
| RID-006 | Navigate to the store and the customer | MVP | rider app | Day 90 |
| RID-007 | Live location sharing | MVP | delivery | Day 63 |
| RID-008 | Pick-up confirmation (scan the order bag) | MVP | delivery | Day 63 |
| RID-009 | Delivery OTP and photo proof of delivery | MVP | delivery | Day 64 |
| RID-010 | Collect cash for COD; deposit cash at the store | MVP | delivery | Day 64 |
| RID-011 | Customer-unavailable flow: call, wait timer, return to store | MVP | delivery | Day 64 |
| RID-012 | Earnings dashboard | Later | settlement | Week 32 |
| RID-013 | Incentives and surge pay | Later | settlement | Week 32 |
| RID-014 | Payout to bank account | Later | settlement | Week 32 |
| RID-015 | SOS / emergency button | Later | delivery | Week 32 |
| RID-016 | Batched delivery (2–3 orders in one trip) | Later | delivery | Week 30 |
| RID-017 | Rider ratings | Later | review-rating | Week 24 |

## Dark-store operations

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| OPS-001 | Goods receiving (GRN) against a purchase order | MVP | inventory | Day 39 |
| OPS-002 | Putaway and bin locations | Later | fulfillment | Week 30 |
| OPS-003 | Stock adjustments (damaged, expired, lost) with a reason | MVP | inventory | Day 39 |
| OPS-004 | Batch / lot and expiry tracking (FEFO) | Later | inventory | Week 30 |
| OPS-005 | Cycle counts | Later | inventory | Week 30 |
| OPS-006 | Low-stock and reorder alerts | Later | inventory | Week 30 |
| OPS-007 | Live order queue per store | MVP | order | Day 79 |
| OPS-008 | Pick list | MVP | order | Day 79 |
| OPS-009 | Packing and bag labels (order number, QR) | MVP | order | Day 79 |
| OPS-010 | Quality check before dispatch | Later | fulfillment | Week 30 |
| OPS-011 | Hand-over to the rider (scan) | MVP | delivery | Day 63 |
| OPS-012 | Store open/close hours and holidays | MVP | serviceability | Day 35 |
| OPS-013 | Slot capacity management | MVP | serviceability | Day 35 |
| OPS-014 | Surge / rain mode (longer ETA, higher fee, pause instant delivery) | Later | serviceability, pricing | Week 30 |
| OPS-015 | Rider roster per store | MVP | delivery | Day 61 |
| OPS-016 | Store performance dashboard (pick time, fill rate, SLA) | Later | analytics | Week 38 |

## Admin & back-office

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| ADM-001 | Admin login with roles (OPS, ADMIN, SUPPORT, FINANCE) | MVP | identity | Day 20 |
| ADM-002 | Category and brand management | MVP | catalog | Day 30 |
| ADM-003 | Product and SKU management with images | MVP | catalog | Day 30 |
| ADM-004 | Bulk catalog upload (CSV) | MVP | catalog | Day 78 |
| ADM-005 | Price management and scheduled price changes | MVP | pricing | Day 38 |
| ADM-006 | Tax setup: GST rate and HSN code per SKU | MVP | pricing | Day 36 |
| ADM-007 | Fee rules: delivery, handling, small-cart | MVP | pricing | Day 36 |
| ADM-008 | Dark stores and delivery zones (polygon editor) | MVP | serviceability | Day 33 |
| ADM-009 | Delivery slot setup | MVP | serviceability | Day 35 |
| ADM-010 | Order lookup, cancel, refund | MVP | order, payment | Day 79 |
| ADM-011 | Customer lookup and block | MVP | identity | Day 79 |
| ADM-012 | CMS: banners, home layout, collections | Later | catalog (CMS) | Week 27 |
| ADM-013 | Coupon and promotion management | Later | promotion | Week 22 |
| ADM-014 | Push/SMS campaigns to customer segments | Later | notification | Week 27 |
| ADM-015 | Seller approval and management | Later | seller | Week 28 |
| ADM-016 | Review moderation | Later | review-rating | Week 24 |
| ADM-017 | Audit log of every admin action | MVP | all services | Day 93 |
| ADM-018 | Reports: sales, GMV, orders, cancellations | Later | analytics | Week 38 |
| ADM-019 | Feature flags and remote config | Later | platform | Week 21 |
| ADM-020 | App version management and forced update | MVP | platform | Day 92 |
| ADM-021 | Maintenance mode | Later | gateway | Week 21 |
| ADM-022 | Notification template management | MVP | notification | Day 66 |
| ADM-023 | Fraud and risk rules (COD abuse, coupon abuse, fake accounts) | Later | identity, promotion | Week 43 |

## Finance & compliance

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| FIN-001 | Reconcile against payment-gateway settlement reports | Later | payment, settlement | Week 31 |
| FIN-002 | GST invoice numbering (per financial year) and credit notes | MVP | order | Day 52 |
| FIN-003 | Refund tracking | MVP | payment | Day 49 |
| FIN-004 | COD cash reconciliation per rider and store | Later | settlement | Week 31 |
| FIN-005 | Seller settlements and commission | Later | settlement | Week 31 |
| FIN-006 | Rider payouts | Later | settlement | Week 32 |
| FIN-007 | Tax reports: GSTR-1 data, TCS (GSTR-8), TDS | Later | settlement | Week 31 |
| FIN-008 | Double-entry ledger for all money movements | Later | wallet-ledger | Week 23 |

## Platform & cross-cutting

| ID | Feature | Tag | Service | Built |
|---|---|---|---|---|
| PLT-001 | API gateway with rate limiting | MVP | api-gateway | Day 24 |
| PLT-002 | OAuth2 / OIDC security on every service | MVP | platform | Day 20 |
| PLT-003 | Idempotency keys on mutating APIs | MVP | platform-core | Day 18 |
| PLT-004 | Transactional outbox for events | MVP | platform-outbox | Day 19 |
| PLT-005 | Observability: traces, metrics, logs, alerts | MVP | platform | Day 23 |
| PLT-006 | CI/CD pipeline | MVP | platform | Day 22 |
| PLT-007 | Product analytics events (view, add_to_cart, purchase) | MVP | apps | Day 95 |
| PLT-008 | Crash reporting | MVP | apps | Day 92 |
| PLT-009 | Deep links / App Links / Universal Links | MVP | apps | Day 88 |
| PLT-010 | SEO: SSR, sitemap, structured data | MVP | customer web | Day 74 |
| PLT-011 | Basic accessibility (labels, contrast, font scaling) | MVP | apps | Day 91 |
| PLT-012 | Localisation infrastructure (i18n) | Later | apps | Week 43 |
| PLT-013 | A/B testing | Later | platform | Week 38 |
| PLT-014 | Backups and restore drills | MVP | platform | Day 97 |
| PLT-015 | Privacy: consent records, data retention, encryption at rest | MVP | platform | Day 93 |
| PLT-016 | Legal pages: terms, privacy, refunds, grievance officer | MVP | apps | Day 98 |
| PLT-017 | Handle poor networks in the app (retry, cached catalog, offline banner) | MVP | apps | Day 85 |

---

## Non-functional requirements (Day 4)

| Area | Target for MVP |
|---|---|
| Scale | 10k daily orders, 1k concurrent users, 50k SKUs, 5 cities |
| Latency | p95 < 300 ms for browse; < 2 s for checkout end to end |
| Availability | 99.9% for browse/cart/checkout |
| Correctness | No overselling; no lost payments; money is never a floating-point number |
| Security | OTP rate limits, OWASP Top 10, PCI handled by the payment gateway (no card data stored) |
| Compliance | GST invoices, DPDP Act (Indian data protection), FSSAI licence shown for food, Legal Metrology declarations |
