import requests
from requests.auth import HTTPBasicAuth
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ROBOT_IP = "10.1.1.130"
BASE_URL = f"https://{ROBOT_IP}"

session = requests.Session()
session.auth = HTTPBasicAuth("Admin", "robotics")
session.verify = False

get_headers = {
    "Accept": "application/hal+json;v=2.0",
}

post_headers = {
    "Accept": "application/json",
    "Content-Type": "application/x-www-form-urlencoded;v=2.0",
}


def request_mastership() -> bool:
    resp = session.post(
        f"{BASE_URL}/rw/mastership/edit/request",
        headers=post_headers,
    )
    print("Request Mastership ->", resp.status_code, resp.text)
    return resp.status_code in (200, 204)


def release_mastership() -> None:
    resp = session.post(
        f"{BASE_URL}/rw/mastership/edit/release",
        headers=post_headers,
    )
    print("Release Mastership ->", resp.status_code, resp.text)


def set_rapid_value(task: str, module: str, symbol: str, rapid_value: str) -> bool:
    """
    Write a RAPID-formatted literal string to an existing VAR or PERS symbol.
    Examples of rapid_value:
      - num:    "250" or "12.5"
      - bool:   "TRUE" or "FALSE"
      - string: '"Pick_Station_1"'   (inner double quotes required)
      - record: "[[500, 0, 400], [0, 1, 0, 0], [0, 0, 0, 0], [9E9, 9E9, 9E9, 9E9, 9E9, 9E9]]"
    """
    url = f"{BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
    resp = session.post(
        url,
        params={"action": "set"},
        data={"value": rapid_value},
        headers=post_headers,
    )
    print(f"POST {symbol} = {rapid_value} -> {resp.status_code}")
    if resp.status_code not in (200, 204):
        print("Error body:", resp.text)
        return False
    return True


def get_rapid_value(task: str, module: str, symbol: str):
    """Read the current value of a RAPID symbol."""
    url = f"{BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
    resp = session.get(url, headers=get_headers)
    resp.raise_for_status()
    return resp.json()

def get_rapid_raw_value(task: str, module: str, symbol: str) -> str:
    """Return just the RAPID value string (e.g. '0', '300', '"Bracket_A1"') without metadata."""
    url = f"{BASE_URL}/rw/rapid/symbol/RAPID/{task}/{module}/{symbol}/data"
    resp = session.get(url, headers=get_headers)
    resp.raise_for_status()
    payload = resp.json()

    for entry in payload.get("state", []):
        if entry.get("_type") == "rap-data":
            return entry["value"]

    raise ValueError(f"No rap-data entry found for {symbol}: {payload}")


if __name__ == "__main__":
    TASK = "T_ROB1"
    MODULE = "MainModule"

    if request_mastership():
        try:
            # set_rapid_value(TASK, MODULE, "target_speed", "300")
            # set_rapid_value(TASK, MODULE, "start_cycle", "TRUE")
            # set_rapid_value(TASK, MODULE, "part_name", '"Bracket_A1"')
            set_rapid_value(TASK, MODULE, "RPC_State", '0')
            print(get_rapid_raw_value(TASK , MODULE , "rax_1"))
            print(get_rapid_raw_value(TASK , MODULE , "rax_2"))
            print(get_rapid_raw_value(TASK , MODULE , "rax_3"))
            print(get_rapid_raw_value(TASK , MODULE , "rax_4"))
            print(get_rapid_raw_value(TASK , MODULE , "rax_5"))
            print(get_rapid_raw_value(TASK , MODULE , "rax_6"))
            print("Cart ==================")
            print(get_rapid_raw_value(TASK , MODULE , "pos_x"))
            print(get_rapid_raw_value(TASK , MODULE , "pos_y"))
            print(get_rapid_raw_value(TASK , MODULE , "pos_z"))
            print(get_rapid_raw_value(TASK , MODULE , "rot_q1"))
            print(get_rapid_raw_value(TASK , MODULE , "rot_q2"))
            print(get_rapid_raw_value(TASK , MODULE , "rot_q3"))
            print(get_rapid_raw_value(TASK , MODULE , "rot_q4"))

            # -152.901
            # 361.857
            # 550.396
            # 0.408485
            # -0.635565
            # 0.308605
            # 0.577893


            set_rapid_value(TASK , MODULE , "reg1" , "-152.901")
            set_rapid_value(TASK , MODULE , "reg2" , "361.857")
            set_rapid_value(TASK , MODULE , "reg3" , "750.396")
            set_rapid_value(TASK , MODULE , "reg4" , "0.408485")
            set_rapid_value(TASK , MODULE , "reg5" , "-0.635565")
            set_rapid_value(TASK , MODULE , "reg6" , "0.308605")
            set_rapid_value(TASK , MODULE , "reg7" , "0.577893")




            set_rapid_value(TASK, MODULE, "RPC_State", '1')

            print(get_rapid_raw_value(TASK , MODULE , "RPC_State"))



            # Time to a movement test.


        finally:
            release_mastership()

