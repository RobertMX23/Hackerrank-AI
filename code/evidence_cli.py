from __future__ import annotations
import argparse
import logging
from pathlib import Path
from evidence import EvidenceEngine

def main() -> None:
    parser = argparse.ArgumentParser(description="Print a cutoff-aware case evidence package")
    parser.add_argument("case_id")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    print(EvidenceEngine(args.root).build_case_evidence(args.case_id).to_json())

if __name__ == "__main__": main()