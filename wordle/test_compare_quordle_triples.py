from pathlib import Path

import compare_quordle_triples


def test_score_word_uses_all_triplets_against_fixture_word_list():
    word_list_path = Path(__file__).with_name("test_q_word_list.txt")
    word_list = [line.strip().upper() for line in word_list_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    assert compare_quordle_triples.score_word(["SUPER", "BRUSH", "RESET"], word_list) == 60
