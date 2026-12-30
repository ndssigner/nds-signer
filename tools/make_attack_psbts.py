#!/usr/bin/env python3
"""Write tests/vectors/attacks/: transactions a malicious coordinator could
build, one per attack that SeedSigner 0.8.8 refuses or shows (its
docs/security_advisories/0.8.8), made with upstream's own test helpers.
tests/host/flow_check.py (modes attack_*) scans them.

    PYTHONPATH=third_party/seedsigner/src:third_party/seedsigner/tests:mpy/frozen/hwstubs:third_party/urtypes/src \\
        tools/make_attack_psbts.py tests/vectors/attacks
"""
import pathlib
import sys
from binascii import a2b_base64

from embit import script
from embit.descriptor.checksum import add_checksum
from embit.psbt import PSBT
from psbt_testing_util import (PSBTTestData as Data, create_op_return_output, create_op_return_psbt,
                               create_output, repoint_at_a_different_quorum, repoint_change,
                               root_for_seed)
from seedsigner.models.psbt_parser import PSBTParser


def load(psbt_base64, change):
    psbt = PSBT.parse(a2b_base64(psbt_base64))
    psbt.outputs.append(create_output(change, 10_000))
    return psbt


def legacy_amount():
    """The previous transaction understates the input's amount: a huge fee looks small."""
    psbt = PSBT.parse(a2b_base64(Data.SINGLE_SIG_LEGACY_P2PKH_1_INPUT))
    inp = psbt.inputs[0]
    inp.non_witness_utxo.vout[inp.vout].value = 20_000
    psbt.outputs.append(create_output(Data.SINGLE_SIG_LEGACY_P2PKH_CHANGE, 10_000))
    return psbt


def change_path():
    """Change to the seed's own key, at a path no wallet scans."""
    psbt = load(Data.SINGLE_SIG_NATIVE_SEGWIT_1_INPUT, Data.SINGLE_SIG_NATIVE_SEGWIT_CHANGE)
    repoint_change(psbt, "m/84h/1h/0h/7/1/0")
    return psbt


def distant_index():
    """Change on the right branch, but very far from the inputs' addresses."""
    psbt = PSBT.parse(a2b_base64(Data.SINGLE_SIG_NATIVE_SEGWIT_1_INPUT))
    amount = sum(i.utxo.value for i in psbt.inputs)
    psbt.outputs.append(create_output(Data.SINGLE_SIG_NATIVE_SEGWIT_CHANGE, amount - 5_000))
    repoint_change(psbt, "m/84h/1h/0h/1/20000")
    return psbt


def key_order():
    """Multisig change with the wallet's own keys, out of sorted order."""
    psbt = load(Data.MULTISIG_NATIVE_SEGWIT_1_INPUT, Data.MULTISIG_NATIVE_SEGWIT_CHANGE)
    out = psbt.outputs[0]
    m, _n, keys = PSBTParser._parse_multisig(out.witness_script)
    keys.sort(key=lambda key: key.sec(), reverse=True)
    out.witness_script = script.multisig(m, keys)
    out.script_pubkey = script.p2wsh(out.witness_script)
    return psbt


def op_return_burn():
    """Two OP_RETURN outputs that burn sats; the second is longer than a
    screen. With a self-transfer too, the overview has all its rows."""
    return create_op_return_psbt([create_op_return_output(b"first note", value=4_000),
                                  create_op_return_output(bytes(range(128, 256)) * 2, value=6_000),
                                  create_output(Data.SINGLE_SIG_NATIVE_SEGWIT_SELF_TRANSFER, 5_000)])


def foreign_change():
    """Multisig change to the user's key plus an attacker's, without the
    cosigners' xpubs that would give it away."""
    psbt = load(Data.MULTISIG_NATIVE_SEGWIT_1_INPUT, Data.MULTISIG_NATIVE_SEGWIT_CHANGE)
    repoint_at_a_different_quorum(psbt)
    psbt.xpubs.clear()
    return psbt


def honest_multisig():
    """Not an attack: a payment with the wallet's own change."""
    psbt = load(Data.MULTISIG_NATIVE_SEGWIT_1_INPUT, Data.MULTISIG_NATIVE_SEGWIT_CHANGE)
    psbt.outputs.append(create_output(Data.SINGLE_SIG_NATIVE_SEGWIT_RECEIVE, 50_000))
    return psbt


def forged_descriptor():
    """The wallet's descriptor with an attacker's xpub under a real cosigner's
    fingerprint: it derives foreign_change()'s output."""
    psbt = load(Data.MULTISIG_NATIVE_SEGWIT_1_INPUT, Data.MULTISIG_NATIVE_SEGWIT_CHANGE)
    seed_fingerprint = root_for_seed(Data.seed).my_fingerprint
    displaced = next(d.fingerprint for d in psbt.outputs[0].bip32_derivations.values()
                     if d.fingerprint != seed_fingerprint).hex()
    path = list(psbt.xpubs.values())[0].derivation
    attacker = root_for_seed(Data.recipient_seed).derive(path).to_public().to_base58()
    text = Data.MULTISIG_NATIVE_SEGWIT_DESCRIPTOR.split("#")[0]
    start = text.index("]", text.index("[" + displaced)) + 1
    return add_checksum(text[:start] + attacker + text[text.index("/", start):])


out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for make in (legacy_amount, change_path, distant_index, key_order, op_return_burn, foreign_change,
             honest_multisig, forged_descriptor):
    (out / (make.__name__ + ".txt")).write_text(str(make()) + "\n")
(out / "wallet_descriptor.txt").write_text(Data.MULTISIG_NATIVE_SEGWIT_DESCRIPTOR + "\n")
(out / "mnemonic.txt").write_text(" ".join(Data.seed.mnemonic_list) + "\n")
