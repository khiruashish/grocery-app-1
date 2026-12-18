# Glossary

<div class="gp-banner" markdown>
Every term used in the **How It Works** tab, in plain words, with an example from Priya's order where one
helps. The link after each entry goes to the page that explains it in full. For technical terms used in
the build itself (bounded context, BFF, outbox), see the [Reference glossary](../reference/glossary.md).
</div>

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [K](#k) · [L](#l) ·
[M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [W](#w)

## A

AOV (average order value)
:   The average amount a customer spends per order. Bigger baskets spread fixed costs (rider, packing,
    rent) over more rupees. Priya's order: ₹501 of items.
    [Business models](business-models.md#unit-economics-does-one-order-make-money)

Auto-scaling
:   Adding servers automatically when traffic rises. Too slow on its own for a sale that starts at
    midnight, so platforms also **pre-scale** before it. [Scale](scale-and-sale-days.md)

Available stock
:   What the app can still sell: **on hand − reserved**. Atta at Koramangala: 12 on hand − 3 reserved =
    9 available. [Inventory](inventory-and-supply-chain.md#how-stock-is-counted-on-hand-reserved-available)

## B

Batch picking
:   One picker collecting items for several orders in one walk, into separate crates. Common in large
    warehouses; dark stores usually pick one order at a time. [Delivery](delivery-and-returns.md#inside-the-dark-store-pick-pack-dispatch)

Bin
:   A fixed shelf location in a store or warehouse, such as `A5-03` (aisle 5, rack A, shelf 3). Pick lists
    send the picker straight to it. [Inventory](inventory-and-supply-chain.md#receiving-stock-grn-and-putaway)

Buy box
:   On a marketplace, the one "Add to cart" button on a product page. When many sellers offer the same
    item, the platform picks which seller sits behind it, based on price, delivery speed, rating, and
    stock. [Marketplace](marketplace-and-sellers.md#who-wins-the-sale-the-buy-box)

## C

Cache
:   A fast copy of data that many people read, such as product pages and prices, so the main database
    isn't asked every time. [Scale](scale-and-sale-days.md)

Cancellation
:   Calling off an order before delivery. In quick commerce, usually only allowed before packing starts.
    [Delivery](delivery-and-returns.md#cancellations)

CDN (content delivery network)
:   Servers spread around the country that hold copies of images and pages close to users, so they load
    fast and the platform's own servers aren't flooded. [Scale](scale-and-sale-days.md)

CGST / SGST / IGST
:   The parts of GST. A sale within one state is split equally into **CGST** (central) and **SGST**
    (state); a sale between states uses one **IGST**. Priya's ₹24.09 GST = ₹12.05 CGST + ₹12.04 SGST.
    [Pricing](pricing-tax-and-payments.md#gst-tax-inside-the-price)

Checkout
:   The step that turns a cart into an order: check the address, hold the stock, work out the final
    price, and create the payment. [Order journey](order-journey.md#4-checkout-the-moment-of-truth-300305)

Circuit breaker
:   A safety switch: if a service keeps failing or is slow, stop calling it for a while and show the page
    without it, instead of letting it slow everything down. [Scale](scale-and-sale-days.md)

COD (cash on delivery)
:   Paying the rider in cash (or by scanning a UPI code) at the door. Popular but risky, because people
    can refuse the order, so platforms limit it. [Pricing](pricing-tax-and-payments.md#other-ways-to-pay)

Commission
:   The percentage of each sale a marketplace keeps from the seller. In the worked payout: 8% of ₹1,180 =
    ₹94.40. [Marketplace](marketplace-and-sellers.md#getting-paid-a-worked-payout)

Contribution margin (per order)
:   What's left from one order after paying for everything that order caused: goods, rider, packing,
    packaging, discounts, a share of store rent. Priya's order: −₹23 with the coupon, +₹27 without.
    [Business models](business-models.md#unit-economics-does-one-order-make-money)

Coupon share (coupon allocation)
:   Splitting a coupon across the order's lines in proportion to their value, so tax and refunds are
    right. Priya's ₹50 coupon: ₹10.78 on milk, ₹24.45 on atta, ₹4.89 on bananas, ₹9.88 on dishwash.
    [Pricing](pricing-tax-and-payments.md#gst-tax-inside-the-price)

Cycle count
:   Counting a few shelf locations every day, so every item is checked every couple of weeks without
    closing the store. [Inventory](inventory-and-supply-chain.md#counting-and-shrinkage)

## D

Dark store
:   A small warehouse (about 3,000–6,000 sq ft) closed to walk-in customers, serving online orders within
    about 2–3 km. It makes 10–30 minute delivery possible. [Business models](business-models.md#3-quick-commerce-inventory-2-km-away)

Delivery zone
:   The area a store delivers to, drawn as a shape (polygon) on a map. Priya's location is inside the
    Koramangala store's zone. [Delivery](delivery-and-returns.md#serviceability-can-we-deliver-here)

## F

FDI rules (foreign direct investment)
:   India's rules for foreign-owned companies. In e-commerce, they allow a foreign-owned company to run a
    **marketplace** but not, with limited exceptions, to own the stock it sells to consumers. This is why
    Flipkart and Amazon India are marketplaces. [Business models](business-models.md#2-the-marketplace-model-they-sell-we-connect)

FEFO (first expiry, first out)
:   Picking the batch with the earliest expiry date first, so less stock expires on the shelf. Essential
    for milk, bread, and fresh produce. [Inventory](inventory-and-supply-chain.md#perishables-the-hardest-part-of-groceries)

First mile / middle mile / last mile
:   The three legs of delivery. **First mile:** collecting from the seller. **Middle mile:** warehouse to
    warehouse or to a store. **Last mile:** to the customer's door. [Delivery](delivery-and-returns.md#marketplace-parcels-first-middle-last-mile)

FSSAI
:   The Food Safety and Standards Authority of India. Food businesses, including sellers of packaged food,
    need an FSSAI licence, and its number appears on the product page. [Catalog](catalog-and-search.md#what-a-good-product-page-needs)

Fulfilment
:   Everything between "order placed" and "handed to the courier": storing, picking, packing. **Platform
    fulfilment** (such as Fulfilled by Amazon) means the platform's warehouse does it for the seller.
    [Marketplace](marketplace-and-sellers.md#fulfilment-options)

## G

Gross margin
:   Selling price minus buying price. Atta bought at ₹205 and sold at ₹245: ₹40 gross margin.
    [Business models](business-models.md#1-the-inventory-model-we-buy-we-sell)

GRN (goods receipt note)
:   The record made when stock arrives and is checked. It's the moment stock enters the system.
    [Inventory](inventory-and-supply-chain.md#receiving-stock-grn-and-putaway)

GST (goods and services tax)
:   India's tax on sales. Consumer prices include it; the invoice shows how much of the price is tax.
    Rates depend on the item. [Pricing](pricing-tax-and-payments.md#gst-tax-inside-the-price)

GSTIN
:   A business's GST registration number. Most marketplace sellers need one. [Marketplace](marketplace-and-sellers.md#1-registration-and-kyc)

## H

Handling fee / platform fee
:   A small fee some apps add to every order to cover packing and operations. [Pricing](pricing-tax-and-payments.md#fees-platforms-add)

## I

Idempotency key
:   A unique id sent with an action, such as "pay", so repeating it (a double tap, a retry after a dropped
    connection) returns the same result instead of charging twice. [Order journey](order-journey.md#what-could-go-wrong-and-what-happens-then)

Input tax credit
:   GST a business has already paid on its purchases (including platform fees), which it can subtract
    from the GST it owes on its sales. [Marketplace](marketplace-and-sellers.md#getting-paid-a-worked-payout)

Inventory model
:   The platform buys stock, stores it, and sells it, earning the margin and carrying the risk of unsold
    goods. BigBasket's main model. [Business models](business-models.md#1-the-inventory-model-we-buy-we-sell)

## K

KYC (know your customer)
:   Checking a seller's identity and documents (PAN, GSTIN, bank account) before they can sell.
    [Marketplace](marketplace-and-sellers.md#1-registration-and-kyc)

## L

Ledger
:   A record of every rupee in and out, one row per movement. A seller's balance is the sum of their rows,
    so it can always be explained and checked. [Marketplace](marketplace-and-sellers.md#when-the-money-arrives)

Listing (offer)
:   One seller's offer to sell a SKU, at their price, with their stock. One SKU can have many listings on
    a marketplace. [Catalog](catalog-and-search.md#product-sku-listing-three-words-people-mix-up)

Loose item
:   Produce sold by approximate weight, such as "bananas, about 1 kg (5–7 pieces)". It has no MRP and is
    weighed when picked. [Catalog](catalog-and-search.md#loose-and-weighed-items)

## M

Markdown
:   A price cut on stock close to expiry, to sell it instead of throwing it away.
    [Inventory](inventory-and-supply-chain.md#perishables-the-hardest-part-of-groceries)

Marketplace model
:   Independent sellers list and sell through the platform, which owns no stock and earns commission and
    fees. Flipkart's and Amazon India's main model. [Business models](business-models.md#2-the-marketplace-model-they-sell-we-connect)

MDR (merchant discount rate)
:   The fee a merchant pays for accepting a digital payment. Currently zero for most UPI payments to
    merchants in India; about 1–2% for cards. [Pricing](pricing-tax-and-payments.md#other-ways-to-pay)

Mother warehouse
:   A large city-level warehouse that receives bulk stock and sends smaller loads to dark stores every day.
    [Inventory](inventory-and-supply-chain.md#from-factory-and-farm-to-the-doorstep)

MRP (maximum retail price)
:   The highest price, including taxes, printed on a packaged item in India. No one may sell above it.
    Atta: MRP ₹290, sold at ₹245. [Pricing](pricing-tax-and-payments.md#mrp-the-legal-ceiling)

## N

NPCI
:   The National Payments Corporation of India, which runs UPI and connects the banks behind each UPI
    payment. [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

## O

On hand
:   Units physically on the shelf in a store. [Inventory](inventory-and-supply-chain.md#how-stock-is-counted-on-hand-reserved-available)

Overselling
:   Selling more units than exist, for example when two people buy the last pack at the same moment.
    Prevented by locking the stock row during reservation, with a database rule as a backstop.
    [Inventory](inventory-and-supply-chain.md#how-stock-is-counted-on-hand-reserved-available)

OTP handover
:   The rider enters a 4-digit code from the customer's app to mark the order delivered, proving the right
    person received it. [Delivery](delivery-and-returns.md#tracking-and-handover)

## P

Paise
:   One hundredth of a rupee. Systems store money as whole paise (₹451.00 = `45100`) to avoid rounding
    errors. [Pricing](pricing-tax-and-payments.md#gst-tax-inside-the-price)

Payment gateway
:   The company (Razorpay, Cashfree, PayU…) that connects the platform to UPI, cards, and net banking, so
    the platform never handles card numbers or UPI PINs. [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

Payout
:   Money a marketplace pays a seller for their sales, after fees and withheld taxes, usually after the
    return window. ₹1,180 sale → ₹968.03 payout in the worked example. [Marketplace](marketplace-and-sellers.md#getting-paid-a-worked-payout)

Pick list
:   The list of items a picker collects for an order, sorted by shelf location so they walk one loop.
    [Order journey](order-journey.md#7-pick-and-pack-330630)

Pincode
:   India's 6-digit postal code. Fine for 2–5 day delivery; too coarse for 10-minute delivery, which uses
    delivery zones. Priya's pincode: 560034. [Delivery](delivery-and-returns.md#serviceability-can-we-deliver-here)

Putaway
:   Placing received stock in its shelf location (bin). [Inventory](inventory-and-supply-chain.md#receiving-stock-grn-and-putaway)

## Q

Quick commerce
:   Delivery in 10–30 minutes from dark stores near the customer, with a smaller range of items. Blinkit,
    Zepto, Swiggy Instamart, BB Now, Flipkart Minutes, Amazon Now. [Business models](business-models.md#3-quick-commerce-inventory-2-km-away)

## R

Reconciliation
:   Matching the platform's records against the bank's or gateway's, rupee for rupee, to catch missing or
    double payments. Also done for COD cash deposited by riders. [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

Refund
:   Money returned to the customer, by the same method they paid, or instantly to an app wallet. Partial
    refunds cover one item; full refunds cover a cancelled order. [Pricing](pricing-tax-and-payments.md#refunds)

Replenishment
:   Deciding how much stock to send each store. **Reorder = forecast sales + safety stock − (on hand + on
    the way).** Atta: 20 + 8 − 9 = 19 packs. [Inventory](inventory-and-supply-chain.md#replenishment-deciding-what-to-send-tomorrow)

Reserved stock
:   Units held for checkouts that haven't finished paying. Released after 10 minutes without payment.
    [Inventory](inventory-and-supply-chain.md#how-stock-is-counted-on-hand-reserved-available)

Return window
:   The days after delivery during which a customer can return an item. Seller payouts are held until it
    closes. [Marketplace](marketplace-and-sellers.md#when-the-money-arrives)

## S

Safety stock
:   Extra stock kept for busier-than-forecast days. [Inventory](inventory-and-supply-chain.md#replenishment-deciding-what-to-send-tomorrow)

Saga
:   A long process made of steps, where each step has an "undo" (compensation) in case a later step fails.
    Checkout is a saga: if the order can't be created after payment, the payment is refunded and the
    stock released. [Order journey](order-journey.md#4-checkout-the-moment-of-truth-300305)

Selling price
:   The price the customer actually pays for an item, at or below MRP. [Pricing](pricing-tax-and-payments.md#how-the-price-is-decided)

Serviceability
:   Whether an address can be delivered to, from which store, how fast, and in which slots.
    [Delivery](delivery-and-returns.md#serviceability-can-we-deliver-here)

Settlement
:   The payment gateway transferring collected money to the platform's bank account, usually the next
    working day (T+1), minus its fee. [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

Shrinkage
:   Stock that goes missing between the system and the shelf: damage, theft, mistakes. Tracked as a % of
    sales. [Inventory](inventory-and-supply-chain.md#counting-and-shrinkage)

SKU (stock keeping unit)
:   One sellable variant of a product: a specific size or pack, usually with its own barcode. "Atta, 5 kg
    pack" is one SKU; "Atta, 10 kg pack" is another. [Catalog](catalog-and-search.md#product-sku-listing-three-words-people-mix-up)

Slot
:   A delivery time window the customer chooses, such as "Tomorrow 7–9 am". Each slot has limited
    capacity, which is reserved at checkout. [Delivery](delivery-and-returns.md#slots-vs-instant)

Small-cart fee
:   An extra fee on very small orders, which otherwise lose money. [Pricing](pricing-tax-and-payments.md#fees-platforms-add)

Substitution
:   Replacing an out-of-stock item with an equivalent one, if the customer allowed it.
    [Inventory](inventory-and-supply-chain.md#substitutions)

Surge fee
:   An extra fee at peak times or in bad weather, mostly used to pay riders more when demand is high.
    [Pricing](pricing-tax-and-payments.md#fees-platforms-add)

## T

Taxable value
:   The part of a price that isn't tax: **price ÷ (1 + GST rate)**. Atta net paid ₹220.55 at 5% → taxable
    value ₹210.05, GST ₹10.50. [Pricing](pricing-tax-and-payments.md#gst-tax-inside-the-price)

TCS (tax collected at source, under GST)
:   A small percentage of a seller's sales that the marketplace collects and pays to the government in the
    seller's name; the seller can claim it back against their GST. [Marketplace](marketplace-and-sellers.md#getting-paid-a-worked-payout)

TDS under section 194-O
:   Income tax a marketplace withholds from a seller's sales and credits to the seller's PAN.
    [Marketplace](marketplace-and-sellers.md#getting-paid-a-worked-payout)

## U

Unit economics
:   Whether a single order (the "unit") makes or loses money once every cost it causes is counted. See
    *Contribution margin*. [Business models](business-models.md#unit-economics-does-one-order-make-money)

UPI (Unified Payments Interface)
:   India's instant bank-to-bank payment system. The customer approves a payment with a PIN in their UPI
    app. [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

## W

Waiting room
:   A queue page shown when too many people try to check out at once ("You're in line, about 2 minutes"),
    so the system stays up. [Scale](scale-and-sale-days.md)

Webhook
:   A message the payment gateway sends directly to the platform's server ("payment captured"). The
    platform trusts it over the customer's phone, and must ignore duplicates.
    [Pricing](pricing-tax-and-payments.md#how-a-upi-payment-moves-money)

Write-off
:   Removing stock from the system because it expired, was damaged, or was lost, so wastage shows up in
    the reports. [Inventory](inventory-and-supply-chain.md#every-change-is-a-movement)
