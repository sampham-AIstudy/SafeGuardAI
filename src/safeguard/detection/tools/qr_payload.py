"""Interpret a narrow set of decoded QR payloads without network or payment actions."""

from binascii import crc_hqx
from ipaddress import ip_address
import re
from urllib.parse import urlsplit


_SERVICES = {"QRIBFTTA": "account", "QRIBFTTC": "card"}
_RECIPIENT = re.compile(r"[A-Za-z0-9._-]{1,19}")
_DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
_NUMERIC_LABEL = re.compile(r"(?:[0-9]+|0x[0-9a-f]*)")


def _tlv(text):
    fields = {}
    offset = 0
    while offset < len(text):
        header = text[offset:offset + 4]
        if len(header) != 4 or not header.isascii() or not header.isdecimal():
            return None
        tag = header[:2]
        start = offset + 4
        offset = start + int(header[2:])
        if tag in fields or offset == start or offset > len(text):
            return None
        fields[tag] = text[start:offset]
    return fields


def _transfer(text):
    fields = _tlv(text)
    if not fields:
        return None
    template = _tlv(fields.get("38", ""))
    if not template or template.get("00") != "A000000727" or template.get("02") not in _SERVICES:
        return None
    result = {"kind": "vietqr_transfer"}
    crc = fields.get("63", "")
    if next(reversed(fields)) != "63" or not re.fullmatch(r"[0-9A-Fa-f]{4}", crc):
        return {**result, "status": "invalid_fields"}
    if crc_hqx(text[:-4].encode("utf-8"), 0xFFFF) != int(crc, 16):
        return {**result, "status": "checksum_mismatch"}

    beneficiary = _tlv(template.get("01", "")) or {}
    bank = beneficiary.get("00", "")
    identifier = beneficiary.get("01", "")
    amount = fields.get("54")
    value = amount.rstrip(".") if amount is not None else None
    if (fields.get("53") != "704" or fields.get("58") != "VN"
            or fields.get("01") not in (None, "11", "12")
            or not re.fullmatch(r"[0-9]{6}", bank) or not _RECIPIENT.fullmatch(identifier)
            or (amount is not None and (len(amount) > 13 or not re.fullmatch(r"[0-9]+\.?", amount)
                                       or not int(value)))):
        return {**result, "status": "invalid_fields"}
    return {**result, "status": "parsed", "recipient_kind": _SERVICES[template["02"]],
            "bank_bin": bank, "recipient_identifier": identifier, "currency": "VND", "amount": value}


def _web_url(text):
    # Deliberately accept only an ASCII subset where the authority is unambiguous.
    if (not text.isascii() or any(ord(c) < 33 or ord(c) == 127 or c in '\\<>"`{}|^' for c in text)
            or re.search(r"%(?![0-9a-fA-F]{2})", text)):
        return None
    try:
        parts = urlsplit(text)
        authority = parts.netloc.rsplit("@", 1)[-1]
        host, port = parts.hostname, parts.port
        if not host or parts.netloc.count("@") > 1 or authority.endswith(":") or "%" in authority:
            return None
        if authority.startswith("["):
            if not re.fullmatch(r"\[[0-9a-fA-F:.]+\](?::[0-9]+)?", authority) or ip_address(host).version != 6:
                return None
        else:
            labels = host.removesuffix(".").split(".")
            if len(host.removesuffix(".")) > 253 or not all(_DNS_LABEL.fullmatch(label) for label in labels):
                return None
            if _NUMERIC_LABEL.fullmatch(labels[-1]) and not (
                    re.fullmatch(r"(?:[0-9]+\.){3}[0-9]+", host) and ip_address(host).version == 4):
                return None
    except ValueError:
        return None
    return {"kind": "web_url", "scheme": parts.scheme, "host": host, "port": port,
            "has_userinfo": "@" in parts.netloc}


def interpret_qr_payload(text: str) -> dict | None:
    if text.startswith("000201"):
        return _transfer(text)
    if text[:8].lower().startswith(("http://", "https://")):
        return _web_url(text)
    return None
