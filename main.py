import argparse
from datetime import date, timedelta
from enum import Enum
from typing import TypedDict

from requests import Request, Session


class Game(TypedDict):
    Date: str  # eg. "2026-01-31"
    GameDate: str  # eg. "Fri, May 15"
    ScheduledFormattedTime: str  # eg. "7:00 pm"
    Timezone: str  # eg. "Canada/Eastern"
    HomeCode: str  # short team code, eg. "Mon"
    HomeCity: str  # eg. "Moncton"
    HomeGoals: int
    HomeNickname: str  # eg. "Wildcats"
    HomeLongName: str  # eg. "Moncton, Wildcats"
    HomeDivision: str  # eg. "Eastern Conference"
    VisitorID: str  # numeric team ID
    VisitorCode: str  # short team code, eg. "Chi"
    VisitorCity: str  # eg. "Chicoutimi"
    VisitorGoals: int
    VisitorNickname: str  # eg. "Saguenéens"
    VisitorLongName: str  # eg. "Chicoutimi, Saguenéens"
    VisitingDivision: str  # eg. "Eastern Conference"
    GameStatusStringLong: str  # eg. "Final" or "7:00 PM EDT"
    league_code: str  # eg. "lhjmq"
    TimezoneShort: str  # eg. "EDT"


class League(Enum):
    AHL = "AHL"
    CHL = "CHL"
    ECHL = "ECHL"
    OHL = "OHL"
    PWHL = "PWHL"
    QMJHL = "QMJHL"
    WHL = "WHL"


ls_base_url = "https://lscluster.hockeytech.com/feed/"

ls_api_params = {
    League.AHL: {
        "feed": "modulekit",
        "client_code": "ahl",
        "key": "ccb91f29d6744675",
        "view": "scorebar",
    },
    League.CHL: {
        "feed": "modulekit",
        "client_code": "chl",
        "key": "f1aa699db3d81487",
        "view": "chlcombinedscorebar",
    },
    League.ECHL: {
        "feed": "modulekit",
        "client_code": "echl",
        "key": "2c2b89ea7345cae8",
        "view": "scorebar",
    },
    League.OHL: {
        "feed": "modulekit",
        "client_code": "ohl",
        "key": "f1aa699db3d81487",
        "view": "scorebar",
    },
    League.PWHL: {
        "feed": "modulekit",
        "key": "446521baf8c38984",
        "client_code": "pwhl",
        "view": "scorebar",
    },
    League.QMJHL: {
        "feed": "modulekit",
        "client_code": "lhjmq",
        "key": "f1aa699db3d81487",
        "view": "scorebar",
    },
    League.WHL: {
        "feed": "modulekit",
        "client_code": "whl",
        "key": "f1aa699db3d81487",
        "view": "scorebar",
    },
}


def get_todays_schedule(
    league: League,
    numberofdaysahead: int = 0,
    numberofdaysback: int = 1,
) -> list[Game] | None:
    params: dict = dict(ls_api_params[league])
    params["numberofdaysahead"] = numberofdaysahead
    params["numberofdaysback"] = numberofdaysback

    request = Request(method="GET", url=ls_base_url, params=params).prepare()
    response = Session().send(request)

    if response.status_code != 200:
        return None

    view = ls_api_params[league]["view"].capitalize()
    games = response.json()["SiteKit"][view]

    today = date.today()
    start = today - timedelta(days=params["numberofdaysback"])
    end = today + timedelta(days=params["numberofdaysahead"])
    return [g for g in games if start <= date.fromisoformat(g["Date"]) <= end]


def main():
    parser = argparse.ArgumentParser(description="Get today's hockey schedule")
    parser.add_argument("league", choices=[league.value for league in League])
    args = parser.parse_args()

    games = get_todays_schedule(League(args.league))

    if games is None:
        print("Error loading slate.")
    elif len(games) == 0:
        print("No games today.")
    else:
        for game in games:
            status = (
                f"{game['VisitorGoals']}-{game['HomeGoals']}"
                if game["GameStatusStringLong"].startswith("Final")
                else game["GameStatusStringLong"]
            )
            # eg. [PWHL] OTT @ MTL - 7:00 pm (Fri, May 15)
            print(
                f"[{game['league_code'].upper()}] {game['VisitorCode'].upper()} @ {game['HomeCode'].upper()} - {status} ({game['GameDate']})"
            )


if __name__ == "__main__":
    main()
