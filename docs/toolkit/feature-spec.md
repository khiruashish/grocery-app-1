# Feature Spec Template

One per user story. Put it in the GitHub issue body or in `docs/specs/`.

```markdown
## Story
As a <persona>, I want <capability>, so that <benefit>.

## Acceptance criteria (Given / When / Then)
1. Given a logged-in customer with 2 items in the cart,
   When they apply a valid coupon,
   Then the discount shows per line and the total is reduced.
2. ...

## Edge cases
- Out of stock during checkout
- Same request sent twice (Idempotency-Key)
- Network drops on mobile

## Services touched
- cart (API change), pricing (new rule), promotion (new endpoint)

## API / event changes
- POST /api/v1/cart/coupon   → 200 / 404 problem / 409 problem
- Event: promotion.coupon.redeemed.v1

## Data changes
- Flyway V7__coupon_redemption.sql

## Tests
- UNIT: discount allocation rounding
- IT (Testcontainers): redeem under concurrency (cap not exceeded)
- E2E: apply coupon on web and mobile

## Out of scope
- Stacking more than one coupon
```
