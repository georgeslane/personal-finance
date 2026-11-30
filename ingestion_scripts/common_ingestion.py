import pdfplumber


class StatementReader:
    def __init__(self):
        """Initialises the class used to read statement pdfs.
        """

    def get_table_objects(self, filepath:str) -> list[list]:
        """Gets a list of records (themselves lists) from all the tables in the statement document.

        Args:
            filepath (Str): The filepath of the statement read
        """
        full_tables = []
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    full_tables = full_tables + table
        return full_tables

    def get_line_objects(self, filepath:str) -> list[str]:
        """Gets a list of lines from the whole pdf document.

        Args:
            filepath (Str): The filepath of the statement read
        """
        full_records = []
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                lines = page.extract_text_lines()
                for line in lines:
                    full_records.append(line["text"])
        return full_records






