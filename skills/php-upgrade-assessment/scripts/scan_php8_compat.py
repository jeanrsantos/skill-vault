#!/usr/bin/env python3
"""
Generic static PHP 8.x compatibility and extension scanner.
Usage:
    python scan_php8_compat.py <target_php_dir> [--exclude dir1,dir2]
"""
import argparse
import os
import re
import sys
from collections import defaultdict

PATTERNS = {
    "P80_each_removed": (re.compile(r"\beach\s*\("), "FATAL 8.0: each() removed"),
    "P80_create_function": (re.compile(r"\bcreate_function\s*\("), "FATAL 8.0: create_function() removed"),
    "P80_magic_quotes": (re.compile(r"\bget_magic_quotes_(gpc|runtime)\s*\("), "FATAL 8.0: get_magic_quotes_* removed"),
    "P80_curly_offset": (re.compile(r"\$[a-zA-Z_][a-zA-Z0-9_]*\{[^\}]+\}"), "FATAL 8.0: curly brace offset $var{i}"),
    "P80_unset_cast": (re.compile(r"\(\s*unset\s*\)"), "FATAL 8.0: (unset) cast removed"),
    "P80_autoload_func": (re.compile(r"function\s+__autoload\s*\("), "FATAL 8.0: __autoload() removed"),
    "P80_fgetss_removed": (re.compile(r"\b(fgetss|gzgetss)\s*\("), "FATAL 8.0: fgetss/gzgetss removed"),
    "P80_money_format": (re.compile(r"\bmoney_format\s*\("), "FATAL 8.0: money_format() removed"),
    "P80_implode_reversed": (re.compile(r"\bimplode\s*\(\s*\$[a-zA-Z0-9_\[\]'\"]+\s*,\s*['\"]"), "FATAL 8.0: possible implode($array, $glue)"),
    "P80_mktime_no_args": (re.compile(r"\b(gm)?mktime\s*\(\s*\)"), "FATAL 8.0: mktime() with 0 args"),
    "P80_mysql_ext": (re.compile(r"\bmysql_(connect|query|select_db|fetch_|real_escape_string|close|error|errno)\s*\("), "FATAL 7.0+: ext/mysql removed"),
    "P80_ereg_removed": (re.compile(r"\b(ereg|eregi|ereg_replace|eregi_replace|split|spliti)\s*\("), "FATAL 7.0+: ereg*/split removed"),
    "P80_php_errormsg": (re.compile(r"\$php_errormsg\b"), "FATAL 8.0: $php_errormsg removed"),
    "P80_req_after_opt": (re.compile(r"function\s+[a-zA-Z0-9_]+\s*\([^)]*=\s*[^,)]+,\s*(?:[a-zA-Z0-9_\\|?]+\s+)?&?\$[a-zA-Z0-9_]+\s*[,)]"), "DEPR 8.0: required param after optional"),
    "P81_strftime": (re.compile(r"\b(gm)?strftime\s*\("), "DEPR 8.1: strftime() deprecated"),
    "P81_auto_detect_line_endings": (re.compile(r"auto_detect_line_endings"), "DEPR 8.1: auto_detect_line_endings"),
    "P81_mysqli_report": (re.compile(r"\bmysqli_report\s*\("), "INFO 8.1: mysqli_report() usage"),
    "P82_utf8_encode_decode": (re.compile(r"\butf8_(encode|decode)\s*\("), "DEPR 8.2: utf8_encode/decode deprecated"),
    "P82_dollar_curly_interp": (re.compile(r"\$\{[a-zA-Z_][a-zA-Z0-9_]*\}"), "DEPR 8.2: ${var} string interpolation"),
    "P82_mb_html_entities": (re.compile(r"HTML-ENTITIES", re.I), "DEPR 8.2: mbstring HTML-ENTITIES"),
    "P83_get_class_no_arg": (re.compile(r"\bget_(parent_)?class\s*\(\s*\)"), "DEPR 8.3: get_class() without args"),
    "P84_implicit_nullable": (re.compile(r"function\s+[a-zA-Z0-9_]+\s*\([^)]*\b[A-Za-z_][A-Za-z0-9_\\]*\s+\$[a-zA-Z0-9_]+\s*=\s*null\b", re.I), "DEPR 8.4: implicit nullable parameter"),
    "P84_e_strict": (re.compile(r"\bE_STRICT\b"), "DEPR 8.4: E_STRICT constant deprecated"),
    "RISK_count_sizeof": (re.compile(r"\b(count|sizeof)\s*\("), "RISK 8.0+: count/sizeof (TypeError on non-countable)"),
    "RISK_array_funcs": (re.compile(r"\b(in_array|array_keys|array_values|array_merge|array_unique|array_key_exists|reset|end|sort|ksort|asort|usort)\s*\("), "RISK 8.0+: array functions (TypeError on non-array)"),
    "RISK_is_resource": (re.compile(r"\bis_resource\s*\("), "RISK 8.0+: is_resource() (curl/xml/gd became objects)"),
    "RISK_superglobals": (re.compile(r"\$_(GET|POST|REQUEST|SESSION|COOKIE|SERVER)\s*\["), "INFO 8.0+: direct superglobal access (undefined key -> E_WARNING)"),
    "RISK_file_uploads": (re.compile(r"\$_FILES\b"), "SECURITY/CVE: $_FILES upload handling"),
    "RISK_upload_progress": (re.compile(r"upload_progress", re.I), "SECURITY/CVE: session.upload_progress reference"),
    "RISK_error_reporting": (re.compile(r"\berror_reporting\s*\("), "INFO: error_reporting() call"),
}

EXT_CHECKS = {
    "mysqli": re.compile(r"\bmysqli_\w+\s*\(|new\s+mysqli\b"),
    "pdo": re.compile(r"\bnew\s+PDO\b"),
    "curl": re.compile(r"\bcurl_init\s*\("),
    "gd": re.compile(r"\bimagecreate(from)?\w*\s*\("),
    "mbstring": re.compile(r"\bmb_\w+\s*\("),
    "xml/dom/simplexml": re.compile(r"\b(simplexml_load_|xml_parser_create|new\s+DOMDocument)\b"),
    "zip": re.compile(r"\b(new\s+ZipArchive|zip_open)\b"),
    "iconv": re.compile(r"\biconv\s*\("),
    "openssl": re.compile(r"\bopenssl_\w+\s*\("),
    "ldap": re.compile(r"\bldap_connect\s*\("),
    "intl": re.compile(r"\b(Collator|NumberFormatter|IntlDateFormatter)\b"),
    "fileinfo": re.compile(r"\bfinfo_open\s*\("),
    "zlib/gz": re.compile(r"\bgz(open|encode|compress|deflate)\s*\("),
    "soap": re.compile(r"\bnew\s+Soap(Client|Server)\b"),
}

CLASS_RE = re.compile(r"^\s*(?:abstract\s+|final\s+)?class\s+([a-zA-Z_][a-zA-Z0-9_]*)", re.M)


def main():
    parser = argparse.ArgumentParser(description="Static PHP 8.x compatibility scanner")
    parser.add_argument("target_dir", help="Path to PHP source directory")
    parser.add_argument("--exclude", default="vendor,node_modules,.git", help="Comma-separated directory names to exclude")
    parser.add_argument("--max-samples", type=int, default=5, help="Max sample hits printed per rule")
    args = parser.parse_args()

    root = os.path.abspath(args.target_dir)
    if not os.path.isdir(root):
        print(f"ERROR: Directory not found: {root}", file=sys.stderr)
        sys.exit(1)

    exclude_dirs = {d.strip().lower() for d in args.exclude.split(",") if d.strip()}
    results = defaultdict(list)
    php4_ctors = []
    ext_hits = defaultdict(int)
    total_files = 0
    total_lines = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d.lower() not in exclude_dirs]
        for fn in filenames:
            if not fn.lower().endswith((".php", ".inc", ".phtml")):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except OSError:
                continue
            lines = content.splitlines()
            total_files += 1
            total_lines += len(lines)

            for m in CLASS_RE.finditer(content):
                cname = m.group(1)
                if re.search(rf"\bfunction\s+{re.escape(cname)}\s*\(", content, re.I):
                    if not re.search(r"\bfunction\s+__construct\s*\(", content, re.I):
                        php4_ctors.append((rel, cname))

            for ename, ere in EXT_CHECKS.items():
                cnt = len(ere.findall(content))
                if cnt:
                    ext_hits[ename] += cnt

            for ln, line in enumerate(lines, 1):
                s = line.strip()
                if s.startswith("//") or s.startswith("*") or s.startswith("#"):
                    continue
                for key, (rx, _) in PATTERNS.items():
                    if rx.search(line):
                        results[key].append((rel, ln, s[:120]))

    print(f"=== PHP 8.x COMPATIBILITY SCAN: {root} ===")
    print(f"Excluded dirs: {sorted(exclude_dirs)}")
    print(f"Scanned files: {total_files} | Total lines: {total_lines}")

    if php4_ctors:
        print(f"\n=== PHP4-STYLE CONSTRUCTORS ({len(php4_ctors)}) ===")
        for rel, cname in php4_ctors[:15]:
            print(f"  {rel}: class {cname}")

    print("\n=== PATTERN SUMMARY ===")
    for key, (_, desc) in PATTERNS.items():
        hits = results.get(key, [])
        if not hits:
            continue
        print(f"\n[{key}] ({len(hits)} hits) — {desc}")
        if key not in ("RISK_superglobals", "RISK_count_sizeof", "RISK_array_funcs"):
            for rel, ln, txt in hits[: args.max_samples]:
                print(f"    {rel}:{ln} -> {txt}")

    print("\n=== DETECTED PHP EXTENSIONS ===")
    if ext_hits:
        for ename, cnt in sorted(ext_hits.items(), key=lambda kv: -kv[1]):
            print(f"  {ename:20s}: {cnt} occurrences")
    else:
        print("  (none detected)")


if __name__ == "__main__":
    main()
