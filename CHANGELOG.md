# Changelog

## v0.2.3-alpha

Security update: SeedSigner 0.8.8. **v0.2.2-alpha and earlier are affected**
by five of the six issues in
[SeedSigner's advisories](https://github.com/SeedSigner/seedsigner/tree/5f7bffd/docs/security_advisories/0.8.8)
(the sixth, multisig change paying someone else's script, was already fixed
in the commit they used). Each needs a malicious or compromised coordinator,
and the user's approval on the console.

- Security: SeedSigner updated from `cfaf443` to 0.8.8 (`5f7bffd`):
  - Change to a derivation path the wallet does not use is refused. It was
    shown as "Address verified!". Change at a very distant address index
    gets a warning.
  - An input whose amount cannot be verified against its previous
    transaction is refused: a legacy input could hide the real fee.
  - Sats burned by OP_RETURN outputs get a warning, a line in the sum and
    their amount on each OP_RETURN's screen; all of them are shown, not only
    the last.
  - A multisig descriptor is checked against the transaction's inputs when
    scanned, so a forged one cannot verify an attacker's change. Change that
    has not been verified says so, and skipping it asks for confirmation.
  - Multisig change with its keys out of sorted order is refused.
- Multisig wallets whose descriptor uses `multi()` are no longer supported,
  as in SeedSigner: only `sortedmulti()`, what coordinators create.
- Security: quirc updated to upstream `92ebeb5`. A crafted QR code could
  keep the scanner searching for a very long time; version 21 codes used a
  wrong alignment pattern position.
- OP_RETURN data that is not plain text is shown in hexadecimal, and data
  too long for the screen says how many bytes are missing.
- Fixed: "High fee!" did not fit whole at the bottom of the transaction
  overview; the fee's own row is marked instead.
- Fixed: every scan after the first since power-on showed a black screen for
  about 4 s before the camera's image appeared, through the whole countdown.
- Tests: one transaction per attack goes through the whole signing flow
  (`tests/vectors/attacks`); all of them fail on v0.2.2-alpha.
- SeedSigner's translations updated.
- Tested on a DSi XL: four of the test transactions, the forged descriptor,
  both cameras, and a Signet transaction signed from Sparrow. The attacks
  `legacy_amount`, `key_order` and `distant_index` ran only on the simulator.

## v0.2.2-alpha

Security fixes promised to reviewers. No new features. Tested on a DSi XL.

- Security: closing the lid now also clears the app thread's whole stack,
  where C code that handles keys (libsecp256k1, hashlib, the seed PIN)
  leaves its locals, and the tones' buffers (a seed heard or played as
  tones). `secureZero` clears any length, not only multiples of 4
  ([#12](https://github.com/ndssigner/nds-signer/issues/12), tofu_ai).
  Checked in melonDS over GDB: 6,841 non-zero stack bytes before, none
  after, and the console then powers off.
- Security: microphone entropy now goes through NIST SP 800-90B's
  Repetition Count and Adaptive Proportion health tests, in C, on every
  buffer; only buffers that pass count towards Done (a stuck or
  near-silent microphone never gets there). A PIN made up for tones uses
  the same tests: before, a dead microphone was accepted. Dropped buffers
  are counted, and [docs/entropy.md](docs/entropy.md) says what "16
  buffers" means ([#8](https://github.com/ndssigner/nds-signer/issues/8),
  tofu_ai).
- Security: the C QR path (quirc as the ROM builds it, and the QR type
  detection) is fuzzed with libFuzzer, ASan and UBSan (`tests/fuzz`,
  [AUDIT.md](AUDIT.md#fuzzing)). It found undefined behaviour in quirc,
  now fixed: a version table entry addressed before its range check, and
  a `memcpy` from NULL on the first resize; neither read or wrote out of
  bounds ([#7](https://github.com/ndssigner/nds-signer/issues/7),
  DobbyAgent).
- ur-tones updated from v0.1.0 to v0.4.0. Same calls and behaviour for
  NDS-Signer; the library now also clears its own copies of seeds, PINs
  and keys, and clears `entropy` when a seed fails to decode (NDS-Signer
  never read it then). Unused parts (fountain codes, public keys) are left
  out by the linker.
- Developer builds: *Diagnostics → Benchmark* also runs ur-tones' own
  bench (the PIN, the receiver's CPU, a repair); its figures went into
  ur-tones' DSi port.
- Thanks to merd0ne, who reproduced v0.2.1-alpha's build on two machines,
  and to tofu_ai and DobbyAgent for their review notes.

## v0.2.1-alpha

Security hardening and documentation for reviewers. No new features.

- Security: the Python heap, where seeds, passphrases and PSBTs live, is
  now wiped at start-up too, not only on lid close or power off. Data left
  by the launcher, or by a session that ended without the wipe (battery
  pulled, crash), no longer survives into the next one. Tested in melonDS
  over GDB and on a real DSi; start-up time unchanged.
- Docs for auditors: a [threat model](docs/threat-model.md) (including what
  the launcher leaves behind), an [audit guide](AUDIT.md) with the critical
  files by priority (now with the restore path and the no-network
  guarantee), an [entropy spec](docs/entropy.md), and issues labelled
  [`audit`](https://github.com/ndssigner/nds-signer/labels/audit).
- README and LEEME: documentation grouped by reader; thanks to shadowbip.

## v0.2.0-alpha

Telephone tones ([ur-tones](https://github.com/ndssigner/ur-tones) v0.1.0),
experimental: PSBTs and seeds without a camera, by cable or through the air.
Tested on a DSi XL with Sparrow and the ur-tones web tool, both ways.

- Experimental: *Scan → Listen to tones* hears PSBTs, seeds (with an
  optional PIN) and other URs sent as telephone tones
  ([ur-tones](https://github.com/ndssigner/ur-tones)), by cable or through
  the air; the receiver is ur-tones' C library (integers only). The top
  screen shows the progress (frames, the current frame, the tones as they
  come, the level), the bottom one Cancel and the microphone's gain; a PIN
  can be made up from the microphone's noise, for the sender to type.
- Experimental: the DSi plays tones too — the signed PSBT (*Play as tones*,
  next to its QR code, in UR parts of 100 bytes with fountain codes, in a
  loop until Stop) and a seed with an optional PIN (*Backup seed → Export as
  tones*, showing its fingerprint; for a tape backup, by cable).
- A made-up PIN has 12 characters (60 bits), shown in groups of four; a
  shorter PIN is accepted, with a warning.
- README and LEEME: a section on the tones, and screenshots of their
  screens (`tools/dev/readme_screenshots.sh`, now with the tone flows).

## v0.1.0-alpha

First public version. Runs SeedSigner (pinned at `cfaf443`) and embit 0.8.0
unmodified on the Nintendo DSi, through MicroPython 1.29.

- Scan, review and sign PSBTs (animated UR or static QR); signed PSBT as an
  animated QR code.
- Seeds in RAM only: touch keyboard (12/24 words), SeedQR and CompactSeedQR,
  BIP-39 passphrase.
- New seeds: dice, camera (SeedSigner's image entropy), scribble +
  microphone; final word calculator.
- Backups: seed words, SeedQR transcription with a map of the code, backup
  verification.
- xpub export, address explorer with QR codes, address verification.
- Dual-screen touch interface in SeedSigner's style; 16 languages
  (SeedSigner's translations, console language by default); optional
  sounds; scan preparation with rear/front camera choice.
- Security: wireless driver not linked and wireless chips powered off; no
  storage access; closing the lid or pressing power wipes memory and turns
  the console off; low battery warning before signing or showing secrets.
- Reproducible build in a pinned Docker image.
