import logging
import argparse
from fetcher import fetch
from exceptions import (
    InvalidDateError,
    FetchError,
    ParseError
)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("log.log"),
    ],
)

parser = argparse.ArgumentParser(
                    prog='NYT IPUZ Fetcher',
                    description='Generates IPUZ files for NYT crossword puzzles',
                    epilog='')
parser.add_argument('-date', '--date', action='store')
args = parser.parse_args()

try:
    print( fetch() if args.date == None else fetch(args.date) )
except InvalidDateError as ide:
    print(f"{ide.date} is an invalid date because {ide.message}")
    exit(1)
except FetchError as fe:
    print(f"an error occured fetching the crossword data from teh remote resource, see logs for more info")
    exit(2)
except ParseError as pe:
    print(f"an error occured parsing the crossword data, see logs for more info")
    exit(3)

