# Phase 9 · Flutter Mobile (Days 81–92)

<div class="gp-banner" markdown>
**Goal:** a customer app and a rider app for **Android and iOS** from one codebase each, in the stores'
test tracks. **Stack:** Flutter, Riverpod (state), go_router, Dio, freezed / json_serializable, and
OpenAPI-generated clients.
</div>

!!! tip "Start app store accounts on Day 81"
    A Google Play developer account and an Apple Developer Program membership can take days to approve.
    Apply on Day 81, not Day 92.

## Customer app (Days 81–88)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>81</span>

### Project architecture & flavors
- Feature-first folders (`features/catalog`, `features/cart`…), Riverpod, go_router, Dio with an auth interceptor.
- **Flavors:** dev / staging / prod with different API URLs and app ids.
- Generate API clients from the OpenAPI specs. Apply for the Play Console and Apple Developer accounts.

<div class="gp-done" markdown>**Done when:** the app runs on an Android emulator and an iOS simulator in the dev flavor.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>82</span>

### OTP login & location
- Phone-number screen → OTP screen (with SMS autofill on Android); tokens kept in secure storage, with refresh.
- Location permission → choose an address → serviceability check.

<div class="gp-done" markdown>**Done when:** log in on a real phone and see your store.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>83</span>

### Home & categories
- Home with banners, a category grid, and product carousels; pull-to-refresh.
- Cached network images and skeleton loaders.

<div class="gp-done" markdown>**Done when:** the home screen loads in under 1.5 s on a mid-range Android phone.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>84</span>

### Search, listing & product detail
- Search with suggestions and recent searches; a listing with filters.
- Product detail with a pack-size picker and an add-to-cart stepper.

<div class="gp-done" markdown>**Done when:** find a product and add it to the cart in 3 taps.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>85</span>

### Cart
- Floating cart bar, a cart screen with the price breakdown, and out-of-stock handling.
- Optimistic updates, rolled back on error.
- Poor-network handling: retries with backoff, cached catalog, offline banner.

<div class="gp-done" markdown>**Done when:** the cart stays in sync between the app and the website for the same user.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>86</span>

### Checkout & payment SDK
- Address, slot, and payment-method screens; the Razorpay Flutter SDK (UPI intent on Android).
- Handle the app being killed during payment: on resume, check the checkout status.

<div class="gp-done" markdown>**Done when:** a sandbox payment works on Android and iOS.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>87</span>

### Orders & live tracking
- Order list and detail; a tracking map (google_maps_flutter) with the rider marker over WebSocket.
- Cancel and reorder.

<div class="gp-done" markdown>**Done when:** watch the rider move on the map on a real phone.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>88</span>

### Push notifications & deep links
- Firebase Cloud Messaging: register the token with notification-service; foreground and background handling.
- Deep links (`grocery://order/123`, App Links / Universal Links) that open the right screen.

<div class="gp-done" markdown>**Done when:** tapping an 'Out for delivery' push opens the tracking screen.</div>
</div>

## Rider app (Days 89–90)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>89</span>

### Rider login & task list
- Rider OTP login (RIDER role); online/offline toggle.
- Assigned task card with the address, items, COD amount, and an Accept button.

<div class="gp-done" markdown>**Done when:** a rider gets and accepts a task assigned by the backend.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>90</span>

### Navigation, location & delivery
- Background location every 5 s while on a task (foreground service on Android, background modes on iOS).
- Open Google Maps navigation; Picked up → Arrived → enter the OTP → Delivered.

<div class="gp-done" markdown>**Done when:** a full delivery is done with the rider app only.</div>
</div>

## Quality & release (Days 91–92)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>91</span>

### Testing
- Unit tests for providers, widget tests for key screens, golden tests for the product card.
- `integration_test` for login → cart → checkout on an emulator in CI.
- Accessibility basics: semantic labels, contrast, large-font layouts.

<div class="gp-done" markdown>**Done when:** `flutter test` and the integration tests are green in CI.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>92</span>

### Store builds 📱
- App icons, splash screens, names, privacy policy URL, and data safety / privacy labels.
- Android: signing key, AAB → Play **internal testing**. iOS: certificates → **TestFlight**.
- Crash reporting (Firebase Crashlytics).
- **Forced update:** the app checks a minimum supported version at startup and blocks old versions.

<div class="gp-done" markdown>**Done when:** 📱 **both apps are installable** by testers from Play internal testing and TestFlight.</div>
</div>

