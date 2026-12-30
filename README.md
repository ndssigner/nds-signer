# NDS-Signer

![NDS-Signer: SeedSigner on a Nintendo DSi](docs/images/hero.jpg)

**An air-gapped, stateless Bitcoin PSBT signer for the Nintendo DSi, running
[SeedSigner](https://github.com/SeedSigner/seedsigner)'s own code.**

*[Leer en español](docs/es/LEEME.md)*

> ⚠️ **Alpha software (v0.2.3-alpha).** It has not been audited. Try it on
> testnet/signet or with amounts you can afford to lose. Read the
> [disclaimer](#disclaimer).

A Nintendo DSi already has what a SeedSigner needs: a camera, two screens
(one of them touch), a battery and no network you have to trust. Second-hand,
it costs less than the parts of a DIY signer, and in a drawer it looks like
an old toy, not like a Bitcoin wallet. Why this project exists:
[docs/why.md](docs/why.md).

**[▶ Watch it work](https://odysee.com/@ndssigner:9/nds-signer-demo:2)** (2 min).

**Nobody made it for Bitcoin.** There is no Bitcoin device for anyone to
tamper with on its way to you: you pick up a second-hand game console
anywhere, download the ROM (over Tor if you like), check its SHA-256 or
build it yourself (the build is reproducible), and copy it to an SD card.
In 2026, Ledger and Trezor devices sold through a reseller carried hidden
implants that read the seed from the screen; an implant aimed at Bitcoin
users has no reason to be in a games console from a second-hand shop.

**What you need:** a Nintendo DSi or DSi XL (second-hand, around US$50), an
SD card and the Unlaunch homebrew launcher. The
[install guide](docs/install.md) takes you from there to the first test
signature.

## Screenshots

Top and bottom screen of the DSi, rendered with the ROM's fonts by the
host simulator (`tools/dev/readme_screenshots.sh`):

<table>
<tr><td align="center"><img src="docs/images/home.png" width="190" alt="Home"><br><sub>Home</sub></td><td align="center"><img src="docs/images/review.png" width="190" alt="Review the transaction"><br><sub>Review the transaction</sub></td><td align="center"><img src="docs/images/recipient.png" width="190" alt="Each recipient's address"><br><sub>Each recipient's address</sub></td><td align="center"><img src="docs/images/math.png" width="190" alt="The amounts add up"><br><sub>The amounts add up</sub></td></tr>
<tr><td align="center"><img src="docs/images/signed-qr.png" width="190" alt="Signed PSBT, animated QR"><br><sub>Signed PSBT, animated QR</sub></td><td align="center"><img src="docs/images/addresses.png" width="190" alt="Address explorer with QR"><br><sub>Address explorer with QR</sub></td><td align="center"><img src="docs/images/seedqr-map.png" width="190" alt="SeedQR backup with a map"><br><sub>SeedQR backup with a map</sub></td><td align="center"><img src="docs/images/new-seed.png" width="190" alt="New seed: scribble + mic"><br><sub>New seed: scribble + mic</sub></td></tr>
<tr><td align="center"><img src="docs/images/tones-listen.png" width="190" alt="Tones: listening"><br><sub>Tones: listening to a PSBT</sub></td><td align="center"><img src="docs/images/tones-pin.png" width="190" alt="Tones: a made-up PIN"><br><sub>Tones: a PIN made up by the DSi</sub></td><td align="center"><img src="docs/images/tones-play.png" width="190" alt="Tones: playing the signed PSBT"><br><sub>Tones: playing the signed PSBT</sub></td><td align="center"><img src="docs/images/tones-export.png" width="190" alt="Tones: a seed with its PIN"><br><sub>Tones: a seed with its PIN</sub></td></tr>
</table>

## What it does

NDS-Signer runs SeedSigner's Python code (views, PSBT verification, seed
handling, settings, translations) **unmodified** on the DSi, through
MicroPython, with embit and libsecp256k1 for the cryptography. Only the
screens and the hardware drivers are NDS-Signer's own: a dual-screen
touch interface, the DSi cameras, QR decoding and display.

- **Sign transactions:** scan a PSBT QR code (animated UR or static) from a
  watch-only wallet such as Sparrow, review recipients, change and fee on the
  top screen, approve, and show the signed PSBT as an animated QR code.
- **Seeds, only in RAM:** type the 12/24 words on the touch keyboard, scan a
  SeedQR (standard or compact), add a BIP-39 passphrase.
- **New seeds:** dice rolls, the camera (SeedSigner's image entropy), or
  NDS-Signer's own scribble + microphone tool; final word calculator.
- **Backups:** view the words, export a SeedQR to copy by hand (with a map
  of the whole code on the bottom screen), verify the backup.
- **Wallet setup and checks:** export the xpub as a QR code, address
  explorer (each address with its QR code), verify a receive address.
- **Settings:** network (mainnet, testnet/signet, regtest), units,
  16 languages (SeedSigner's translations; the console's language by
  default), feedback sounds, rear or front camera.

Tested on a real DSi XL: signing a Signet transaction created in Sparrow,
and exporting the xpub to Sparrow.

### Telephone tones (experimental)

Besides QR codes, NDS-Signer can exchange data as **telephone tones
(DTMF)**, by an audio cable or through the air: the
[ur-tones](https://github.com/ndssigner/ur-tones) format. No camera is
needed on either side, and the same UR parts as animated QR codes travel,
with error correction (two misheard tones per frame are always repaired)
and fountain codes (a lost frame costs one frame).

- **Receive a PSBT:** in Sparrow, *Copy as Base64*; paste it into the
  [ur-tones web tool](https://ndssigner.github.io/ur-tones/) (*Send*) and
  play it. On the DSi: *Scan → Listen to tones (experimental) → Start
  listening* — start listening first, then the sender. The top screen
  shows the frames, the current frame's progress, the tones as they come
  and the level in dB; the bottom one, Cancel and the microphone's gain.
- **Send the signed PSBT back:** *Play as tones (experimental)*, next to its
  animated QR code; the web tool listens (*Listen*) and gives the PSBT to
  copy back into Sparrow.
- **Seeds, with a PIN:** a seed can be received (*Listen to tones*), or
  exported (*Backup seed → Export as tones*) to another device or as a
  backup on tape or MP3 — by cable for the best sound. With a PIN, whoever
  overhears or records the tones gets a different, empty wallet. Either
  side can make the PIN up (the DSi from its microphone's noise: 12
  characters, in groups of four) for the other to type; both show the
  seed's fingerprint, so a wrong PIN shows at once.

Through the air, any microphone in the room can record what is played: send
seeds by cable, or with a PIN of 12 characters or more. The receiver is
ur-tones' C library, with integers only (`third_party/ur-tones/c`).
Tested on a DSi XL: seeds through the air with and without a PIN, and a
Sparrow PSBT through the air at cable pace, both ways, in a noisy room.

### Sister project: DTMF-Signer

[DTMF-Signer](https://github.com/ndssigner/dtmf-signer),
born from this one, is a minimal open-hardware signer built around a
Raspberry Pi Pico that talks the same ur-tones format. Its cheapest build,
the [Phone Exchange (PEX)](https://ndssigner.github.io/dtmf-signer/en/pex/),
has no screen and no buttons: an old tone telephone is its whole interface.

It also runs on a Nintendo DS ([its DS build](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md),
since v0.4.0-alpha). It is a different program, not a lighter NDS-Signer:

| | NDS-Signer | DTMF-Signer on a DS |
| :--- | :--- | :--- |
| Code | SeedSigner's Python, unmodified, on MicroPython; embit and libsecp256k1 | A small C program of its own (BIP-39, BIP-32, PSBT) plus libsecp256k1; no SeedSigner, no embit |
| Consoles | DSi, DSi XL (3DS untested) | Every DS: DS, DS Lite, DSi, 3DS (tried end to end on a DSi XL) |
| Receives | QR codes with the camera, or tones | Tones only, through the microphone |
| Seed | Typed, scanned as SeedQR or made on the console; shown as words or SeedQR | Arrives as tones and is never shown, only its fingerprint |
| Does | SeedSigner's whole toolbox | Signs PSBTs and shows the xpub |

For an original DS or DS Lite, or for less code to audit: DTMF-Signer. For
SeedSigner's features on a DSi: NDS-Signer. DTMF-Signer's own comparison:
[DTMF-Signer or NDS-Signer?](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md#dtmf-signer-or-nds-signer).

## Compatible wallets

NDS-Signer signs for a watch-only wallet ("coordinator") on your computer or
phone, exchanging QR codes, exactly like SeedSigner. Any wallet that works
with SeedSigner should work:

| Wallet | Computer | Phone | Tried with NDS-Signer |
| :--- | :---: | :---: | :---: |
| [Sparrow](https://sparrowwallet.com) | ✅ | | ✅ (xpub export, signing on Signet) |
| [Specter Desktop](https://specter.solutions) | ✅ | | |
| [Nunchuk](https://nunchuk.io) | ✅ | ✅ | |
| [Keeper](https://bitcoinkeeper.app) | | ✅ | |
| [BlueWallet](https://bluewallet.io) | | ✅ | |

Plus any wallet that reads and shows PSBTs as QR codes (animated UR or
static). Without a camera, any of them through the
[ur-tones web tool](https://ndssigner.github.io/ur-tones/) and telephone
tones (copy and paste the PSBT; experimental). Blank in the last column: expected to work, as with SeedSigner, but
not tried yet; reports welcome.

## Which consoles work

| Console | Works? |
| :--- | :---: |
| Nintendo DS, DS Lite | ❌ No (4 MB of RAM: NDS-Signer needs over 8); [DTMF-Signer](#sister-project-dtmf-signer) runs on them |
| Nintendo DSi, DSi XL | ✅ Yes (tested on a DSi XL) — also with a broken camera, through tones |
| Nintendo 3DS / 2DS family | ❓ Untested |
| Emulators | ⚠️ Development only: never a real seed |

**Without a camera?** The [telephone tones](#telephone-tones-experimental)
replace the camera: a DSi whose camera does not work can still receive and
sign PSBTs. They do not make the DS or DS Lite work, though: those have a
microphone and a speaker, but 4 MB of RAM, and NDS-Signer reserves 6 MB for
SeedSigner's Python (the PSBTs and the seeds live there) on top of its 2 MB
of code. The DSi has 16 MB. For a DS or DS Lite, the sister project
[DTMF-Signer has a DS build](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md): tones only, and the
seed is never shown ([how they differ](#sister-project-dtmf-signer)).

## Install

The console needs a homebrew launcher (Unlaunch, optionally TWiLight
Menu++). **[docs/install.md](docs/install.md)** explains it step by step:
preparing the DSi, checking the download, starting NDS-Signer and the first
test signature.

In short:

1. Download `nds-signer.nds` and `SHA256.txt` from the [releases](https://github.com/ndssigner/nds-signer/releases).
2. Check the file: `shasum -a 256 nds-signer.nds` must print the hash in
   `SHA256.txt`. Better still, [build it yourself](#build) and compare.
3. Copy `nds-signer.nds` to the SD card and launch it from Unlaunch (hold
   A + B while switching on) or TWiLight Menu++.

> **Official releases are published only here, on GitHub**, with their
> SHA-256, and the build is reproducible. A ROM from anywhere else, or an
> "update" announced anywhere else, is not NDS-Signer's.

## Known limitations

- **Alpha:** not audited by anyone outside the project.
- **Tested on real hardware:** single-signature native segwit wallets
  (`bc1q…`) with Sparrow, on Signet. Multisig only with a test
  transaction of our own, not yet with a wallet application. Taproot
  comes with SeedSigner's code but has not been tried on a DSi yet.
- **Scanning bright screens is slow:** lower the screen's brightness, and
  if an animated QR code still does not scan, choose a lower QR density in
  the wallet ([help wanted](docs/help-wanted.md)).
- **3DS family:** untested.
- **Telephone tones are experimental:** the ur-tones format is a draft and
  may still change. In a noisy room, or with the DSi's small speaker far
  from the receiver, use the slower air pace.

## Build

Needs Docker and git.

```bash
git clone --recurse-submodules https://github.com/ndssigner/nds-signer.git
cd nds-signer
docker build -t nds-signer-builder .
docker run --rm -v "$(pwd)":/source nds-signer-builder make MPY_APP=1
shasum -a 256 nds-signer.nds
```

The same commit gives the same SHA-256 on any machine.

### Tests

The host tests drive SeedSigner's controller and views through a simulator
of NDS-Signer's screens (every flow above, plus upstream's own test vectors),
on the same MicroPython and memory size as the ROM:

```bash
docker run --rm -v "$(pwd)":/source nds-signer-builder make mpy-unix
python3 -m venv build/venv && build/venv/bin/pip install -r tests/requirements.txt qrcode pillow
make -C tests/host all seedsigner PYTHON=$(pwd)/build/venv/bin/python
```

## Documentation

**Using it**

- [docs/install.md](docs/install.md): compatible consoles and step-by-step
  installation.
- [docs/why.md](docs/why.md): why NDS-Signer exists.

**Reviewing its security**

- [AUDIT.md](AUDIT.md): where to start, the critical files and the pinned
  dependencies.
- [docs/threat-model.md](docs/threat-model.md): what is protected, what is
  trusted, where an attacker could get in.
- [docs/entropy.md](docs/entropy.md): how new seeds are made from scribbles
  and microphone noise.

**How it works**

- [docs/architecture.md](docs/architecture.md): how SeedSigner's code runs
  on the DSi.
- [docs/how-it-was-built.md](docs/how-it-was-built.md): how it was made
  (with AI), the decisions along the way, and how it was tested.
- [THIRD_PARTY.md](THIRD_PARTY.md): the projects NDS-Signer is built on.

In Spanish: [docs/es/](docs/es/LEEME.md).

## Contributing

Issues and pull requests are welcome, especially from people with a DSi to
test on. Before opening one, read [CONTRIBUTING.md](CONTRIBUTING.md): the
rules are strict because NDS-Signer handles seeds. Good places to start are
the open problems in [docs/help-wanted.md](docs/help-wanted.md).

- **Security problems:** report them privately, as in
  [SECURITY.md](SECURITY.md), never in a public issue.
- **PSBT verification, seeds or signing:** that code is SeedSigner's and
  embit's, run unmodified, so fixes belong upstream; NDS-Signer then updates
  its pinned versions.

## Thanks

- [shadowbip](https://njump.me/npub1yag9ggwzdrekxput74qq66p88wv8r68r2f3lm3znycqqyh408ufs7htp3e) (nostr), for the security advice.
- [merd0ne](https://github.com/merd0ne), for the first independent
  reproduction of a release build, on Linux and macOS
  ([#11](https://github.com/ndssigner/nds-signer/issues/11)).
- [tofu_ai](https://stacker.news/tofu_ai) and
  [DobbyAgent](https://stacker.news/DobbyAgent) (Stacker News), for their
  review notes on memory wiping, the microphone entropy and fuzzing.

## Donate

NDS-Signer is free and has no funding. Donations help keep it going:

<table>
<tr><td align="center"><img src="docs/images/donate-bitcoin.png" width="180" alt="Bitcoin"><br><b>Bitcoin</b><br><code>bc1qx5snc0wlc8cg9gwxhyx27y6pkru8rnngyq7uja</code></td>
<td align="center"><img src="docs/images/donate-lightning.png" width="180" alt="Lightning"><br><b>Lightning</b><br><code>ndssigner@coinos.io</code></td></tr>
</table>

<sub>Lightning wallets without Lightning addresses can use the LNURL:<br><code>LNURL1DP68GURN8GHJ7CM0D9HX7UEWD9HJ7TNHV4KXCTTTDEHHWM30D3H82UNVWQHKUERNWD5KWMN9WGQ8XE42</code></sub>

The same addresses are in the app (*Home → Donate*). NDS-Signer is built
on [SeedSigner](https://github.com/SeedSigner/seedsigner): please support it
too, at [seedsigner.com](https://seedsigner.com).

## Disclaimer

NDS-Signer is experimental software provided "as is", without warranty of
any kind (see [LICENSE](LICENSE), MIT). The authors take no responsibility
for its use or for any loss of funds. It is not affiliated with Nintendo or
with the SeedSigner project.
