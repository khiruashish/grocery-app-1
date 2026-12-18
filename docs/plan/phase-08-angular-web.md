# Phase 8 · Angular Web (Days 71–80)

<div class="gp-banner" markdown>
**Goal:** a fast, SEO-friendly customer website and an admin console for ops. **Stack:** Angular
(standalone components, signals), Angular Material, SSR for product pages, Playwright for E2E tests.
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>71</span>

### Workspace, design system & auth
- Angular workspace with two apps (`customer-web`, `admin-console`) and a shared `ui` library.
- Theme (green and orange), typography, a product-card component, and a price component that formats paise as ₹.
- OIDC login with Keycloak (`angular-auth-oidc-client`) and an HTTP interceptor that adds the token and an `Idempotency-Key`.

<div class="gp-done" markdown>**Done when:** login works and the token reaches the gateway.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>72</span>

### Location picker, home & categories
- Location / pincode picker that calls serviceability; remember the chosen store.
- Home page: banners, category grid, and "popular near you".
- Category page with sub-category chips.

<div class="gp-done" markdown>**Done when:** a user sets a location and sees only the categories their store serves.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>73</span>

### Product listing & search
- Product grid with infinite scroll, filters, and sort.
- Search box with debounced autocomplete.
- Empty, loading, and error states for every list.

<div class="gp-done" markdown>**Done when:** searching for 'atta' shows results in under 1 second.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>74</span>

### Product detail page (SSR)
- Image gallery, pack-size selector, MRP vs price with % off, and an add-to-cart stepper.
- Server-side rendering + meta tags so product pages are indexed by Google.

<div class="gp-done" markdown>**Done when:** Lighthouse SEO ≥ 90 and Performance ≥ 80 on a product page.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>75</span>

### Cart
- Cart drawer and cart page with a live total breakdown (items, GST, delivery fee).
- Signal-based cart store kept in sync with cart-service; guest cart → login merge.

<div class="gp-done" markdown>**Done when:** updating a quantity changes the total within 300 ms.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>76</span>

### Checkout & payment
- Address select/add on a map, slot picker, and payment-method choice.
- Open the Razorpay checkout; poll or subscribe to the checkout status; success and failure pages.
- Handle a double-click and a page refresh safely (same Idempotency-Key).

<div class="gp-done" markdown>**Done when:** a full sandbox payment works from the browser.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>77</span>

### Orders & tracking
- Order history, order detail, invoice download, and reorder.
- Live tracking page with the rider on a map (WebSocket) and a status timeline.

<div class="gp-done" markdown>**Done when:** the customer watches an order move to DELIVERED live.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>78</span>

### Admin console: catalog, stock & pricing
- Product/SKU forms with image upload, CSV bulk upload, and stock receiving per store.
- Price editor; zone editor (draw a polygon on a map).

<div class="gp-done" markdown>**Done when:** an ops user adds a new product, prices it, stocks it, and it appears on the site.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>79</span>

### Admin console: orders & ops
- Live order queue per store (CONFIRMED → PACKING → READY), and pick lists.
- Order lookup, cancel, and refund; role-based menus (OPS vs ADMIN).
- Partial fulfilment: an item short at picking is removed and **partially refunded** automatically; customer lookup and block.

<div class="gp-done" markdown>**Done when:** a store worker can run a shift using only the admin console.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>80</span>

### E2E tests, performance & deploy 🌐
- Playwright E2E tests: login → search → cart → checkout (sandbox) → track.
- Bundle budgets, lazy-loaded routes, and image CDN URLs.
- Dockerfile (nginx/SSR node) and a CI job.

<div class="gp-done" markdown>**Done when:** 🌐 **the web app is usable** and E2E tests are green in CI.</div>
</div>

