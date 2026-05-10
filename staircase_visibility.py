def f(heights):
    result = []
    max_so_far = float('-inf')
    for i, h in enumerate(heights):
        if h > max_so_far:
            result.append(i)
            max_so_far = h
    return result


# ---------- Verification ----------
if __name__ == "__main__":
    tests = [
        ([3, 1, 4, 1, 5], [0, 2, 4]),
        ([1, 2, 3, 4, 5], [0, 1, 2, 3, 4]),
        ([5, 4, 3, 2, 1], [0]),
        ([3, 3, 3],       [0]),
        ([1, 3, 2, 4],    [0, 1, 3]),
        ([],               []),
    ]

    all_passed = True
    for heights, expected in tests:
        actual = f(heights)
        status = "PASS" if actual == expected else "FAIL"
        if status == "FAIL":
            all_passed = False
        print(f"{status}  f({heights}) = {actual}  (expected {expected})")

    print(f"\n{'All tests passed!' if all_passed else 'Some tests FAILED.'}")
