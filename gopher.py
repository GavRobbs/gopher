import argparse
import utils.search
import re
from pathlib import Path

if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog="gopher")
    parser.add_argument("directory", help="The directory you want to search in")
    parser.add_argument("query", help="The query string, either as text or regex")
    parser.add_argument("-r", "--regex", action="store_true", help="Use regex for the query string")
    parser.add_argument('-c', "--case-sensitive", action="store_true", help="Enable case sensitive search.")
    parser.add_argument("-s", "--sort", choices=["filename", "count", "none"], default="none", help= "Sort the results by filename or number of matching lines or traversal order")
    parser.add_argument("-l", "--limit", type=int, default=None, help="Maximum number of matching files")
    parser.add_argument("-m", "--mode", default='c', help="Look for (d)irectories only, (f)iles only, (c)ontent only or (a)ll of the above. Options can also be stacked.")
    parser.add_argument("--ext", help="Only search in files with a specified extension (don't forget the leading dot) eg. --ext .py")
    args = parser.parse_args()    

    search_directory = Path(args.directory)
    search_term = args.query

    search_limit = None

    search_limit = args.limit
    if search_limit is not None:
        #Just in case anyone wants to get clever with negative numbers
        search_limit = abs(search_limit)

    file_matches = []
    directory_matches = []
    content_matches = []

    dots = 0
    check_dirs = True if 'a' in args.mode or 'd' in args.mode else False
    check_files = True if 'a' in args.mode or 'f' in args.mode else False
    check_content = True if 'a' in args.mode or 'c' in args.mode else False

    try:

        if args.regex:
            search_term = re.compile(search_term)

        for result in utils.search.search_files(search_directory=search_directory, query=search_term, suffix=args.ext, is_regex=args.regex, case_sensitive=args.case_sensitive):
            if result is not None:
                content_matches.append(result)
                print("\r\033[2K\033[33mSearching" + "." * dots + "\033[0m", end="", flush=True)
                dots = (dots + 1) % 4

        print("\r\033[2K\033[33mComplete!\033[0m", flush=True)

        if check_content:
            print("\033[34mMatching file contents: \033[0m")
            if args.sort:

                if args.sort == 'count':
                    content_matches.sort(key=lambda x: len(x.lines), reverse=True)
                elif args.sort == 'filename':
                    content_matches.sort(key=lambda x: str(x.filepath).casefold())
                else:
                    pass

            if search_limit is not None:
                content_matches = content_matches[0 : search_limit]
            for content in content_matches:
                print(content)
            print("\r\n")

    except re.error:
        print("Invalid regex! \r\n")