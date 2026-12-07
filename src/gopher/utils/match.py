import re
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class ContentMatch:
    """ We use this data class to store the lines inside a file that match the search term"""
    filepath: Path
    lines: list[tuple[int, str]] = field(default_factory=list)

    def __str__(self):
        output_str = f"In file {self.filepath}: \r\n"
        for line in self.lines:
            output_str = output_str + f"\t(Line {line[0]}): " + line[1] + "\r\n"
        return output_str

    def __eq__(self, other):

        if not isinstance(other, ContentMatch):
            return False

        if self.filepath.resolve() != other.filepath.resolve():
            return False

        #Just use a set to make the comparison easier

        test_self_set = set(self.lines)
        test_other_set = set(other.lines)

        return test_self_set == test_other_set

def check_match(query: str | re.Pattern, line: str, is_regex: bool, case_sensitive: bool) -> bool:
    """ Checks if a query string matches the line, either as a case sensitive or insensitive string or as a regex. Regex is case sensitive by default, but the program technically overrides it with its default case insensitive behavior. Returns True if there is a match, False otherwise"""
    if not is_regex:
        if case_sensitive:
            if query in line:
                return True
            else:
                return False
        else:
            if query.casefold() in line.casefold():
                return True
            else:
                return False

    if re.search(query, line) is None:
        return False
    else:
        return True

def search_file(fp : Path, query: str | re.Pattern, is_regex: bool, case_sensitive: bool) -> ContentMatch | None:
    """ Searches a specified file to get all the line numbers at which a specific word is found"""

    cm = None

    try:
        with fp.open(mode="r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
    
                if check_match(query, line, case_sensitive=case_sensitive, is_regex=is_regex):
                    if cm is None:
                        cm = ContentMatch(fp, [(line_number, line.rstrip())])
                    else:
                        cm.lines.append((line_number, line.rstrip()))
    except (UnicodeDecodeError, OSError):
        cm = None

    return cm