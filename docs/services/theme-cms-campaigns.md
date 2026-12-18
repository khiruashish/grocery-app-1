# Week 27 · CMS & campaigns

<div class="gp-banner" markdown>
**Marketing without app releases.** The home screen becomes JSON "widgets" served per store and segment;
festival collections go live on schedule; push, SMS, and WhatsApp campaigns reach the right customers; an
in-app inbox keeps every message.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP services) |
| **Service** | `catalog-service` (CMS module), `notification-service` |
| **Build** | Week 27 |
| **Owns** | nothing new; adds CMS pages, segments, campaigns, and an inbox to existing services |
| **Database** | catalog and notification databases (new migrations only) |
| **Depends on** | analytics (segments), cart (abandoned carts), WhatsApp Business API provider |
| **Jira epic** | `TH-cms-campaigns` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| ADM-012 | CMS: banners, home layout, collections | Given a home layout of widgets (banner, rail, grid) for a city, when marketing publishes it, then the apps show it on next open, with no app release |
| CUS-038 | Festival and seasonal collections (Diwali, Holi, monsoon) | Given a "Diwali" collection scheduled for 20 Oct–3 Nov, when a customer opens home in that window, then the collection banner and page appear, and they disappear after |
| ADM-014 | Push/SMS campaigns to customer segments | Given a segment "ordered milk in the last 30 days in Bengaluru", when a campaign is scheduled, then only that segment receives it, respecting opt-outs and quiet hours |
| CUS-151 | Offer / campaign push | Given a customer in a campaign's segment, when the campaign sends, then they get one push that deep-links to the offer |
| CUS-152 | In-app notification inbox | Given any push or campaign sent to a customer, when they open the inbox, then it is listed there for 30 days, with read and unread state |
| CUS-079 | Abandoned-cart reminder | Given a cart left for 2 hours, when the customer hasn't ordered, then they get one reminder, and never more than one a day |
| CUS-136 | WhatsApp order updates and support | Given a customer who opted in to WhatsApp, when their order status changes, then they get a WhatsApp message from an approved template, and replies open a support ticket |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Home CMS
- catalog CMS module: `page`, `widget`, `schedule` tables; widgets typed as banner, rail (by query), grid, collection link.
- `GET /api/v1/cms/home?storeId=&segment=`; Flutter and Angular render widgets by type.

**Features:** ADM-012

<div class="gp-done" markdown>**Done when:** reordering widgets in the console changes the app home on next open.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Collections & scheduling
- Collections as curated SKU lists or saved queries; publish and unpublish on schedule.

**Features:** CUS-038

<div class="gp-done" markdown>**Done when:** a scheduled collection appears and disappears at its times with no manual step.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Segments & campaigns
- Segments as saved queries over analytics data, refreshed daily; campaign = segment + channel + template + schedule.
- Respect opt-outs (CUS-011 preferences) and quiet hours (no promotional push 9 pm–9 am).

**Features:** ADM-014, CUS-151

<div class="gp-done" markdown>**Done when:** a test campaign reaches exactly the segment's opted-in users and nobody during quiet hours.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Inbox & abandoned cart
- notification-service stores every sent message in an inbox table (30 days); read/unread API.
- Abandoned cart: a delayed job checks carts untouched for 2 hours with no order since.

**Features:** CUS-152, CUS-079

<div class="gp-done" markdown>**Done when:** a cart left for 2 hours triggers exactly one reminder, and it shows in the inbox.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### WhatsApp
- WhatsApp Business API provider; pre-approved templates for order updates; opt-in captured in the app.
- Inbound replies create support tickets.

**Features:** CUS-136

<div class="gp-done" markdown>**Done when:** an opted-in test user gets WhatsApp updates for every status change, and a reply opens a ticket.</div>
</div>

## Jira

Epic `TH-cms-campaigns` · one story per feature · stories `TH-cms-campaigns-T1` … `T5` with sub-tasks.
Labels: `growth`, `svc-catalog`, `svc-notification`, `week-27`, `sprint-14`.
