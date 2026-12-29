#!/usr/bin/env python3
"""
PhoneTrace Intelligence Pro - coded by Cyber OTC

Offline analysis of phone numbers using PUBLIC numbering-plan metadata.
It does NOT locate a phone, track a person or identify an owner.

Install:  pip install phonenumbers
Run:      python phonetrace.py                      (menu)
          python phonetrace.py +923001234567        (analyse)
          python phonetrace.py 03001234567 -r PK    (local format)
          python phonetrace.py -f numbers.txt -o report.csv
"""
import argparse
import csv
import json
import os
import random
import shutil
import sys
import time

try:
    import phonenumbers
    from phonenumbers import PhoneNumberFormat as Fmt
    from phonenumbers import PhoneNumberType as Kind
    from phonenumbers import ValidationResult, carrier, geocoder, timezone
except ImportError:
    sys.exit("Missing library. Run:  pip install phonenumbers")

VERSION = "1.0"

BANNER = r"""
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣤⣶⡎⠉⠀⠙⢧⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⠿⠉⠀⠀⠀⠀⠀⠈⢳⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡼⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡤⣿⠛⠶⠤⠀⠀⠀⠀⠀⠀⠀⠀⠈⣷⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣾⣥⣈⠉⠒⠦⣄⠀⣀⠀⠀⠀⠀⠀⠀⠸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⣿⠛⠓⠲⣄⠈⠳⡌⠳⡀⠀⠀⠀⢸⣷⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣿⣿⡇⠀⠀⠈⠳⡀⠈⢦⡹⡀⠀⠀⢸⠃⢧⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⠟⢳⣤⠀⢻⡿⣆⠀⢳⡗⠀⠀⡼⠀⢸⡆⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣿⣷⣤⡟⠀⠀⠈⠛⣆⠀⢷⠀⠀⡇⠀⠨⢧⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣿⣧⣠⠀⠀⠀⠘⣆⠈⠃⣰⠁⠀⠄⠸⣦⡀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⣿⣿⣿⣷⡄⠀⠀⠀⠸⡅⢀⡏⠀⠀⠀⢠⠏⠱⣄⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣿⣿⣿⣿⣷⣤⣠⠖⢻⠁⡼⠀⠀⢀⡴⠋⠀⠀⠈⢦⡀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⡟⠉⢻⡻⣿⣿⣿⢧⣠⢏⣾⣡⠤⠚⣏⠀⠀⠀⠀⠀⠀⠉⠣⡄⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⡞⡿⠁⢠⢿⣿⢿⣿⡿⠋⣿⡏⠉⠀⠀⠀⣹⡞⠁⠀⠀⠀⠀⠀⠀⢸⡀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇⣆⡴⡟⢸⢸⢰⡄⠀⠀⣹⢱⠀⠀⠀⢰⢿⡄⠀⠀⠀⠀⠀⠀⠀⠀⢧
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣽⠃⣿⠀⠃⢸⢸⠘⡇⠀⠀⣿⢸⠀⠀⠀⠃⠀⢧⡄⢀⡴⠃⠀⠀⠀⠀⠘
⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⢿⡧⣿⠀⠀⡸⣾⠀⡇⠀⠀⣯⡏⠀⠀⠀⠀⠀⣸⡷⣫⣴⠀⠀⠀⢀⠂⢀
⠘⣿⣦⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣼⣇⠀⠀⣿⠀⠀⡇⣿⠰⠇⠀⣸⢻⠇⠀⠀⠀⠀⢰⠿⠞⣫⢞⡠⠀⢀⠂⠀⢸
⠀⠘⣿⣿⣿⣦⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡾⣏⠻⣦⣤⣿⠀⠀⢧⡇⠀⠀⠀⢹⣾⠀⠀⠀⠀⢠⡏⣠⣼⣋⣉⣀⣴⣁⣀⣀⡎
⠀⠀⠈⢿⣿⣿⣿⣿⣦⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣷⡌⠙⠺⢭⡿⠀⠀⠸⠆⠀⠀⠀⢸⣿⡀⠀⠀⠀⡟⢀⡧⣄⣠⣠⣤⣤⣤⣀⣈⡇
⠀⠀⠀⠈⢿⣿⣿⣿⣿⣿⣷⣦⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⠿⠃⠀⠈⠢⠐⢤⣧⠀⠀⠀⠀⠀⠀⠀⢸⡿⠀⠀⠀⣼⠁⡼⠉⠛⠒⠒⠒⠒⠶⠶⢿⠁
⠀⠀⠀⠀⠀⢿⣿⣿⣿⣿⣿⣿⣿⣷⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡀⠀⠀⢀⣤⣛⡛⠛⢢⠀⠀⢠⠈⢪⣻⡇⠀⠀⠀⠀⠀⠀⠐⠃⠀⠀⢰⠏⢸⡧⠤⠤⠤⢤⣀⣀⡀⠀⡾⠀
⠀⠀⠀⠀⠀⠀⢻⣿⣿⣿⣿⣿⣿⣿⣿⣿⡄⠀⣀⣀⠤⠴⠒⠚⣩⠽⣿⠖⠋⠉⠀⠀⣦⠈⣧⠀⠈⣳⣼⡿⠛⠀⠀⠀⠀⠀⠀⠀⢀⡤⠴⠞⠀⣿⠓⠢⠤⠤⠤⠤⣌⣉⣻⡇⠀
⠀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣿⣿⣿⣿⣿⣿⣿⣭⣭⣶⣦⣤⣶⠋⢡⣴⠇⢀⣴⡦⠀⣠⢿⣤⣿⡴⠒⢹⣏⣀⠀⠀⢀⣀⣀⠀⠀⢀⣠⣄⢀⣤⣾⡯⡀⠀⠉⠒⠒⠤⢤⣭⣽⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠙⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠁⢠⣻⠃⡴⠛⢁⣴⡯⠇⠀⠀⠈⠉⠉⠉⢹⡍⠉⠉⠙⣷⠈⢻⠉⠻⠀⠘⣟⠻⠀⡉⠁⠀⠀⠀⠀⠀⠀⣠⣿⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⣿⣿⣿⣿⣿⣿⣿⣾⣿⣮⣵⢰⣧⣞⣶⡿⢋⣡⠔⠚⣀⡀⠀⠀⠀⠀⢨⠇⠀⠀⠀⢹⠀⠈⠁⠀⠀⠀⠿⠀⠀⠈⠓⠶⠄⠀⠐⣲⡾⠋⡿⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⣿⣿⣿⣿⣾⡿⢿⣿⢎⢠⠟⡠⣾⠟⢋⡠⠤⠤⢤⠤⠾⠤⠤⣤⢤⡼⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⡴⠞⠁⢀⣴⠇⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⢿⣿⣿⣿⣿⡙⠻⣿⣿⣿⣿⣝⡋⣮⣴⣞⣥⡄⠀⠀⢀⣀⡤⠴⠚⠛⠪⣟⡧⢤⣄⣠⣄⡐⠦⣤⣤⣤⠴⠚⠉⠀⠀⠀⣾⠁⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠻⣿⣿⣿⡄⠈⠙⢿⣿⣿⣿⣿⠟⠋⣁⣤⠴⠚⠉⠁⠀⠀⠀⠀⠀⠀⠉⠲⢤⡀⠉⠉⠉⠉⠁⠀⠀⠀⠀⠀⠀⢀⣿⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⢿⣿⡄⠀⠀⢙⣹⣷⠶⠟⠋⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠑⠦⣄⠀⠀⠀⠀⠀⠀⠀⠰⢚⡇⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⡾⠿⠛⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠂⠀⠀⠀⠀⠀⠈⠛⠃⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡀⢀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
"""

# ---------------------------------------------------------------- colours ---
USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else str(text)


def green(t):  return paint(t, "1;92")
def dim(t):    return paint(t, "32")
def cyan(t):   return paint(t, "1;96")
def yellow(t): return paint(t, "1;93")
def red(t):    return paint(t, "1;91")
def pink(t):   return paint(t, "1;95")
def white(t):  return paint(t, "1;97")


def setup_console():
    if os.name == "nt":
        os.system("")  # enables ANSI colours on Windows 10+
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def matrix_rain(seconds=1.5):
    if not USE_COLOR:
        return
    width, height = shutil.get_terminal_size((80, 24))
    width, height = width - 1, min(height - 2, 20)
    if width < 10 or height < 5:
        return
    chars = "01ABCDEF#$%&*+=<>"
    drops = [random.randint(-height, 0) for _ in range(width)]
    end = time.time() + seconds
    print("\033[?25l\033[2J", end="")
    try:
        while time.time() < end:
            for x in range(0, width, 2):
                y = drops[x]
                for offset, color in ((0, "97"), (-1, "92"), (-4, "32")):
                    if 0 <= y + offset < height:
                        print(f"\033[{y + offset + 1};{x + 1}H\033[{color}m"
                              f"{random.choice(chars)}", end="")
                if 0 <= y - 8 < height:
                    print(f"\033[{y - 7};{x + 1}H ", end="")
                drops[x] = y + 1 if y - 8 < height else random.randint(-height, 0)
            sys.stdout.flush()
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[0m\033[2J\033[H\033[?25h", end="", flush=True)


def show_banner():
    palette = ["1;92", "1;92", "1;96", "1;94", "1;95", "1;91", "1;93"]
    lines = BANNER.strip("\n").split("\n")
    for i, line in enumerate(lines):
        print(paint(line, palette[i * len(palette) // len(lines)]))
    print(green("      P H O N E T R A C E   I N T E L L I G E N C E   P R O"))
    print(pink(f"                  << Coded by Cyber OTC >>   v{VERSION}"))
    print(dim("      Public numbering metadata only. No tracking, no owner lookup."))
    print()


# --------------------------------------------------------------- analysis ---
TYPE_NAMES = {
    Kind.FIXED_LINE: "Fixed line",
    Kind.MOBILE: "Mobile",
    Kind.FIXED_LINE_OR_MOBILE: "Fixed line or mobile",
    Kind.TOLL_FREE: "Toll free",
    Kind.PREMIUM_RATE: "Premium rate (calls may be expensive)",
    Kind.SHARED_COST: "Shared cost",
    Kind.VOIP: "VoIP",
    Kind.PERSONAL_NUMBER: "Personal number",
    Kind.PAGER: "Pager",
    Kind.UAN: "UAN (company number)",
    Kind.VOICEMAIL: "Voicemail",
    Kind.UNKNOWN: "Unknown",
}

LENGTH_REASONS = {
    ValidationResult.IS_POSSIBLE: "Length is acceptable",
    ValidationResult.IS_POSSIBLE_LOCAL_ONLY: "Local only (area code missing)",
    ValidationResult.INVALID_COUNTRY_CODE: "Invalid country calling code",
    ValidationResult.TOO_SHORT: "Too short",
    ValidationResult.TOO_LONG: "Too long",
    ValidationResult.INVALID_LENGTH: "Invalid length",
}


def country_name(region):
    if region == "001":
        return "Non-geographic international service"
    if not region or region == "ZZ":
        return "Unknown"
    # public helper data inside phonenumbers, keyed by ISO region code
    from phonenumbers.geocoder import LOCALE_DATA
    names = LOCALE_DATA.get(region, {})
    name = names.get("en", "")
    if name.startswith("*"):          # "*xx" means: same name as language xx
        name = names.get(name[1:], "")
    return name or region


def analyze(raw, default_region=None):
    """Return a dictionary describing one phone number."""
    result = {"input": raw.strip()}
    text = result["input"]
    if text.startswith("00"):          # common international dialling prefix
        text = "+" + text[2:]
    if not text.startswith("+") and not default_region:
        result["error"] = "Add +countrycode (e.g. +92...) or give a region (e.g. PK)."
        return result
    try:
        num = phonenumbers.parse(text, default_region)
    except phonenumbers.NumberParseException as exc:
        result["error"] = f"Cannot parse: {exc}"
        return result

    valid = phonenumbers.is_valid_number(num)
    region = phonenumbers.region_code_for_number(num)
    shared = phonenumbers.region_codes_for_country_code(num.country_code)

    result.update({
        "valid": valid,
        "possible": phonenumbers.is_possible_number(num),
        "length_check": LENGTH_REASONS.get(
            phonenumbers.is_possible_number_with_reason(num), "Unknown"),
        "calling_code": f"+{num.country_code}",
        "national_number": phonenumbers.national_significant_number(num),
        "region_code": region or "Unknown",
        "country": country_name(region),
        "regions_sharing_code": ", ".join(shared) or "None",
    })
    if not valid:
        return result

    result.update({
        "area": geocoder.description_for_number(num, "en") or "Not available",
        "number_type": TYPE_NAMES.get(phonenumbers.number_type(num), "Unknown"),
        "original_carrier": carrier.name_for_number(num, "en") or "Not available",
        "time_zones": ", ".join(timezone.time_zones_for_number(num)),
        "e164": phonenumbers.format_number(num, Fmt.E164),
        "international": phonenumbers.format_number(num, Fmt.INTERNATIONAL),
        "national": phonenumbers.format_number(num, Fmt.NATIONAL),
        "rfc3966": phonenumbers.format_number(num, Fmt.RFC3966),
    })
    return result


def region_metadata(code):
    """Public numbering-plan facts for an ISO region such as PK or GB."""
    code = code.strip().upper()
    if code not in phonenumbers.SUPPORTED_REGIONS:
        return {"error": f"Unknown region code: {code!r}"}
    meta = phonenumbers.PhoneMetadata.metadata_for_region(code)
    info = {
        "region_code": code,
        "country": country_name(code),
        "calling_code": f"+{phonenumbers.country_code_for_region(code)}",
        "national_prefix": meta.national_prefix or "None",
        "international_prefix": meta.international_prefix or "None",
    }
    lengths = [n for n in meta.general_desc.possible_length if n > 0]
    info["possible_lengths"] = ", ".join(map(str, lengths))
    for label, kind in (("example_fixed", Kind.FIXED_LINE),
                        ("example_mobile", Kind.MOBILE),
                        ("example_toll_free", Kind.TOLL_FREE)):
        example = phonenumbers.example_number_for_type(code, kind)
        if example:
            info[label] = phonenumbers.format_number(example, Fmt.INTERNATIONAL)
    return info


# ----------------------------------------------------------------- output ---
def show(data, title="ANALYSIS RESULT"):
    bar = "=" * 62
    print(cyan(bar))
    print(yellow(f"  [+] {title}"))
    print(cyan(bar))
    for key, value in data.items():
        label = key if len(key) == 2 else key.replace("_", " ").title()
        if key == "error":
            shown = red(value)
        elif key in ("valid", "possible"):
            shown = green("YES") if value else red("NO")
        else:
            shown = white(value)
        print(f"  {dim('>')} {green(f'{label:<22}')}: {shown}")
    print(cyan(bar))
    if data.get("valid"):
        print(dim("  Note: area and carrier show the original number allocation,"))
        print(dim("  not the phone's current location or network."))
    print()


def read_numbers(path):
    with open(path, encoding="utf-8-sig") as handle:
        return [ln.strip() for ln in handle
                if ln.strip() and not ln.startswith("#")]


def csv_safe(value):
    """Stop spreadsheet programs treating input text as a formula."""
    text = str(value)
    if text.startswith(("=", "@", "-", "\t")) or (
            text.startswith("+") and not text[1:].replace(" ", "").isdigit()):
        return "'" + text
    return text


def export(results, path):
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(results, handle, indent=2, ensure_ascii=False)
    elif path.lower().endswith(".csv"):
        fields = list(dict.fromkeys(k for r in results for k in r))
        with open(path, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows({k: csv_safe(v) for k, v in r.items()}
                             for r in results)
    else:
        raise ValueError("Report name must end in .csv or .json")
    print(green(f"[OK] Report saved: {os.path.abspath(path)}"))


def batch(path, region):
    results = [analyze(n, region) for n in read_numbers(path)]
    for i, item in enumerate(results, 1):
        if item.get("valid"):
            status = green("VALID  ")
            detail = f"{item['country']} | {item['number_type']}"
        else:
            status = red("INVALID")
            detail = item.get("error") or item.get("length_check", "")
        print(f"  {cyan(f'{i:>3}.')} {status} {white(item['input'])}  {dim(detail)}")
    good = sum(bool(r.get("valid")) for r in results)
    print(yellow(f"\n  Total: {len(results)}   Valid: {good}   "
                 f"Invalid: {len(results) - good}\n"))
    return results


# ------------------------------------------------------------------- menu ---
def ask(prompt):
    return input(pink(f"cyberotc@phonetrace:~# {prompt} ")).strip()


def menu():
    history = []
    while True:
        print(cyan("  [1]") + green(" Analyse international number"))
        print(cyan("  [2]") + green(" Validate number format (local or international)"))
        print(cyan("  [3]") + green(" Country / region numbering metadata"))
        print(cyan("  [4]") + green(" Find regions by calling code"))
        print(cyan("  [5]") + green(" Batch analyse a text file"))
        print(cyan("  [6]") + green(" Export session report (CSV / JSON)"))
        print(red("  [0]") + green(" Exit"))
        try:
            choice = ask("select")
            if choice == "1":
                data = analyze(ask("number with + code:"))
                history.append(data)
                show(data)
            elif choice == "2":
                number = ask("number:")
                region = ask("region for local numbers, e.g. PK (blank = none):")
                data = analyze(number, region.upper() or None)
                history.append(data)
                show(data, "FORMAT VALIDATION")
            elif choice == "3":
                show(region_metadata(ask("region code, e.g. PK, US, GB:")),
                     "REGION METADATA")
            elif choice == "4":
                code = ask("calling code, e.g. 92:").lstrip("+")
                regions = (phonenumbers.region_codes_for_country_code(int(code))
                           if code.isdecimal() else ())
                if regions:
                    show({r: country_name(r) for r in regions}, f"CALLING CODE +{code}")
                else:
                    print(red("[!] Unknown calling code\n"))
            elif choice == "5":
                path = ask("file path:").strip('"')
                region = ask("default region (blank = none):").upper() or None
                history.extend(batch(path, region))
            elif choice == "6":
                if history:
                    export(history, ask("file name (report.csv / report.json):"))
                else:
                    print(red("[!] Nothing to export yet\n"))
            elif choice == "0":
                break
            else:
                print(red("[!] Invalid option\n"))
        except (KeyboardInterrupt, EOFError):
            print()
            break
        except (OSError, ValueError) as exc:
            print(red(f"[!] {exc}\n"))
    print(green("Stay ethical. Goodbye from Cyber OTC."))


def main():
    setup_console()
    parser = argparse.ArgumentParser(
        description="PhoneTrace Intelligence Pro - coded by Cyber OTC")
    parser.add_argument("number", nargs="?", help="phone number to analyse")
    parser.add_argument("-r", "--region", help="region for local numbers, e.g. PK")
    parser.add_argument("-f", "--file", help="text file, one number per line")
    parser.add_argument("-o", "--output", help="save report (.csv or .json)")
    parser.add_argument("--no-anim", action="store_true", help="skip Matrix intro")
    args = parser.parse_args()
    region = args.region.upper() if args.region else None
    if region and region not in phonenumbers.SUPPORTED_REGIONS:
        parser.error(f"unknown region code: {region}")
    if args.output and not (args.number or args.file):
        parser.error("-o needs a number or -f FILE")

    interactive = not (args.number or args.file)
    if interactive and not args.no_anim:
        matrix_rain()
    show_banner()

    if interactive:
        menu()
        return
    try:
        if args.file:
            results = batch(args.file, region)
        else:
            results = [analyze(args.number, region)]
            show(results[0])
        if args.output:
            export(results, args.output)
    except (OSError, ValueError) as exc:
        sys.exit(red(f"[!] {exc}"))


if __name__ == "__main__":
    main()
