# Connect optional donations

The Donate tab reads `donations.json` next to the executable (or `app.py` when
running from source). No rebuild is required to change it.

The file contains a `links` array. Each entry has a `label` string for the button
and a full `https://` URL for the owner's existing donation page. Multiple links
create multiple buttons, in the order listed. There are currently no payment
accounts or links configured. No substitute accounts are supplied.

Create and verify the desired payment account directly with its provider,
including your payout details. Then add that account's public donation link.
Do not put passwords, API keys, bank details, or access tokens in this file.

Donation buttons open the chosen service in the user's default browser. The app
does not process payments, store payment credentials, or restrict features.
Any supported currencies, fees, payment methods, or signup requirements depend
on the chosen provider. After changing links, restart the app and test each one
before distributing the updated package. Regenerate the ZIP and checksums.
