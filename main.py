from ingestion_scripts.common_ingestion import StatementReader
from ingestion_scripts.statement_processing import ChaseProcessor

rd = StatementReader(filepath="/Users/georgeslane/Coding/personal-finance/statements/chase.pdf")
rd.get_table_objects()
ch = ChaseProcessor(
    path_to_format_json="/Users/georgeslane/Coding/personal-finance/ingestion_scripts/statement_formats/formats.json",
    format_name='chase_01'
    )
ch.validate_records(tables=rd.full_tables)
ch.convert_to_dataframe()
print(ch.df['Description'][0])
