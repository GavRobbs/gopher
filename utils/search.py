import pathlib
import re
from typing import Generator
from .match import ContentMatch, check_match, search_file

def search_files(search_directory: pathlib.Path, query: re.Pattern | str, is_regex=False, case_sensitive=False, suffix=None) -> Generator[ContentMatch]:

    """This function does an unindexed search of the files in a directory. It runs as a generator and yields ContentMatch objects for each file that has a match. It can be used to search for a string or a regex pattern in the contents of files in a directory and its subdirectories. It can also filter by file extension if specified."""    
    
    for dirpath, directories, files in search_directory.walk():
        for inspect_file in files:
            final_file_path = dirpath / inspect_file
        
            if suffix is not None:
                #If we've specified an extension, make sure the file has that extension before we check the contents.
                #Extensions are always case insenstive.
                if final_file_path.suffix.lower() != suffix.lower():
                    continue
        
            cm = None
            try:
                cm = search_file(final_file_path, query, is_regex=is_regex, case_sensitive=case_sensitive)
            except (UnicodeDecodeError, OSError):
                cm = None
            except re.error as e:
                raise e
            finally:
                yield cm

    yield None