import sys
import os
from snowflake.snowpark import Session
from snowflake.snowpark.types import IntegerType
from snowflake.snowpark.functions import col
from utils import send_mail_notification


def main(session: Session, config_id: IntegerType) -> str:

    try:
        message: str = None

        config_data = (
            session.table("IK_DEV.AUTOMATION.AUTOMATED_EMAIL_ALERTS_CONFIG")
            .filter(col("id") == config_id)
            .collect()
        )

        max_tracking_value = None

        # raise exception if no config found
        if len(config_data) == 0:
            raise Exception(f"Config with id {config_id} not found")

        for config_item in config_data:
            data = session.sql(config_item["SQL_QUERY"])

            if config_item["REQUIRE_TRACKING"]:
                if config_item["TRACKING_VALUE"] is not None:
                    data = data.sort(col(config_item["ORDER_COLUMN"])).filter(
                        col(config_item["TRACKING_COLUMN"])
                        > config_item["TRACKING_VALUE"]
                    )
                else:
                    data = data.sort(col(config_item["ORDER_COLUMN"]))

            df_length = data.count()

            if df_length == 0:
                message = f"No new data found for config id: {config_id} | Required tracking: {config_item['REQUIRE_TRACKING']} | Tracking value: {config_item['TRACKING_VALUE']}"
                return message

            if df_length > 0 and config_item["REQUIRE_TRACKING"]:
                # get the max value of the tracking column
                max_tracking_value = data.agg(
                    {config_item["TRACKING_COLUMN"]: "max"}
                ).collect()[0][0]

                session.table("IK_DEV.AUTOMATION.AUTOMATED_EMAIL_ALERTS_CONFIG").update(
                    {"TRACKING_VALUE": max_tracking_value}, col("id") == config_id
                )

            file_name = config_item["UNLOAD_FILE_NAME"]
            final_output_file_name = f"tmp/{file_name}"
            os.makedirs("tmp", exist_ok=True)
            data.to_pandas().to_excel(final_output_file_name, index=False)

            session.file.put(
                final_output_file_name,
                "@IK_DEV.AUTOMATION.STG_AUTOMATED_EMAIL_ALERTS/files",
                overwrite=True,
                auto_compress=False,
            )
            staged_file_name = session.file.get_stream(
                f"@IK_DEV.AUTOMATION.STG_AUTOMATED_EMAIL_ALERTS/files/{file_name}"
            )
            data = staged_file_name.read()
            data_file_stream: dict = {file_name: data}

            msg = send_mail_notification(
                config_item["ALERT_NAME"],
                config_item["ALERT_DESCRIPTION"],
                data_file_stream,
                str(config_item["RECIPIENTS"]),
            )

        message = msg
        return message

    except Exception as e:
        message = f"Error: {str(e)}"
        return message
    finally:
        session.close()


if __name__ == "__main__":
    # Create a local Snowpark session
    with Session.builder.getOrCreate() as session:
        if len(sys.argv) > 1:
            print(main(session, *sys.argv[1:]))
        else:
            print(main(session,6))
