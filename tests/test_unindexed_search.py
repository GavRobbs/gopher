import pytest
import src.gopher.utils.search as search
import src.gopher.utils.match as match

@pytest.fixture
def sample_dir(tmp_path):
    #This fixture creates the test directory for our unindexed search

    #These are the root files
    root_text_file = tmp_path / "python.txt"
    root_text_file.write_text("Python is a programming language.\nI enjoy python programming.\nPYTHON is versatile.\nPython and Python again.\n")

    root_notes_file = tmp_path / "notes.txt"
    root_notes_file.write_text("Buy groceries.\nRead a book.\nGo to the gym.")

    root_md_file = tmp_path / "root.md"
    root_md_file.write_text("# Programming\nPython is useful.\nJava is also useful.")

    root_binary_file = tmp_path / "binary.bin"
    #\xff is an invalid utf-8 character, so this file should be skipped by the search function,
    # even if it contains the search term "Python"
    root_binary_file.write_bytes(b"Python is useful.\xff")

    root_empty_file = tmp_path / "empty.txt"
    root_empty_file.write_text("")

    test_subdir = tmp_path / "subdir"
    test_subdir.mkdir()

    subdir_text_file = test_subdir / "subdir_file.txt"
    subdir_text_file.write_text("This is a file in a subdirectory.\nIt contains some text.\nPython is mentioned here.")

    subdir_notes_file = test_subdir / "subdir_notes.md"
    subdir_notes_file.write_text("Subdirectory notes.\nRemember to go to the gym.\nDon't forget to read.")

    test_empty_dir = tmp_path / "empty_dir"
    test_empty_dir.mkdir()

    return tmp_path

def test_unindexed_search_ci(sample_dir):
    #Test case insensitive search for the word "Python" in the sample directory
    expected_results = [
        match.ContentMatch(sample_dir / "python.txt", [(1, "Python is a programming language."), (2, "I enjoy python programming."), (3, "PYTHON is versatile."), (4, "Python and Python again.")]),
        match.ContentMatch(sample_dir / "root.md", [(2, "Python is useful.")]),
        match.ContentMatch(sample_dir / "subdir" / "subdir_file.txt", [(3, "Python is mentioned here.")])
        ]
    results = [result for result in search.search_files(sample_dir, "Python") if result is not None]
    expected_results.sort(key=lambda x: str(x.filepath))
    results.sort(key=lambda x: str(x.filepath))

    assert results == expected_results

def test_unindexed_search_cs(sample_dir):
    #Test case sensitive search for the word "Programming" in the sample directory
    expected_results = [
        match.ContentMatch(sample_dir / "root.md", [(1, "# Programming")]),
        ]
    results = [result for result in search.search_files(sample_dir, "Programming", case_sensitive=True) if result is not None]

    expected_results.sort(key=lambda x: str(x.filepath))
    results.sort(key=lambda x: str(x.filepath))
    assert results == expected_results

def test_regex_search(sample_dir):
    #Test regex search for the pattern "P\w+" in the sample directory
    #Note that this excludes "python" because the regex is case sensitive by default
    expected_results = [
        match.ContentMatch(sample_dir / "python.txt", [(1, "Python is a programming language."), (3, "PYTHON is versatile."), (4, "Python and Python again.")]),
        match.ContentMatch(sample_dir / "root.md", [(1, "# Programming"), (2, "Python is useful.")]),
        match.ContentMatch(sample_dir / "subdir" / "subdir_file.txt", [(3, "Python is mentioned here.")])
        ]
    results = [result for result in search.search_files(sample_dir, r"P\w+", is_regex=True) if result is not None]

    expected_results.sort(key=lambda x: str(x.filepath))
    results.sort(key=lambda x: str(x.filepath))
    assert results == expected_results

def test_extension_only_search(sample_dir):
    #Test searching for files with a specific extension (".txt") in the sample directory
    expected_results = [
            match.ContentMatch(sample_dir / "notes.txt", [(3, "Go to the gym.")]),
        ]
    results = [result for result in search.search_files(sample_dir, "gym", suffix=".txt") if result is not None]

    expected_results.sort(key=lambda x: str(x.filepath))
    results.sort(key=lambda x: str(x.filepath))
    assert results == expected_results

def test_sort_limit(sample_dir):

    #Test sorting by filename and limiting the number of results to 1
    expected_results = [
        match.ContentMatch(sample_dir / "notes.txt", [(2, "Read a book.")]),
        ]
    results = [result for result in search.search_files(sample_dir, "read") if result is not None]

    #Sort by filename
    results.sort(key=lambda x: str(x.filepath))
    #Limit to 1 result
    results = results[0:1]

    assert results == expected_results

def test_invalid_directory(sample_dir):
    #Test searching in an invalid directory
    invalid_dir = sample_dir / "non_existent_directory"
    results = [result for result in search.search_files(invalid_dir, "Python") if result is not None]
    assert results == []



