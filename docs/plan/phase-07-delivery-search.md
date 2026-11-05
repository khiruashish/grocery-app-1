# Phase 7 · Delivery, Notifications & Search (Days 61–70)

<div class="gp-banner" markdown>
**Goal:** the order reaches the customer's door, the customer is told at every step, and search
works well enough that people find what they want.
</div>

## delivery-service (Days 61–65)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>61</span>

### Delivery schema & riders
- `rider` (linked to an identity user and a home store), `delivery_task`, and `rider_shift`.
- Rider online/offline status kept in Redis.

<div class="gp-done" markdown>**Done when:** riders can be created and toggled online/offline.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>62</span>

### Rider assignment
- Consume `order.status-changed` (READY_FOR_PICKUP) and create a task.
- Assign the nearest online, free rider (Redis GEO), with a retry and an ops alert if no rider is free.

<div class="gp-done" markdown>**Done when:** an order is auto-assigned to the nearest free rider within 30 seconds.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>63</span>

### Rider task APIs & live location
- Accept, picked-up, and arrived actions on the task.
- The rider app sends its location every 5 seconds; customers subscribe over WebSocket / SSE (WebFlux).

<div class="gp-done" markdown>**Done when:** a customer sees the rider moving on a test page.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>64</span>

### Proof of delivery & COD
- The customer gets a 4-digit OTP, and the rider enters it to complete the delivery.
- Record cash collected for COD orders.

<div class="gp-done" markdown>**Done when:** a wrong OTP is rejected; a correct OTP marks the order DELIVERED.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>65</span>

### Delivery tests & first delivered order 🛵
- Publish `delivery.task.assigned`, `picked-up`, and `delivered`; the order consumes them.
- Run the E2E test from checkout through delivery.

<div class="gp-done" markdown>**Done when:** 🛵 **first delivered order**, end to end.</div>
</div>

## notification-service (Days 66–67)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>66</span>

### Templates & event consumers
- `template` (per event, channel, and language — English/Hindi), `notification`, `device_token`.
- Consume order and delivery events and render the templates.

<div class="gp-done" markdown>**Done when:** placing an order stores a 'confirmed' notification.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>67</span>

### Channels: SMS, push, email
- Adapters for an SMS provider, Firebase Cloud Messaging, and email (Mailpit locally), with retries and a DLQ.
- Respect user preferences and quiet hours.

<div class="gp-done" markdown>**Done when:** a push notification arrives on a real phone.</div>
</div>

## Search (Days 68–70)

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>68</span>

### Index products in OpenSearch
- An index mapping with an analyzer for Indian product names ("atta", "aata"), synonyms, and edge n-grams for autocomplete.
- Consume catalog, pricing, and inventory events to build the search documents.

<div class="gp-done" markdown>**Done when:** the index fills from events and updates within 5 seconds of a change.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>69</span>

### Search API
- `GET /search?q=` with fuzzy matching and filters (brand, price, in stock at *my* store); `GET /search/suggest?q=`.
- Boost results by in-stock status and popularity.

<div class="gp-done" markdown>**Done when:** searching 'amul milk' returns Amul milk SKUs first.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>DAY</small>70</span>

### Relevance tests & review
- A golden set of 50 queries with expected top results.
- **Review:** is the backend MVP complete? List any gaps for Phase 10.

<div class="gp-done" markdown>**Done when:** the full MVP backend is done; demo it to someone.</div>
</div>

