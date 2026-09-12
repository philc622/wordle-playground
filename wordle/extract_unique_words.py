#!/usr/bin/env python3
"""
Extract unique words from a file formatted as:
id,date,WORD1,WORD2,WORD3,WORD4

Usage:
    python extract_words.py input.txt output.txt
"""

import sys


def extract_unique_words(input_path, output_path):
    seen = set()
    ordered_words = []

    with open(input_path, "r", encoding="utf-8") as infile:
        for line in infile:
            line = line.strip()
            if not line:
                continue

            parts = line.split(",")
            # First two fields are id and date; the rest are words
            words = parts[2:]

            for word in words:
                word = word.strip()
                if word and word not in seen:
                    seen.add(word)
                    ordered_words.append(word)

    with open(output_path, "w", encoding="utf-8") as outfile:
        for word in ordered_words:
            outfile.write(word + "\n")

    print(f"Wrote {len(ordered_words)} unique words to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python extract_words.py <input_file> <output_file>")
        sys.exit(1)

    extract_unique_words(sys.argv[1], sys.argv[2])