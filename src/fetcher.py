import requests
import datetime
import json
import logging
from exceptions import (
    InvalidDateError,
    FetchError,
    FetchNetworkError,
    ParseError,
    ParseUnsupportedError
)
from exceptions import logAndRaise


DATE_MINIMUM = datetime.datetime.fromisoformat("2002-01-01").date()
DATE_FMT = "%Y/%m/%d"
ESCAPED_DATE_FMT = "%%Y/%%m/%%d"
LATEST_RELEASE_DATE = datetime.date.today() + datetime.timedelta(days=-14)

def fetch(dateString=None):
    return  _fetch_by_date(dateString)

def _fetch_by_date(dateString):
    """
    Fetch the NYT crossword for the given dateString, if no dateString is provided
    fetch the latest crossword release. Note, the puzzles comes from the syndicated
    times, and so the latest puzzle is 2 weeks old.
    Args:
        dateString (string) : the target crossword release date "%Y/%m/%d"
        dateString (string) : must be in format {DATE_FMT}",
        dateString (string) : must be after {DATE_MINIMUM}",
        dateString (string) : must be before {str(datetime.datetime.now().date() + datetime.timedelta(days=1))}"
            
    Returns:
        puzzleData
    Raises:
        InvalidDateError
        FetchError
        ParseError
    """

    date = None

    if (dateString is None):
        date = LATEST_RELEASE_DATE
    else:
        try:
            date = datetime.datetime.strptime(dateString, DATE_FMT).date()
        except ValueError:
            logAndRaise(InvalidDateError, f"Unable to parse date format {dateString}, it should be in the form {DATE_FMT}")

    if date < DATE_MINIMUM:
        logAndRaise( InvalidDateError, f"date {date.strftime(DATE_FMT)} is before the minimum date {DATE_MINIMUM.strftime(DATE_FMT)}")
    if date > datetime.datetime.now().date():
        logAndRaise( InvalidDateError, f"date {date.strftime(DATE_FMT)} is after the lastest supported date {LATEST_RELEASE_DATE.strftime(DATE_FMT)}")

    text = _get_puzzle_by_date(date)
    response = _parse_puzzle_file(text)
    return response


def _get_puzzle_by_date(date):
    """
    Args:
        date (date) : crossword release date to fetch
    Returns:
        the raw crossword data from nytsyn.pzzl.com for the given release date
    Raises:
        FetchNetworkError:
    """
    try:
        baseUrl = 'https://nytsyn.pzzl.com/nytsyn-crossword-mh/nytsyncrossword?date='
        url = baseUrl + date.strftime("%y%m%d")
        response = requests.get(url)
        response.raise_for_status()
    except requests.exceptions.Timeout as e:
        logAndRaise(FetchNetworkError, f"Timeout trying to GET {url} : {str(e)} ")
    except requests.exceptions.RequestException as e:
        logAndRaise(FetchNetworkError, f"Failed to GET {url} : {str(e)}")
    return response.content.decode('utf-8', errors='ignore')


def _parse_puzzle_file(text):
    """
    Args:
        text (string) : text from file retrieved from nytsyn.pzzl.com endpoint
    Returns:
        formatted crossword puzzle data
    Raises:
        FetchParsingError:
        FetchUnsupportedError:
    """

    lines = text.split('\n')

    # 0 is ARCHIVE
    # 2 is YYMMDD
    # 4 is Puzzle Name
    # 6 is Author(s)
    # 8 is puzzle width
    # 10 is puzzle height
    # 16 is start of puzzle geometry : lineHeight = G
    # 16+G+1 is Across clues : acrossCluesCount = C
    # (16+G+1) + C + 1 is Down Clues : DownCluesCount = D

    ###################################
    # Integrity Check "ARCHIVE" Line
    ###################################
    if lines[0] != "ARCHIVE":
        logAndRaise(FetchParsingError,
                    "format appears off, expected ARCHIVE as first line")

    ###################################
    # Puzzle Data
    ###################################

    #releaseDate = lines[2]  # yymmdd -> yyyymmdd
    #releaseDate = "20"+releaseDate
    #releaseDate = datetime.datetime.strptime(releaseDate, '%Y%m%d')

    title = lines[4]
    author = lines[6]
    rows = int(lines[8])
    columns = int(lines[10])
    acrossClueCount = int(lines[12])
    downClueCount = int(lines[14])

    ###################################
    # Extract Solution Geometry
    ###################################

    solution = [['*'] * (columns+1) for i in range(0, rows+1)]
    ln = 16
    while (lines[ln] != ""):
        line = lines[ln]
        if "," in line:
            logAndRaise(FetchUnsupportedError,
                        "Solution geometry contains \",\" characters")
        elif "." in line:
            logAndRaise(FetchUnsupportedError,
                        "Solution geometry contains \".\" characters")
        elif "^" in line:
            logAndRaise(FetchUnsupportedError,
                        "Solution geometry contains \"^\" characters")
        elif len(line) != columns:
            logAndRaise(FetchUnsupportedError,
                        f"Solution geometry contradicts row length : line length {len(line)} columns {columns}")

        for i, c in enumerate(line):
            solution[ln-16][i] = c
        ln += 1

    ###################################
    # Extract Across Clues
    ###################################
    acrossClues = []
    ln += 1
    acrossStop = ln + acrossClueCount
    while (ln != acrossStop):
        acrossClues.append(lines[ln])
        ln += 1
    # Integrity Check AC matches actual
    if len(acrossClues) != acrossClueCount:
        logAndRaise(FetchParsingError,
                    f"Across Clues Count Integrity Check Failed : expected {acrossClueCount} got {len(acrossClues)}")

    ###################################
    # Extract Down Clues
    ###################################
    downClues = []
    ln += 1
    downStop = ln + downClueCount
    while (ln != downStop):
        downClues.append(lines[ln])
        ln += 1
    # Integrity Check DC matches actual
    if len(downClues) != downClueCount:
        logAndRaise(FetchParsingError,
                    f"Down Clues Count Integrity Check Failed : expected {downClueCount} got {len(downClues)}")

    ###################################
    # Reconstitute into standard format
    ###################################

    clues = []

    for j in range(0, rows):
        for i in range(0, columns):

            # not a word start
            if solution[j][i] == '#':
                continue

            # encountered start of across clue
            if i != (columns-1) and (i == 0 or solution[j][i-1] == '#'):
                # parse answer
                answer = ""
                x = i
                while x != (columns) and solution[j][x] != '#':
                    answer += solution[j][x]
                    x += 1
                # reconsitute
                prompt = acrossClues.pop(0)
                clues.append({
                    "x": i,
                    "y": j,
                    "i": acrossClueCount - len(acrossClues),
                    "d": "across",
                    "prompt": prompt,
                    "answer": answer
                })

            # encountered start of down clue
            if j != (rows-1) and (j == 0 or solution[j-1][i] == '#'):
                # parse answer
                answer = ""
                y = j
                while y != (rows) and solution[y][i] != '#':
                    answer += solution[y][i]
                    y += 1
                prompt = downClues.pop(0)
                clues.append({
                    "x": i,
                    "y": j,
                    "i": downClueCount - len(downClues),
                    "d": "down",
                    "prompt": prompt,
                    "answer": answer
                })

    response = {
        "columns": columns,
        "rows": rows,
        "clues": clues,
        "title": title,
        "author": author
        #"releaseDate": str(releaseDate.date())
    }

    return response
