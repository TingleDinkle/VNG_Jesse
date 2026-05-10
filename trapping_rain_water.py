def trap(height: list[int]) -> int:
    n = len(height)
    if n <= 2:
        return 0

    left, right = 0, n - 1
    left_max, right_max = height[0], height[n - 1]
    water = 0

    while left < right:
        if left_max <= right_max:
            left += 1
            left_max = max(left_max, height[left])
            water += left_max - height[left]
        else:
            right -= 1
            right_max = max(right_max, height[right])
            water += right_max - height[right]

    return water


# ---------- Verification ----------
if __name__ == "__main__":
    tests = [
        ([4, 2, 3],                              1),
        ([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], 6),
        ([4, 2, 0, 3, 2, 5],                     9),
        ([3, 0, 0, 2, 0, 4],                     10),
        ([1, 2, 3, 4, 5],                         0),
        ([5, 4, 3, 2, 1],                         0),
        ([],                                      0),
        ([5],                                     0),
        ([5, 2],                                  0),
    ]

    all_passed = True
    for height, expected in tests:
        actual = trap(height)
        status = "PASS" if actual == expected else "FAIL"
        if status == "FAIL":
            all_passed = False
        print(f"{status}  trap({height}) = {actual}  (expected {expected})")

    print(f"\n{'All tests passed!' if all_passed else 'Some tests FAILED.'}")
