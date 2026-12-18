# Week 21 · Platform & login

<div class="gp-banner" markdown>
**The first week after launch.** Fix what launch uncovered, then add the platform switches every later week
depends on: **feature flags** (every growth feature ships behind one), **maintenance mode**, and more ways
to log in.
</div>

| | |
|---|---|
| **Type** | Growth theme (extends MVP services) |
| **Service** | `identity-service`, `api-gateway`, platform libraries |
| **Build** | Week 21 |
| **Owns** | nothing new; adds feature flags, remote config, and login methods |
| **Database** | PostgreSQL `identity` (new tables), Redis (flag cache) |
| **Depends on** | Keycloak / Cognito identity providers |
| **Jira epic** | `TH-platform` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| ADM-019 | Feature flags and remote config | Given a flag `promotions` at 10%, when users open the app, then about 10% see the feature, each user consistently, and an admin can change the percentage without a deploy |
| ADM-021 | Maintenance mode | Given an admin turns on maintenance mode, when anyone calls the API, then the gateway returns 503 with a friendly message and a retry time, except for admin and health endpoints |
| CUS-004 | Email login / magic link | Given a customer with a verified email, when they request a magic link, then a single-use link valid for 15 minutes logs them in to the same account |
| CUS-005 | Google and Apple sign-in | Given a customer, when they choose Google or Apple, then they are signed in; if the verified email matches an existing account, they link to it after an OTP check |

## Data model

```sql title="identity: V7__flags_and_login.sql (new migration; earlier ones unchanged)"
CREATE TABLE feature_flag (key TEXT PRIMARY KEY, enabled BOOLEAN NOT NULL, rollout_pct SMALLINT NOT NULL DEFAULT 0,
  rules JSONB NOT NULL DEFAULT '{}', updated_by UUID, updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE remote_config (key TEXT PRIMARY KEY, value JSONB NOT NULL);   -- minVersion, latestVersion, maintenance
CREATE TABLE external_identity (provider TEXT NOT NULL, subject TEXT NOT NULL, user_id UUID NOT NULL,
  PRIMARY KEY (provider, subject));
CREATE TABLE magic_link (token_hash TEXT PRIMARY KEY, user_id UUID NOT NULL, expires_at TIMESTAMPTZ NOT NULL, used_at TIMESTAMPTZ);
```

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Launch fixes
- Triage launch bugs by impact (orders lost > money wrong > UX); fix the top 10 with regression tests.
- Review dashboards and alerts that fired in launch week; tune noisy ones.

<div class="gp-done" markdown>**Done when:** no open launch bug is marked High, and every fix has a test.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Feature flags & remote config
- Flag table + Redis cache (or OpenFeature with flagd); consistent bucketing by user id; Java, Angular, and Flutter clients.
- Remote config for forced update (min version) and app settings; admin screen.

**Features:** ADM-019

<div class="gp-done" markdown>**Done when:** changing a flag in the console changes app behaviour within a minute, with no deploy.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Maintenance mode
- Gateway filter reads the `maintenance` config; returns 503 + `Retry-After` and a ProblemDetail; admin and health routes pass.
- Apps show a maintenance screen.

**Features:** ADM-021

<div class="gp-done" markdown>**Done when:** turning maintenance on blocks customer APIs and the apps show the maintenance screen.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Email magic link
- Verified email on the profile; magic link token (hashed, single use, 15 minutes) sent by notification.

**Features:** CUS-004

<div class="gp-done" markdown>**Done when:** a magic link logs in once and fails the second time.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Google & Apple sign-in
- Keycloak identity providers (or Cognito federation); account linking by verified email with an OTP step-up.
- Apple sign-in is required on iOS if other social logins are offered.

**Features:** CUS-005

<div class="gp-done" markdown>**Done when:** Google and Apple sign-in work on both apps and link to an existing phone account after OTP.</div>
</div>

## Jira

Epic `TH-platform` · one story per feature · stories `TH-platform-T1` … `T5` with sub-tasks. Labels:
`growth`, `svc-identity`, `svc-api-gateway`, `week-21`, `sprint-11`.
