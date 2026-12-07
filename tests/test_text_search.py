import src.gopher.utils.match as match
import pytest

@pytest.fixture
def sample_file(tmp_path):
    # Create a sample file with some content
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello World\nThis is a test file.\nGoodbye World.\nIt's for the best.")
    return file_path

def test_case_insensitivity():
    assert(match.check_match("hello", "Hello World", False, False))

def test_case_sensitivity():
    assert not(match.check_match("hello", "Hello World", case_sensitive=True, is_regex=False))

def test_regex():
    #This should match "orders"
    assert match.check_match(r"\sord\w", "You must obey your orders!", is_regex=True, case_sensitive=False)

@pytest.mark.parametrize("query, case_sensitive, line_number_matches", [("World", True, [1, 3]), ("TEST", False, [2,])])
def test_find_word_in_file(sample_file, query, case_sensitive, line_number_matches):

    """This looks for words in the file using both case sensitive and insensitive parameters"""
    try:
        cm_results = match.search_file(sample_file, query, is_regex=False, case_sensitive=case_sensitive)

        #We should get a match result
        assert cm_results is not None

        #We compare the size of the match result lines to what we expect
        assert len(cm_results.lines) == len(line_number_matches)

        #Create the set of line numbers from the content matches
        #Check if the expected result set is a subset of the result set
        #The two sets should be identical so their difference should produce the empty set
        result_set = set()
        expected_result_set = set(line_number_matches)

        for entry in cm_results.lines:
            result_set.add(entry[0])

        assert expected_result_set.issubset(result_set) and not (result_set - expected_result_set)

    except Exception as e:
        assert False

def test_find_regex_in_file(sample_file):
    """This looks for a regex pattern match in a file"""

    try:
        cm_results = match.search_file(sample_file, r"\west", is_regex=True, case_sensitive=False)
        assert cm_results is not None

        #We expect to see "This is a test file" and "It's for the best"
        assert len(cm_results.lines) == 2

        #Same subtraction logic as above
        result_set = set()
        expected_result_set = set([2, 4])

        for entry in cm_results.lines:
            result_set.add(entry[0])

        assert expected_result_set.issubset(result_set) and not (result_set - expected_result_set)

    except Exception as e:
        assert False

