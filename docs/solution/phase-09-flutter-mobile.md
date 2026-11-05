# Solution · Phase 9 · Flutter Mobile (Days 81–92)

<div class="gp-banner" markdown>
Flutter (stable) · **Riverpod** for state · **go_router** · **Dio** · **freezed / json_serializable** ·
`flutter_secure_storage` · `google_maps_flutter` · `razorpay_flutter` · `firebase_messaging`. Use the same
structure for the customer app and the rider app.
</div>

## Day 81 · Project architecture & flavors

**Features:** `CUS-013`

```text
lib/
├── main_dev.dart  main_staging.dart  main_prod.dart     # one entry point per flavor
├── app/          router.dart, theme.dart (light + dark: CUS-013), env.dart
├── core/         api/ (dio, interceptors), storage/, analytics/, errors/
└── features/
    ├── auth/        data/ domain/ presentation/
    ├── location/  catalog/  search/  cart/  checkout/  orders/  tracking/  profile/
```

```yaml title="pubspec.yaml (dependencies)"
dependencies:
  flutter_riverpod: any        # pin exact versions: `flutter pub add <pkg>` writes them for you
  go_router: any
  dio: any
  freezed_annotation: any
  json_annotation: any
  flutter_secure_storage: any
  cached_network_image: any
  google_maps_flutter: any
  geolocator: any
  razorpay_flutter: any
  firebase_core: any
  firebase_messaging: any
  firebase_crashlytics: any
  firebase_analytics: any
dev_dependencies:
  build_runner: any
  freezed: any
  json_serializable: any
```

```dart title="lib/main_dev.dart"
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await bootstrap(Env(apiBase: 'http://10.0.2.2:8080', flavor: Flavor.dev));
}
```

```bash
flutter run --flavor dev -t lib/main_dev.dart
```

Set up Android `productFlavors` in `android/app/build.gradle.kts` and iOS schemes for dev/staging/prod (or use `flutter_flavorizr`).
**Apply for the Play Console and Apple Developer accounts today.**

!!! success "Verify"
    The dev flavor runs on an Android emulator and an iOS simulator with different app ids.

## Day 82 · OTP login & location

**Features:** `CUS-001`, `CUS-003`, `CUS-009`

```dart title="core/api/auth_interceptor.dart"
class AuthInterceptor extends QueuedInterceptor {          // queued: only one refresh at a time
  AuthInterceptor(this._tokens, this._refresh);
  final TokenStore _tokens; final Future<bool> Function() _refresh;
  @override
  void onRequest(RequestOptions o, RequestInterceptorHandler h) async {
    final t = await _tokens.access();
    if (t != null) o.headers['Authorization'] = 'Bearer $t';
    h.next(o);
  }
  @override
  void onError(DioException e, ErrorInterceptorHandler h) async {
    if (e.response?.statusCode == 401 && await _refresh()) {
      final retry = await Dio().fetch(e.requestOptions..headers['Authorization'] = 'Bearer ${await _tokens.access()}');
      return h.resolve(retry);
    }
    h.next(e);
  }
}
```

```dart title="location → store"
final pos = await Geolocator.getCurrentPosition();
final res = await ref.read(serviceabilityApiProvider).resolve(pos.latitude, pos.longitude);
ref.read(storeProvider.notifier).state = res;            // drives catalog queries everywhere
```

OTP autofill (CUS-003): use the `sms_autofill` / SMS Retriever API on Android, and `AutofillHints.oneTimeCode` on iOS.

!!! success "Verify"
    On a real phone: log in, allow location, and see "Delivery in N min".

## Day 83 · Home & categories

**Features:** platform / enabling work (no catalog feature)

```dart title="features/catalog/presentation/home_screen.dart"
class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final home = ref.watch(homeProvider);
    return RefreshIndicator(
      onRefresh: () => ref.refresh(homeProvider.future),
      child: home.when(
        loading: () => const HomeSkeleton(),
        error: (e, _) => ErrorRetry(onRetry: () => ref.invalidate(homeProvider)),
        data: (h) => CustomScrollView(slivers: [
          SliverToBoxAdapter(child: BannerCarousel(h.banners)),
          SliverGrid.count(crossAxisCount: 4, children: [for (final c in h.categories) CategoryTile(c)]),
          for (final rail in h.rails) SliverToBoxAdapter(child: ProductRail(rail)),
        ]),
      ),
    );
  }
}
```

!!! success "Verify"
    Flutter DevTools shows the first frame in under 1.5 s (profile mode, mid-range Android).

## Day 84 · Search, listing & product detail

**Features:** `CUS-042`

```dart
final searchProvider = FutureProvider.autoDispose.family<SearchResult, String>((ref, q) async {
  final link = ref.keepAlive();                       // cache for 60 s
  Timer(const Duration(seconds: 60), link.close);
  var cancelled = false;
  ref.onDispose(() => cancelled = true);              // user typed again → this query is disposed
  await Future<void>.delayed(const Duration(milliseconds: 250));   // debounce
  if (cancelled) throw StateError('cancelled');
  return ref.read(searchApiProvider).search(q, storeId: ref.read(storeProvider)!.storeId);
});
```

Recent searches (CUS-042): keep the last 10 queries in `shared_preferences`.

!!! success "Verify"
    Find a product and add it to the cart in 3 taps.

## Day 85 · Cart

**Features:** `PLT-017`

```dart title="optimistic cart notifier"
class CartNotifier extends AsyncNotifier<CartView> {
  @override
  Future<CartView> build() => ref.read(cartApiProvider).get();
  Future<void> setQty(String skuId, int qty) async {
    final before = state.value!;
    state = AsyncData(before.withQty(skuId, qty));                   // instant UI
    try { state = AsyncData(await ref.read(cartApiProvider).setQty(skuId, qty)); }
    catch (_) { state = AsyncData(before); showToast('Could not update cart'); }
  }
}
```

Poor networks (PLT-017): `connectivity_plus` shows an offline banner, Dio retries GETs with backoff, and the last catalog is cached on disk.

!!! success "Verify"
    Change a quantity on the phone; the website cart shows the same quantity after a refresh.

## Day 86 · Checkout & payment SDK

**Features:** platform / enabling work (no catalog feature)

```dart
final _rzp = Razorpay();
void pay(CheckoutDto co) {
  _rzp.on(Razorpay.EVENT_PAYMENT_SUCCESS, (_) => context.go('/checkout/${co.id}/status'));
  _rzp.on(Razorpay.EVENT_PAYMENT_ERROR, (_) => context.go('/checkout/${co.id}/status'));
  _rzp.open({'key': env.razorpayKey, 'order_id': co.razorpayOrderId, 'amount': co.totalPaise,
             'name': 'AppName', 'prefill': {'contact': user.phone}});
}
```

```dart title="app killed mid-payment: check on resume"
@override
void didChangeAppLifecycleState(AppLifecycleState s) {
  if (s == AppLifecycleState.resumed && pendingCheckoutId != null) ref.invalidate(checkoutStatusProvider(pendingCheckoutId!));
}
```

!!! success "Verify"
    A sandbox UPI payment succeeds on Android, and a card payment succeeds on iOS.

## Day 87 · Orders & live tracking

**Features:** platform / enabling work (no catalog feature)

```dart
GoogleMap(
  initialCameraPosition: CameraPosition(target: drop, zoom: 15),
  markers: {
    Marker(markerId: const MarkerId('drop'), position: drop),
    if (rider != null) Marker(markerId: const MarkerId('rider'), position: rider, icon: riderIcon, rotation: heading),
  },
)
```

Stream the location with SSE: an `http` client reading `text/event-stream` lines, or the `eventsource` package with a one-time ticket (see Day 77).
Add your Google Maps API keys to `AndroidManifest.xml` and `AppDelegate.swift`, restricted by package name or bundle id.

!!! success "Verify"
    The rider marker moves smoothly during `e2e-deliver.sh`.

## Day 88 · Push notifications & deep links

**Features:** `CUS-061`, `PLT-009`

```dart
await FirebaseMessaging.instance.requestPermission();
final token = await FirebaseMessaging.instance.getToken();
await ref.read(notificationApiProvider).registerDevice(token!, Platform.isIOS ? 'IOS' : 'ANDROID');
FirebaseMessaging.onMessageOpenedApp.listen((m) => router.go(m.data['deeplink'] ?? '/'));
```

```dart title="go_router: deep-link routes"
GoRoute(path: '/order/:id', builder: (c, s) => OrderDetailScreen(id: s.pathParameters['id']!)),
GoRoute(path: '/p/:slug', builder: (c, s) => ProductScreen(slug: s.pathParameters['slug']!)),   // CUS-061 share
```

App Links: host `/.well-known/assetlinks.json` (Android) and `/.well-known/apple-app-site-association` (iOS) on your web domain.

!!! success "Verify"
    Tapping an "Out for delivery" push opens the tracking screen, and a shared product link opens the product screen.

## Day 89 · Rider login & task list

**Features:** `RID-004`

The rider app is a second Flutter project that reuses `core/` (copy it, or create a shared Dart package `packages/grocery_core`).

```dart
final tasksProvider = StreamProvider<List<RiderTask>>((ref) async* {
  final api = ref.read(riderApiProvider);
  yield await api.myTasks();
  await for (final _ in FirebaseMessaging.onMessage.where((m) => m.data['type'] == 'TASK_ASSIGNED')) {
    yield await api.myTasks();                        // loud alert via a high-priority notification channel
  }
});
```

!!! success "Verify"
    The backend assigns a task; the rider phone rings and shows the task card.

## Day 90 · Navigation, location & delivery

**Features:** `RID-006`

```dart title="background location while on a task"
final settings = Platform.isAndroid
    ? AndroidSettings(accuracy: LocationAccuracy.high, distanceFilter: 10, intervalDuration: const Duration(seconds: 5),
        foregroundNotificationConfig: const ForegroundNotificationConfig(notificationTitle: 'On delivery', notificationText: 'Sharing location'))
    : AppleSettings(accuracy: LocationAccuracy.high, distanceFilter: 10, allowBackgroundLocationUpdates: true, showBackgroundLocationIndicator: true);
_sub = Geolocator.getPositionStream(locationSettings: settings)
    .listen((p) => api.postLocation(task.id, p.latitude, p.longitude));
```

Open navigation: `launchUrl(Uri.parse('google.navigation:q=${lat},${lng}&mode=d'))` (Android), or an Apple/Google Maps URL on iOS.
Background location needs a **Play Console declaration** and an iOS `UIBackgroundModes: location` justification.

!!! success "Verify"
    Do a full delivery from the rider app: accept → picked up → arrived → OTP → delivered.

## Day 91 · Testing

**Features:** `PLT-011`

```dart title="test/cart_notifier_test.dart"
test('rolls back on API error', () async {
  final container = ProviderContainer(overrides: [cartApiProvider.overrideWithValue(FailingCartApi(initial: cartWith(2)))]);
  await container.read(cartProvider.future);
  await container.read(cartProvider.notifier).setQty('sku1', 3);
  expect(container.read(cartProvider).value!.qty('sku1'), 2);
});
```

```bash
flutter test && flutter test integration_test -d emulator-5554
```

Golden test for `ProductCard` in light and dark themes. Accessibility (PLT-011): `Semantics` labels on icon buttons, and test at text scale 2.0.

!!! success "Verify"
    Unit, widget, golden, and integration tests are green in CI.

## Day 92 · Store builds

**Features:** `ADM-020`, `PLT-008`

```bash title="Android (AAB → Play internal testing)"
keytool -genkey -v -keystore upload-keystore.jks -keyalg RSA -keysize 2048 -validity 10000 -alias upload
flutter build appbundle --flavor prod -t lib/main_prod.dart
```

```bash title="iOS (→ TestFlight)"
flutter build ipa --flavor prod -t lib/main_prod.dart --export-options-plist=ios/ExportOptions.plist
xcrun altool --upload-app -f build/ios/ipa/*.ipa -t ios --apiKey <KEY_ID> --apiIssuer <ISSUER_ID>
```

```dart title="forced update (ADM-020)"
final cfg = await api.appConfig();                     // GET /api/v1/app-config → {minVersion: "1.2.0", latest: "1.3.1"}
if (Version.parse(packageInfo.version) < Version.parse(cfg.minVersion)) router.go('/force-update');
```

Checklist: app icon (`flutter_launcher_icons`), splash (`flutter_native_splash`), privacy policy URL, Play **Data safety**
form, Apple **privacy nutrition labels**, and Crashlytics enabled in prod (PLT-008).

!!! success "Verify"
    📱 Testers install from Play internal testing and TestFlight, and a test crash appears in Crashlytics.
