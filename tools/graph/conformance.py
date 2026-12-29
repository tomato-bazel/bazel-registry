#!/usr/bin/env python3
"""Validate the module graph against the convention contract, as a ratchet.

Runs SHACL over graph.py's ecosystem.ttl. Warnings are listed. A violation fails
the run unless conformance-baseline.txt lists it. A line there that no longer
applies is reported, so that it gets removed and the violation can't come back.
Each line is `<module> <what is missing>`, for example `rules_astro LICENSE`.

Needs pyshacl. Usage:
  conformance.py --data ecosystem.ttl --shapes conventions.shacl.ttl \\
                 --baseline conformance-baseline.txt [--summary FILE]
"""

import argparse
import os
import pathlib
import sys

from pyshacl import validate
from rdflib import RDF, Graph, Namespace

SH = Namespace("http://www.w3.org/ns/shacl#")


def findings(data, shapes):
    """{(severity, "module what")} for every SHACL result."""
    data, shapes = Graph().parse(data), Graph().parse(shapes)
    targets = {node for target in shapes.objects(None, SH.targetClass) for node in data.subjects(RDF.type, target)}
    if not targets:
        sys.exit("nothing in the graph is of a class the contract is about, so there is nothing to check")
    _, report, _ = validate(data, shacl_graph=shapes, allow_warnings=True)
    out = set()
    for result in report.subjects(RDF.type, SH.ValidationResult):
        module = str(report.value(result, SH.focusNode)).rsplit("#", 1)[-1]
        what = str(report.value(result, SH.resultPath)).rsplit("#", 1)[-1].removeprefix("has_")
        severity = str(report.value(result, SH.resultSeverity)).rsplit("#", 1)[-1]
        out.add((severity, f"{module} {what}"))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", required=True)
    parser.add_argument("--shapes", required=True)
    parser.add_argument("--baseline", type=pathlib.Path, required=True)
    parser.add_argument("--summary", type=pathlib.Path)
    args = parser.parse_args()

    found = findings(args.data, args.shapes)
    violations = {f for severity, f in found if severity == "Violation"}
    warnings = {f for severity, f in found if severity != "Violation"}
    lines = [line.split("#")[0].strip() for line in args.baseline.read_text().splitlines()]
    known = {line for line in lines if line}

    new, fixed = sorted(violations - known), sorted(known - violations)
    report = ["## Convention conformance", ""]
    for title, items in (
        ("New violations. Fix the repository", new),
        (f"Fixed. Remove from {args.baseline.name}", fixed),
        ("Known violations", sorted(violations & known)),
        ("Warnings", sorted(warnings)),
    ):
        report += [f"### {title} ({len(items)})", "", *(f"- {i}" for i in items), ""]
    text = "\n".join(report)
    print(text)
    if args.summary:
        with args.summary.open("a") as f:
            f.write(text + "\n")
    if os.environ.get("GITHUB_ACTIONS"):
        for item in new:
            print(f"::error title=New convention violation::{item}")
        for item in fixed:
            print(f"::warning title=Remove from {args.baseline.name}::{item}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
