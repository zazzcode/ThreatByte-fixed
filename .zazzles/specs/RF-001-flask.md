# RF-001 Flask and token library update

The application owner is reviewing a dependency proposal. PyPI entries
include GHSA-68rp-wp8r-4726 for Flask and GHSA-ffc3-869f-jxw9 for PyJWT.
The native preview proposes Flask 3.1.3, Werkzeug 3.1.9 and Requests
2.33.0. It leaves PyJWT 2.8.0 because one advisory lacks a fix version.

## Decision under test

Compare that preview with the same pins plus PyJWT 2.15.0. Prefer the
second option if the application still imports and the existing token
claims and error paths work. Keep Flask-RESTX unchanged unless an import
or API compatibility test demonstrates a need. An alternative is to retain
Flask 2 and accept its outstanding advisory while updating compatible pins.
It leaves the framework issue unresolved.

The web routes and REST resources share Flask startup and request parsing.
Flask 3 can reject a non-JSON content type with 415 where Flask 2 returned
400. Preserve rejection and record the observed status for owner review.
Keep the existing issued token payload, signing configuration, route names,
persistence and templates unchanged. Refresh only the base image in the Dockerfile. Do not alter
access policy or weaken validation. Reopen design review for caller edits.

## Verification and rollback

Install each set in clean environments. Check resolved versions and edges,
exercise startup, an ordinary page, an expected rejection and token handling
with synthetic data, and prove an incorrect expectation fails. Compare the
same cases with the original, retaining baseline failures. Run separate
production and all dependency audits. Report unclassified advisories and
gaps in runner and container coverage. Require owner verification of the
deployed runtime and affected clients before rollout. Revert the pin update
and rebuild the previous image to roll back. No data migration is required.

## Caller cases

Use the Flask test client and a temporary synthetic database. Keep the
same case IDs across profiles and proposals. In server/api/v1/api_v1.py
cover these paths alongside the web index page (WEB, 200).

- LOGIN checks UserLogin.post with valid JSON (200, issued username and
  expiry), missing fields (400), rejected credentials (401) and non-JSON
  (record 400 or 415). A token_required decode check is helper-only.
  Its decorators are inactive on the routes.
- PROFILE checks UserProfileUpdate.post with an authenticated synthetic
  session and valid JSON (200), then missing session and mismatched user
  rejection. Confirm the failure leaves the fixture unchanged.
- PHOTO checks ProfilePicture.post with a stubbed Requests response
  (valid image 200, wrong format and failed fetch 400). Prevent all real
  outbound calls and confine writes to the disposable fixture.
- CONTROL changes an expected success code and must fail the run.

## Python lifecycle

On December 12, 2026 the [CPython schedule](https://devguide.python.org/versions/)
lists Python 3.10 as end of life. Requests permits 3.10, but that does
not make it a supported application runtime. Both drafts should require
a maintained Python release from 3.11 onward. Keep the CI line at 3.11
and the container on 3.13. Refresh the stale 3.13.3 Alpine base to the
verified multi-platform 3.13 Alpine digest for 3.13.18. Preserve the
existing ports, commands and dependencies of each alternative.

Repeat the caller checks on 3.11 and 3.13 and try the current stable
local interpreter and Alpine image. Record unavailable platforms and
package compatibility failures separately. Recheck both audit scopes
on each head. Review the support change in the draft PR. Revert the
image and support statement with the pins to restore the prior setup.
