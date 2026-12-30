# NDS-Signer - native replacements for SeedSigner's gui/screens/psbt_screens.py
# (same class names and keyword arguments, see screen.py). The top screen
# shows the amounts like upstream's BtcAmount (denomination setting, network
# units and colours) and addresses like its FormattedAddress.
from binascii import hexlify
from gettext import gettext as _

from seedsigner.gui import nds_ui
from seedsigner.gui.screens.screen import ButtonListScreen, define_generic_screens


# Upstream's mark for a row that needs the user's attention
WARNING_MARK = " (!)"


def amount_text(sats):
    digits, unit, _color = nds_ui.format_btc(sats)
    return "%s %s" % (digits, unit)


class _TxScreen(ButtonListScreen):
    """Transaction screens name the network even on mainnet."""

    SHOW_MAINNET = True


class PSBTOverviewScreen(_TxScreen):
    """The amount spent, then recipients, fee, change and inputs."""

    def top_blocks(self):
        warn = nds_ui.theme_color("WARNING_COLOR") if self.is_high_fee_tx else None
        # marked on its row: a "High fee!" line below the rows would not fit
        # (upstream's own warning screen comes next)
        fee_mark = WARNING_MARK if self.is_high_fee_tx else ""
        blocks = [("label", _("Spend")), ("amount", self.spend_amount), ("space", 8)]
        if self.num_self_transfer_outputs and self.op_return_amounts:
            blocks = [("amount", self.spend_amount)]  # room for every row
        blocks += [("kv", _("Recipients"), str(len(self.destination_addresses or []))),
                   ("kv", _("Fee") + fee_mark, amount_text(self.fee_amount), warn),
                   ("kv", _("Change"), amount_text(self.change_amount)),
                   ("kv", _("Inputs"), str(self.num_inputs))]
        if self.num_self_transfer_outputs:
            blocks.append(("kv", _("Self-transfers"), str(self.num_self_transfer_outputs)))
        if self.op_return_amounts:
            burns = any(amount > 0 for amount in self.op_return_amounts)
            blocks.append(("kv", "OP_RETURN" + (WARNING_MARK if burns else ""),
                           str(len(self.op_return_amounts)),
                           nds_ui.theme_color("DIRE_WARNING_COLOR") if burns else None))
        return blocks


class PSBTMathScreen(_TxScreen):
    """Inputs - recipients - burned (if any) - fee = change, as a sum."""

    def top_blocks(self):
        warn = nds_ui.theme_color("WARNING_COLOR") if self.is_high_fee_tx else None
        blocks = [("kv", _("Inputs"), amount_text(self.input_amount)),
                  ("kv", "– " + _("Recipients"), amount_text(self.spend_amount))]
        if self.burn_amount > 0:
            blocks.append(("kv", "– " + _("Burned") + WARNING_MARK, amount_text(self.burn_amount),
                           nds_ui.theme_color("DIRE_WARNING_COLOR")))
        blocks += [("kv", "– " + _("Fee"), amount_text(self.fee_amount), warn),
                   ("rule",),
                   ("kv", "= " + _("Change"), amount_text(self.change_amount))]
        if self.is_high_fee_tx:
            blocks += [("space", 6), ("status", "warning", _("High fee!"))]
        return blocks


class PSBTAddressDetailsScreen(_TxScreen):
    def top_blocks(self):
        return [("amount", self.amount), ("space", 10), ("address", self.address or "")]


class PSBTChangeDetailsScreen(_TxScreen):
    def top_blocks(self):
        blocks = [("amount", self.amount), ("space", 6), ("address", self.address or ""),
                  ("space", 6)]
        if self.fingerprint:
            blocks.append(("label", "%s · %s" % (self.fingerprint, self.derivation_path or "")))
        if self.render_change_as == self.RENDER_CHANGE_AS__VERIFIED:
            blocks.append(("status", "success", _("Address verified!")))
        else:
            blocks.append(("status", "warning", _("Address not verified")))
        if self.is_address_index_beyond_window:
            blocks.append(("status", "warning", _("Distant index {}").format(
                "#%d" % self.derivation_path_addr_index)))
        return blocks


class PSBTOpReturnScreen(_TxScreen):
    """One OP_RETURN output: the sats it burns, then its data as text, or in
    hexadecimal if it is not plain text."""

    MAX_BYTES = 80  # as upstream: what fits, and the old relay limit

    def top_blocks(self):
        data = self.op_return_data or b""
        try:
            text = data.decode()
            if any(ord(ch) < 32 for ch in text):  # e.g. newlines, to push text off the screen
                text = None
        except UnicodeError:
            text = None
        blocks = []
        if self.burn_amount > 0:
            blocks.append(("status", "error", _("burns {} sats").format("{:,}".format(self.burn_amount))))
        if text is None:
            blocks.append(("label", _("raw hex data")))
            hidden = len(data) - self.MAX_BYTES
            body = ("mono", hexlify(data[:self.MAX_BYTES]).decode())
        else:
            text = text[:self.MAX_BYTES]
            hidden = len(data) - len(text.encode())
            body = ("text", text) if data else ("label", _("(no data)"))
        if hidden > 0:
            blocks.append(("status", "warning", _("{} bytes not shown").format("{:,}".format(hidden))))
        return blocks + [("space", 4), body]


class PSBTFinalizeScreen(_TxScreen):
    """Like upstream: the sign icon and the approval prompt."""

    def top_blocks(self):
        from seedsigner.gui.components import GUIConstants as GC
        from seedsigner.gui.components import SeedSignerIconConstants as Icons
        return [("icon", Icons.SIGN, GC.INFO_COLOR), ("space", 6),
                ("text", _("Click to approve this transaction"))] + nds_ui.low_battery_blocks()


define_generic_screens(globals(), "psbt_screens")
