# PhoneTrace Intelligence Pro

**Version 1.0 · Coded by Cyber OTC**

A Python command-line tool that analyses and validates phone numbers using **public numbering-plan metadata**. It runs offline, with a multi-colour Matrix-style interface.

> **What it does not do:** PhoneTrace does **not** locate a phone, track a person or identify a number's owner. The area and carrier show how the number was originally allocated, not where the phone is now or which network it uses today.

## Features

- Analyse international numbers (`+92...` or `0092...`)
- Validate local-format numbers by giving a region code (for example `PK`)
- Identify country, region code and calling code
- Show number type (mobile, fixed line, toll free, VoIP and more)
- Show area, original carrier and time zones, where the metadata has them
- Convert to E.164, international, national and RFC 3966 formats
- View numbering-plan metadata for a country or region
- Find all regions that share a calling code
- Batch analyse numbers from a text file
- Export reports to CSV or JSON
- Matrix rain intro and ASCII art banner

## Requirements

- Python 3
- The [`phonenumbers`](https://pypi.org/project/phonenumbers/) library

## Installation

Save `phonetrace.py` in a folder, open a terminal there and run:

```bash
pip install phonenumbers
```

Internet access is needed only to install the library.

## Usage

### Interactive menu

```bash
python phonetrace.py
```

| Option | Action |
|--------|--------|
| `1` | Analyse an international number |
| `2` | Validate a number format (local or international) |
| `3` | Show country / region numbering metadata |
| `4` | Find regions by calling code |
| `5` | Batch analyse a text file |
| `6` | Export the session report (CSV / JSON) |
| `0` | Exit |

The session report contains the numbers analysed with options `1`, `2` and `5`.

### Command line

```bash
# Analyse one international number
python phonetrace.py +923001234567

# Analyse a local-format number
python phonetrace.py 03001234567 -r PK

# Batch analyse a file and save a report
python phonetrace.py -f numbers.txt -r PK -o report.csv
```

| Argument | Description |
|----------|-------------|
| `number` | Phone number to analyse |
| `-r`, `--region` | Region code for local-format numbers, e.g. `PK`, `US`, `GB` |
| `-f`, `--file` | Text file with one number per line |
| `-o`, `--output` | Save a report as `.csv` or `.json` (needs a number or `-f`) |
| `--no-anim` | Skip the Matrix intro |
| `-h`, `--help` | Show help |

## Batch file format

Put one number on each line. Blank lines are skipped, as are lines that start with `#`.

```text
# Sample list
+923001234567
03001234567
123
```

With `-r PK`, the result looks like this:

```text
  1. VALID   +923001234567  Pakistan | Mobile
  2. VALID   03001234567  Pakistan | Mobile
  3. INVALID 123  Too short

  Total: 3   Valid: 2   Invalid: 1
```

## Sample output

```text
  > Input                 : +923001234567
  > Valid                 : YES
  > Possible              : YES
  > Length Check          : Length is acceptable
  > Calling Code          : +92
  > National Number       : 3001234567
  > Region Code           : PK
  > Country               : Pakistan
  > Regions Sharing Code  : PK
  > Area                  : Pakistan
  > Number Type           : Mobile
  > Original Carrier      : Jazz
  > Time Zones            : Asia/Karachi
  > E164                  : +923001234567
  > International         : +92 300 1234567
  > National              : 0300 1234567
  > Rfc3966               : tel:+92-300-1234567
```

## Reports

- The report type follows the file extension: `.csv` or `.json`.
- CSV files are saved as UTF-8 with BOM, so they open correctly in Excel.
- Values that a spreadsheet could read as a formula are escaped in CSV files.
- An existing file with the same name is overwritten.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Missing library` | Run `pip install phonenumbers` |
| `Add +countrycode ... or give a region` | Start the number with `+`, or use `-r PK` |
| `unknown region code` | Use a two-letter ISO code such as `PK` or `GB` |
| `Report name must end in .csv or .json` | Change the file extension |
| No colours or intro animation | They are off when output is redirected or `NO_COLOR` is set |

## Limitations

- "Valid" means the number fits the numbering plan. It does not mean the number is active or in use.
- A number moved to another network still shows its original carrier.
- Results depend on the installed version of `phonenumbers`. Update it with `pip install -U phonenumbers`.

## Responsible use

Use this tool only for lawful purposes, and handle other people's phone numbers and saved reports with care.

## Credits

**Coded by Cyber OTC.** Built on the open-source `phonenumbers` library.
