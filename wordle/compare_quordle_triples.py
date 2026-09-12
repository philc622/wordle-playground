import argparse
import json
import os
import sys

try:
    from wordle.scorer import scoreGuess
except ImportError:
    from scorer import scoreGuess

def rank_words(triplets: list[str], word_list: list[str], verbose: bool = False) -> list[tuple[str, int]]:
    """
    Returns a list of (word, total_score) tuples sorted descending by score.
    """
    n = len(word_list)
    scores = []

    for i, word in enumerate(word_list):
        if verbose and i % 100 == 0:
            print(f"  Scoring word {i+1}/{n}...", end="\r", flush=True)
        total = score_word(word, word_list)
        scores.append((word, total))

    if verbose:
        print()  # newline after progress

    scores.sort(key=lambda x: x[1], reverse=True)
    return scores

def score_word(words: list[str], word_list: list[str]) -> int:
    """Return the total score of guessing `word` against every word in the list."""
    total = 0
    for word in words:
        for solution in word_list:
            for ch in scoreGuess(word, solution):
                total += int(ch)
    return total

def main():
    if len(sys.argv) != 5:
        print("Rank the given triplet of worlds against the given list")
        print("Usage: python extract_words.py word1 word2 word3 <word_file>")
        sys.exit(1)


    word_list_path = os.path.join(os.path.dirname(__file__), sys.argv[4])
    try:
        with open(word_list_path, "r") as f:
            word_list = [line.strip().upper() for line in f]
    except Exception as e:
        print(f"Error loading word list from {word_list_path}: {e}")
        return

    print(f"Scoring {len(word_list)} words against {sys.argv[1]}, {sys.argv[2]}, {sys.argv[3]}")


    ranked = score_word([sys.argv[1], sys.argv[2], sys.argv[3]], word_list)
    print(f"{ranked}")


if __name__ == "__main__":
    main()
