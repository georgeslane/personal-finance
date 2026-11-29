from datetime import datetime
import json
import polars as pl

class ChaseProcessor:
    def __init__(self, path_to_format_json:str, format_name:str):
        """Initialises the class by loading the format used to process the source records and extracting the headers from the format object.
        
        Args:
            path_to_format_json (String): The path to the json file storing the format for this statement type. Should be a dict of a list of dicts.
            format_name (String): The key of the format used to process this data.
        """

        with open(path_to_format_json, "r") as format: 
            self.format_list = json.load(format)[format_name]
        self.cleaned_records = []
        self.headers = []
        for attribute in self.format_list:
            self.headers.append(next(iter(attribute.keys())))

    def validate_records(self, tables:list[list]) -> list[list]:
        """Validates the records extracted from the statement by checking they have valid dates and are the correct length.

        Args:
            tables (List[List]): The list of records extracted from all tables in the source statement file.
        """

        for record in tables:
            try:
                datetime.strptime(record[0], self.format_list[0]['Date'])
            except ValueError:
                continue
            if len(record) == len(self.format_list):
                self.cleaned_records.append(record)
            else:
                continue
        return self.cleaned_records
    
    def convert_to_dataframe(self) -> pl.DataFrame:
        """Converts all validated records in this class to a polars dataframe with the correct headers.
        """
        df = pl.DataFrame(
            data=self.cleaned_records,
            schema=self.headers
        )
        self.df = df
        return df


class BarclaycardProcessor:
    def __init__(self, tables:list[list]):
        self.tables = tables

    def validate_records(self, json_path:str) -> list[list]:
        self.cleaned_tables = []
        with open(json_path, "r") as format: 
            list_format = json.load(format)
        for record in self.tables:
            try:
                datetime.strptime(record[0], list_format[0])
            except ValueError:
                continue
            self.cleaned_tables.append(record)
        return self.cleaned_tables


