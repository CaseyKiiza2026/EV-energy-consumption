import pandas as pd
from pathlib import Path
from .preprocessing import process_session


def discover_sessions(directory):
    return sorted(Path(directory).glob("*.csv"))

def run_pipeline(file_paths):
    summaries = []
    reports = []

    for file_path in file_paths:
        file_path = Path(file_path)

        try:
            summary, report = process_session(file_path)

            if summary is not None:
                summaries.append(summary)

            report["summary_available"] = summary is not None
            reports.append(report)

        except Exception as error:
            reports.append({
                "session_id": file_path.stem,
                "status": "processing_error",
                "summary_available": False,
                "error_type": type(error).__name__,
                "error_message": str(error)
            })

    processed_dataset = pd.DataFrame(summaries)
    validation_report = pd.json_normalize(reports)

    return processed_dataset, validation_report