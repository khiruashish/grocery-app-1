# Solution · Phase 8 · Angular Web (Days 71–80)

<div class="gp-banner" markdown>
**Angular** (latest), standalone components, **signals** for state, Angular Material, SSR for the customer site.
One workspace: `customer-web`, `admin-console`, and a shared `ui` library. Generate typed API clients from the Day 14 OpenAPI files.
</div>

## Day 71 · Workspace, design system & auth

**Features:** platform / enabling work (no catalog feature)

```bash
cd apps/web && npx ng add @angular/material && npm i angular-auth-oidc-client
```

```bash
npx @openapitools/openapi-generator-cli generate -i ../../contracts/catalog.openapi.yaml -g typescript-angular -o projects/ui/src/api/catalog
```

```typescript title="projects/ui/src/lib/rupee.pipe.ts"
@Pipe({ name: 'rupee', standalone: true })
export class RupeePipe implements PipeTransform {
  private fmt = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });
  transform(paise: number | null | undefined): string { return paise == null ? '' : this.fmt.format(paise / 100); }
}
```

```typescript title="app.config.ts"
export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes, withComponentInputBinding()),
    provideHttpClient(withFetch(), withInterceptors([authInterceptor(), idempotencyInterceptor])),
    provideAuth({ config: { authority: 'http://localhost:8180/realms/grocery', clientId: 'customer-web',
      redirectUrl: window.location.origin, scope: 'openid profile offline_access', responseType: 'code',
      silentRenew: true, useRefreshToken: true, secureRoutes: ['/api/'] } }),
  ],
};
export const idempotencyInterceptor: HttpInterceptorFn = (req, next) =>
  ['POST', 'PUT', 'PATCH'].includes(req.method) && !req.headers.has('Idempotency-Key')
    ? next(req.clone({ setHeaders: { 'Idempotency-Key': crypto.randomUUID() } })) : next(req);
```

!!! success "Verify"
    Log in through Keycloak; the network tab shows `Authorization: Bearer …` on `/api/` calls.

## Day 72 · Location picker, home & categories

**Features:** `CUS-022`

```typescript title="store.service.ts (signals)"
@Injectable({ providedIn: 'root' })
export class StoreContext {
  private http = inject(HttpClient);
  readonly store = signal<Resolution | null>(JSON.parse(localStorage.getItem('store') ?? 'null'));
  readonly eta = computed(() => this.store()?.etaMinutes);
  resolve(lat: number, lng: number) {
    return this.http.get<Resolution>('/api/v1/serviceability', { params: { lat, lng } })
      .pipe(tap(r => { this.store.set(r); localStorage.setItem('store', JSON.stringify(r)); }));
  }
}
```

```html title="home.component.html"
@if (store.store(); as s) {
  <header class="eta">Delivery in {{ s.etaMinutes }} min</header>
  <app-banner-carousel [banners]="banners()" />
  <section class="grid">
    @for (c of categories(); track c.id) { <app-category-tile [category]="c" /> }
  </section>
} @else { <app-location-picker /> }
```

!!! success "Verify"
    Changing the location reloads categories for the new store (CUS-022).

## Day 73 · Product listing & search

**Features:** platform / enabling work (no catalog feature)

```typescript title="search box with debounce"
readonly q = signal('');
readonly suggestions = toSignal(toObservable(this.q).pipe(
  debounceTime(200), map(v => v.trim()), distinctUntilChanged(), filter(v => v.length >= 2),
  switchMap(v => this.api.suggest(v).pipe(catchError(() => of([]))))), { initialValue: [] });
```

Use `@angular/cdk/scrolling` virtual scroll for long lists. Every list needs **loading**, **empty**, and **error** states.

!!! success "Verify"
    Typing "atta" shows suggestions within 1 s, with only one HTTP call per pause.

## Day 74 · Product detail page (SSR)

**Features:** `PLT-010`

```typescript title="product.component.ts"
export class ProductComponent {
  slug = input.required<string>();                      // from the route via withComponentInputBinding
  private meta = inject(Meta); private title = inject(Title);
  product = resource({ params: () => this.slug(), loader: ({ params }) => this.api.bySlug(params) });
  constructor() {
    effect(() => { const p = this.product.value(); if (!p) return;
      this.title.setTitle(`${p.name} – Buy online | AppName`);
      this.meta.updateTag({ name: 'description', content: p.description.slice(0, 155) }); });
  }
}
```

Add JSON-LD `Product` structured data and a `sitemap.xml` generated nightly from the catalog (PLT-010).

!!! success "Verify"
    `curl localhost:4000/p/amul-taaza-milk | grep '<title>'` shows the product name (server-rendered). Lighthouse SEO ≥ 90.

## Day 75 · Cart

**Features:** platform / enabling work (no catalog feature)

```typescript title="cart.store.ts"
@Injectable({ providedIn: 'root' })
export class CartStore {
  private api = inject(CartApi);
  readonly cart = signal<CartView | null>(null);
  readonly count = computed(() => this.cart()?.lines.reduce((n, l) => n + l.qty, 0) ?? 0);
  setQty(skuId: string, qty: number) {
    const before = this.cart();
    this.cart.update(c => c && optimisticSet(c, skuId, qty));            // instant UI
    this.api.setQty(skuId, qty).subscribe({ next: v => this.cart.set(v), error: () => this.cart.set(before) });
  }
}
```

!!! success "Verify"
    Quantity changes update the bill within 300 ms, and the cart rolls back when the API fails.

## Day 76 · Checkout & payment

**Features:** `CUS-080`

```typescript title="checkout.component.ts (Razorpay checkout.js)"
async pay(co: CheckoutDto) {
  await loadScript('https://checkout.razorpay.com/v1/checkout.js');
  const rzp = new (window as any).Razorpay({
    key: environment.razorpayKeyId, order_id: co.razorpayOrderId, amount: co.totalPaise, currency: 'INR',
    name: 'AppName', prefill: { contact: this.user.phone() },
    handler: () => this.router.navigate(['/checkout', co.id, 'status']),     // status page polls the backend
    modal: { ondismiss: () => this.router.navigate(['/checkout', co.id, 'status']) },
  });
  rzp.open();
}
```

The status page polls `GET /checkouts/{id}` every 2 s (max 60 s). **The backend decides success**, never the browser callback.
Keep one Idempotency-Key per checkout attempt in `sessionStorage`, so a refresh doesn't create a second checkout.

!!! success "Verify"
    A full sandbox payment works, and pressing F5 during payment doesn't create a duplicate order.

## Day 77 · Orders & tracking

**Features:** platform / enabling work (no catalog feature)

```typescript title="live tracking with SSE"
// EventSource can't send an Authorization header, so get a one-time, 60-second stream ticket first
// (POST /api/v1/track/{orderId}/ticket, JWT-authenticated). Never put the access token in a URL: URLs get logged.
track(orderId: string, ticket: string): Observable<Loc> {
  return new Observable(sub => {
    const es = new EventSource(`/api/v1/track/${orderId}?ticket=${ticket}`);
    es.addEventListener('location', e => sub.next(JSON.parse((e as MessageEvent).data)));
    es.onerror = () => { es.close(); sub.error('stream closed'); };
    return () => es.close();
  });   // on error: fetch a new ticket, then reconnect
}
```

Map: Google Maps JavaScript API (`@angular/google-maps`) with a rider marker and the drop pin.

!!! success "Verify"
    While `e2e-deliver.sh` runs, the marker moves and the timeline reaches "Delivered".

## Day 78 · Admin console: catalog, stock & pricing

**Features:** `ADM-004`

```typescript title="typed reactive form"
form = this.fb.nonNullable.group({
  name: ['', [Validators.required, Validators.maxLength(120)]],
  categoryId: ['', Validators.required],
  foodType: <'VEG' | 'NON_VEG' | 'EGG' | 'NA'>'VEG',
  skus: this.fb.array([this.skuGroup()]),
});
```

- Image upload: get a presigned URL (Day 31), then `PUT` the file directly to S3/MinIO.
- **Bulk CSV upload** (ADM-004): parse with `papaparse`, preview the rows, and highlight errors before submitting.
- Zone editor: `@angular/google-maps` drawing tools → GeoJSON → `POST /admin/zones`.

!!! success "Verify"
    Create a product, price it, stock it, and publish it: it shows on the customer site.

## Day 79 · Admin console: orders & ops

**Features:** `CUS-121`, `OPS-007`, `OPS-008`, `OPS-009`, `ADM-010`, `ADM-011`

```typescript title="live order queue (poll 5 s, or SSE)"
orders = toSignal(timer(0, 5000).pipe(switchMap(() => this.api.queue(this.storeId(), ['CONFIRMED', 'PACKING']))), { initialValue: [] });
```

- Pick list grouped by aisle/bin; mark each line picked, or **short** → partial fulfilment with an automatic partial refund (CUS-121).
- Print the bag label: order number + QR code (`angularx-qrcode`) + item count.
- Role-based menu: `@if (auth.hasRole('ADMIN')) { … }`. The backend enforces it too.

!!! success "Verify"
    A store worker moves an order CONFIRMED → PACKING → READY_FOR_PICKUP using only the console.

## Day 80 · E2E tests, performance & deploy

**Features:** platform / enabling work (no catalog feature)

```typescript title="e2e/order.spec.ts (Playwright)"
test('customer places a COD order', async ({ page }) => {
  await loginAs(page, '9876543210');
  await page.getByPlaceholder('Search').fill('milk');
  await page.getByRole('button', { name: 'Add' }).first().click();
  await page.getByRole('link', { name: /cart/i }).click();
  await page.getByRole('button', { name: 'Checkout' }).click();
  await page.getByLabel('Cash on delivery').check();
  await page.getByRole('button', { name: 'Place order' }).click();
  await expect(page.getByText(/Order GR-\d{4}-\d{6} confirmed/)).toBeVisible({ timeout: 15000 });
});
```

```json title="angular.json budgets"
"budgets": [{ "type": "initial", "maximumWarning": "500kB", "maximumError": "1MB" }]
```

!!! success "Verify"
    🌐 Playwright is green in CI, and Lighthouse Performance ≥ 80 on mobile.
