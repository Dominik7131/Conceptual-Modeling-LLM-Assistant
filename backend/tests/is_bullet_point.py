import sys

sys.path.append(".")
from utils import text_utility


def is_bullet_point_test():

    expected_results = {
        "": False,
        "- text": True,
        "* text": True,
        "• text": True,
        "(a) text": True,
        "(iv) text": True,
        "I) text": True,
        "a. text": True,
        "15) text": True,
        "3. text": True,
        "IV. text": True,
        "aa) text": True,
        "Text": False,
        "A": False,
        "-": False,
        "1.": False,
        "Hi.": False,
        "Mr. Smith runs the library.": False,
        "No. 5 is the main branch.": False,
        "(The library is public.)": False,
        "-5 degrees is cold.": False,
    }

    are_all_tests_passing = True

    for text, expected_result in expected_results.items():
        actual_result = text_utility.is_bullet_point(text)
        if actual_result != expected_result:
            are_all_tests_passing = False
            print(f"Test failed for {text!r}:\n- Expected output: {expected_result}\n- Actual output: {actual_result}")

    if not are_all_tests_passing:
        sys.exit(1)

    print("All tests are passing")


def main():

    is_bullet_point_test()


if __name__ == "__main__":
    main()
