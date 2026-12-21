# Plan: Word Frequency Counter

## Goal
Implement a small Python module that counts word frequencies in a text string.

## Requirements
1. Provide a function `word_frequency(text: str) -> dict[str, int]` that:
   - Splits the input text into words.
   - Normalizes each word to lowercase.
   - Strips leading/trailing punctuation from each word.
   - Returns a dictionary mapping each word to its occurrence count.

2. Provide a function `top_words(text: str, n: int) -> list[tuple[str, int]]` that:
   - Returns the top `n` most frequent words as a list of `(word, count)` tuples.
   - Ties are broken alphabetically (ascending).
   - If `n` exceeds the number of unique words, return all unique words.
   - If `n <= 0`, return an empty list.

## Edge Cases
-