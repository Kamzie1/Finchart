import pandas as pd
from src.database import Database
from src.const import NAME



class Importer:
    @staticmethod
    def import_file(filename:str):
        xls = pd.ExcelFile(filename)

        report = pd.read_excel(xls, sheet_name=1, header=4, skipfooter=1, dtype={
            "Position ID" : str,
            "ID" : str,
            "Time": str
        })
        report.rename(columns={"Position ID" : "position_id"}, inplace=True)
        report.columns = report.columns.str.lower()
        pattern = r"^(?P<action>OPEN|CLOSE)\s+(?:BUY|SELL)\s+(?:[A-Z0-9.]+\s+)?(?P<volume>[\d.]+)(?:/[\d.]+)?\s*@\s*(?P<cost>[\d.]+)$"

        extracted = (
            report["comment"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.extract(pattern)
        )

        report["volume"] = pd.to_numeric(extracted["volume"], errors="coerce")
        report["cost"] = pd.to_numeric(extracted["cost"], errors="coerce")

        report.loc[extracted["action"] == "CLOSE", "volume"] *= -1
        report = report.drop(columns=["comment"])
        with Database(NAME) as db:
            report.to_sql("operations", db.conn, if_exists="append", index=False, method=Database.insert_or_ignore)
