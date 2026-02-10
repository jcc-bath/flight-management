from datetime import datetime, timedelta

date_format: str = "%Y-%m-%d %H:%M"
display_format: str = "YYYY-MM-DD HH:MM"


def convert_date(name, display_helper=True) -> datetime:
    if display_helper:
        print(f"Please enter {name} as {display_format}")
    try:
        return datetime.strptime(input(), date_format)
    except Exception as e:
        print(f"Error: Invalid input {e}")
        return convert_date(name)


def convert_to_utc(original: datetime, timezone: str) -> datetime:
    is_add = False
    if timezone.startswith("+"):
        is_add = True

    # remove sign and split into hours and minutes
    hours, minutes = timezone[1:].split(":")

    delta = timedelta(hours=int(hours), minutes=int(minutes))
    if is_add:
        return original - delta
    else:
        return original + delta


def convert_to_local_time(utc_time: datetime, desired_timezone: str) -> datetime:
    is_add = False
    if desired_timezone.startswith("+"):
        is_add = True

    # remove sign and split into hours and minutes
    hours, minutes = desired_timezone[1:].split(":")

    delta = timedelta(hours=int(hours), minutes=int(minutes))
    if is_add:
        return utc_time + delta
    else:
        return utc_time - delta


def str_to_datetime(str: str) -> datetime:
    return datetime.strptime(str, date_format)
