import logging
import sys
import argparse
import puz
import json
from pathlib import Path
from fetcher import (
    fetch,
    DATE_MINIMUM,
    DATE_FMT,
    ESCAPED_DATE_FMT,
    DATE_FMT,
    LATEST_RELEASE_DATE
)
from exceptions import (
    InvalidDateError,
    FetchError,
    ParseError
)
from puzGenerator import create_puz

FILE_DATE_FMT = "%Y-%m-%d"

parser = argparse.ArgumentParser(
                    prog='NYT Syndicated Crossword Fetcher',
                    description="""
                    Obtains crossword data from the Seattle Times Syndicated 
                    releases of the New York Times Crossword 
                    https://www.seattletimes.com/games-nytimes-crossword/
                    """,
                    epilog='')
parser.add_argument('-d', '--date', dest="date", action='store', help=f"syndicated release date, must be in the form {ESCAPED_DATE_FMT}. date must be after {DATE_MINIMUM.strftime(DATE_FMT)} and no later than 14 days ago. if this is ommitted, the latest syndicated release is targetted.")
parser.add_argument('-p', '--path', dest="path", action='store', help=f"a file path to write .puz data to. If this is ommited, internal puzzle data is printed to stdout.")
parser.add_argument('-k', '--format', dest="format", choices=["puz","json"], default="puz", help="format to write the puzzle data in")
parser.add_argument('-v', '--verbose', dest="verbose", action='store_true', help="print logging information to stdout")
args = parser.parse_args()

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers= 
        [ logging.FileHandler("log.log"), logging.StreamHandler(sys.stdout) ] 
        if args.verbose else 
        [ logging.FileHandler("log.log") ] 

)

try:


    puzzleData = fetch() if args.date == None else fetch(args.date)

    if args.path is not None:

        filePath = Path(args.path)

        if ( not filePath.exists() ):
            print(f"no such directory : {args.path}")
            exit(1)

        fileName = f"NYT-{args.date if not args.date == None else LATEST_RELEASE_DATE.strftime(FILE_DATE_FMT)}.{args.format}"
        filePath = filePath.joinpath(fileName)

        if args.format == "json":
            with open(filePath, "w", encoding="utf-8") as f: 
                f.write(json.dumps(puzzleData))
        else:
            try: 
                puzpuz = create_puz(puzzleData)
                if args.format == "puz":
                    puzpuz.save(filePath)
            except Exception as ex:
                logging.error(str(ex))
                print(f"an error has occured trying to write the puzzle data to {args.file}")
    else:
        print(puzzleData)
except InvalidDateError as ide:
    print(f"{ide.date} is an invalid date because {ide.message}")
    exit(1)
except FetchError as fe:
    print(f"an error occured fetching the crossword data from the remote resource, see logs for more info")
    exit(2)
except ParseError as pe:
    print(f"an error occured parsing the crossword data, see logs for more info")
    exit(3)

