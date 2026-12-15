import logging

def logAndRaise(exception, message):
    """
        Log a message and raise an exception
        with the exception = Exception class
        or if the exception is an exception instance
        just reraise the exception.

        TODO: and an optional method parameter to specify the logging level
        I want critical errors to be logged as such
    """
    logging.error(message)
    if isinstance(exception, type):
        raise exception(message)
    else:
        raise exception


class InvalidDateError(Exception):
    """Invalid Date"""

    def __init__(self, message,date=None):
        super().__init__(message)
        self.message = message
        self.date = date

    def __str__(self):
        return f" invalid date : {date}, message : {message}"

# Fetch

class FetchError(Exception):
    """Base error for fetch request"""

    def __init__(self, message):
        super().__init__(message)
        self.message = message

class FetchNetworkError(FetchError):
    """Unable to access remote resources"""
    def __init__(self, message):
        super().__init__(message)
        self.message = message

# Parse

class ParseError(Exception):
    """Base error for crossword parsing"""

    def __init__(self, message):
        super().__init__(message)
        self.message = message

class ParseUnsupportedError(ParseError):
    """Unable to parse crossword data due to unsupported features"""
    def __init__(self, message):
        super().__init__(message)
        self.message = message

