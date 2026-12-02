from ingestion_scripts.common_ingestion import StatementReader
from ingestion_scripts.statement_processing import Processor

rd = StatementReader()


st_1 = rd.get_line_objects(filepath="/Users/georgeslane/Coding/personal-finance/statements/barclaycard.pdf")
st_2 = rd.get_table_objects(filepath="/Users/georgeslane/Coding/personal-finance/statements/chase.pdf")
st_3 = rd.get_line_objects(filepath='statements/nationwide.pdf')

pc = Processor(path_to_format_json="/Users/georgeslane/Coding/personal-finance/ingestion_scripts/statement_formats/formats.json")
df_1 = pc.process_statement(statement_data=st_1, statement_account='barclaycard', statement_year=2026)
df_2 = pc.process_statement(statement_data=st_2, statement_account='chase')
df_3 = pc.process_statement(statement_data=st_3, statement_account='nationwide')