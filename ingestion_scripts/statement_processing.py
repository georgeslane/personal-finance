from datetime import datetime
import json
import polars as pl
import re
from datetime import datetime, date

class Processor:
    def __init__(self, path_to_format_json:str):
        """Initialises the class by loading the format used to process the source records and extracting the headers from the format object.
        
        Args:
            path_to_format_json (String): The path to the json file storing the format for this statement type.
        """

        with open(path_to_format_json, "r", encoding="utf-8") as format: 
            self.format = json.load(format)

    def identify_correct_sub_dict(self, statement_account:str, statement_date:date=None) -> str:
        """Identifies which subdictionary of the format json should be used to process the statement.

        Args:
            statement_account (String): The name of the account (e.g. Chase, Barclaycard)
            statement_date (Date): The date of the statement. If left empty defaults to the current date.
        """

        if statement_date is None:
            statement_date = date.today()
        for key, value in self.format.items():
            if value['date_valid_to'] == 'now':
                date_valid_to = date.today()
            else:
                date_valid_to = value['date_valid_to']
            if value['account'].lower() == statement_account.lower() and statement_date >= date.strptime(value['date_valid_from'], '%Y-%m-%d') and statement_date <= date_valid_to:
                format_key = key
        
        return format_key

    def get_type_of_statement(self, format_key:str) -> str:
        """Gets the type of statement for processing logic. Options are 'table' or 'text'
        
        Args:
            format_key (String): The key to the format dictionary for this specific statement.
        """

        return self.format[format_key]['type']

    def validate_lines(self, lines:list[str], format_key:str) -> list[tuple]:
        """Checks whether lines in the raw text output of the barclaycard statement match the expected barclaycard format. 
        Returns a list of valid lines as tuples.
        
        Args:
            lines (List[Tuples]): A list of all text times from the source data.
            format_key (String): The key to the format dictionary for this specific statement.
        """

        format_sub_dict = self.format[format_key]
        valid_strings = []
        regex_pattern = re.compile("".join(format_sub_dict['regex_extract'].values()))
        regex_pattern = re.compile(regex_pattern)
        for line in lines:
            valid_substrings = regex_pattern.findall(string=line)
            valid_strings = valid_strings + valid_substrings

        return valid_strings

    def extract_from_lines(self, lines:list[tuple], format_key:str) -> pl.DataFrame:
        """Extracts individual data from line based statements and retuns it as a polars dataframe.
        
        Args:
            lines (List): A list of valid expense line items.
            format_key (String): The key to the format dictionary for this specific statement.
        """

        records = {}
        for i, key in enumerate(self.format[format_key]['regex_extract']):
            records[key] = []
            for tuple in lines:
                value = tuple[i]
                records[key].append(value)
        records = pl.DataFrame(records)

        return records

    def validate_records(self, tables:list[list], regex_pattern:str) -> list[list]:
        """Validates the records extracted from the statement by checking they have valid elements and are the correct length

        Args:
            tables (List[List]): The list of records extracted from all tables in the source statement file.
            regex_pattern (String): The regex matching string, taken from the format dictionary.
        """

        valid_records = []
        regex_pattern = re.compile(regex_pattern)
        for record in tables:
            temp_string = ''
            for string in record:
                temp_string = temp_string + string
            valid_record = regex_pattern.findall(temp_string)
            valid_records = valid_records + valid_record

        return valid_records

    def extract_from_records(self, records:list[tuple], headers: list) -> pl.DataFrame:
        """Extracts individual data from record based statements and returns a polars dataframe.
        
        Args:
            records (List): A list of valid expense line items.
            headers (List): The headers for this particular statement format.
        """

        output_records = {}
        for header in headers:
            output_records[header] = []
        for record in records:
            for i, value in enumerate(record):
                output_records[headers[i]].append(value)
        output_records = pl.DataFrame(output_records)
        
        return output_records

    def recursive_regex_lookup(self, format_key:str) -> tuple[str, list]:
        """Performs a depth first search on a dictionary to get all the values from its keys and concat them. Returns a tuple of the full regex string and all keys.
        
        Args:
            format_key (String): The key to the format dictionary for this specific statement.
        """

        regex_dictionary = self.format[format_key]['regex_extract']
        def _inner_recursive_func(regex_dict:dict) -> tuple:
            string = r''
            keys = []
            for key, value in regex_dict.items():
                if type(value) is str:
                    string = string + value
                    keys.append(key)
                elif type(value) is dict:
                    deep_strings, deep_keys = _inner_recursive_func(value)
                    string =  string + deep_strings
                    keys = keys + deep_keys
                else:
                    continue
            return string, keys
        
        return _inner_recursive_func(regex_dict=regex_dictionary)

    def process_statement(self, statement_data:list, statement_account:str, statement_date:date=None) -> pl.DataFrame:
        """This function uses logic to call other functions of this class to correctly process statement data and returns a polars dataframe.
        
        Args:
            statement_account (String): The name of the account (e.g. Chase, Barclaycard)
            statement_date (Date): The date of the statement. If left empty defaults to the current date.
            statement_data (List): The list of lines or records from the statement.
        """

        format_key = self.identify_correct_sub_dict(
            statement_account=statement_account,
            statement_date=statement_date
        )
        statement_type = self.get_type_of_statement(
            format_key=format_key
            )
        if statement_type == 'text':
            valid_lines = self.validate_lines(
                lines=statement_data, 
                format_key=format_key
                )
            df = self.extract_from_lines(
                lines=valid_lines, 
                format_key=format_key
                )

        elif statement_type == 'table':
            regex_string, headers = self.recursive_regex_lookup(
                format_key=format_key
                )
            valid_records = self.validate_records(
                tables=statement_data, 
                regex_pattern=regex_string
                )
            df = self.extract_from_records(
                records=valid_records, 
                headers=headers
                )
        
        else:
            df = None

        return df






