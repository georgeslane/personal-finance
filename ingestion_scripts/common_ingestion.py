import pdfplumber


class StatementReader:
    def __init__(self, filepath:str):
        """Initialises the class used to red statement pdfs by storing the filename of the statement.
        """
        self.filepath = filepath

    def get_table_objects(self) -> list[list]:
        """Gets a list of records (themselves lists) from all the tables in the statement document.
        """
        self.full_tables = []
        with pdfplumber.open(self.filepath) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    self.full_tables = self.full_tables + table
        return self.full_tables




