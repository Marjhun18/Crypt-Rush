# Room claim and emergency assist protocol

Each owner room has its own `CLAIM_STATUS.md`. That file is the room's lock
record; do not change another room's lock to get around an owner. Separate files
let different room owners claim concurrently without editing one shared registry.

## Claim

1. The developer says `I own room N` (or `I own room (N)`) in the matching room.
2. The AI fetches the latest shared status, checks the room's lock, and if OPEN
   records claimant, branch, and UTC time. The claimant is the GitHub/user name
   when known; otherwise record the supplied name/alias, not a guessed identity.
3. Publish the lock change to the shared remote before feature edits. A local-only
   marker does not reserve the room for other clones. If no remote or publication
   permission exists, label it LOCAL ONLY and do not begin feature edits until
   Master coordinates publication.
4. Other AIs must fetch/check the current lock before editing. A CLAIMED room is
   off-limits to other rooms unless its owner releases it or Master explicitly
   says `assist room N`.

## Emergency assist

`assist room N` is explicit one-room emergency permission. It does not transfer
ownership. Record the helper and narrow task scope under Emergency assistant in
that room's lock file, work in a separate branch, avoid unrelated changes, and
report the resulting files/diff to the room owner. If no task is supplied, read
the target-room context and ask what help is needed. Do not use assistance to
change the owner or clear the lock.

## Release

The owner says `release room N` when finished. The AI changes that room's status
back to OPEN, clears the active owner/branch/assist fields, records the release
time, and publishes the release so teammates can see it. Keep prior ownership
information in the AI update log; do not erase old log entries.

## Visibility caveat

Locks only coordinate clones that fetch the shared branch. Never claim a local
file change prevents another disconnected clone from editing. If two claims race,
the first claim published to the shared remote wins; the other AI fetches, stops,
and reports the conflict.
